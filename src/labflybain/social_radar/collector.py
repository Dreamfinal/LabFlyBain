"""Development-only Bluesky Jetstream v1 collector for LAB-002 S10.

The canonical v1 /subscribe contract is the default. An explicit time cursor
mode remains available for replay-compatible legacy captures. Provider frame
bytes are stored separately from parsed metadata for independent verification.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import logging
import math
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping
from urllib.parse import urlencode, urlsplit

try:
    import websockets
except ImportError:  # pragma: no cover
    websockets = None  # type: ignore[assignment]

LOGGER = logging.getLogger("labflybain.social_radar.collector")
DEFAULT_COLLECTIONS = ("app.bsky.feed.post", "app.bsky.feed.repost")
SCHEMA_VERSION = 1
DEFAULT_ENDPOINT = "wss://jetstream.us-east.bsky.network/subscribe"
CURSOR_FIELD = "cursor"
LEGACY_CURSOR_FIELD = "time_us"
CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS = "received_monotonic_ns"
CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US = "legacy_provider_time_us"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def _json_line(value: Mapping[str, Any]) -> bytes:
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


def _file_pin(path: Path) -> dict[str, Any]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            size += len(chunk)
            digest.update(chunk)
    return {"path": path.name, "bytes": size, "sha256": digest.hexdigest()}


def build_subscribe_uri(endpoint: str = DEFAULT_ENDPOINT, *, collections: Iterable[str] = DEFAULT_COLLECTIONS, cursor: int | None = None) -> str:
    """Build a Jetstream v1 subscribe URI with repeated collection filters."""
    split = urlsplit(endpoint)
    if split.scheme != "wss" or not split.netloc or split.path.rstrip("/") != "/subscribe":
        raise ValueError("endpoint must be a wss://.../subscribe Jetstream URI")
    query: list[tuple[str, str]] = [("wantedCollections", collection) for collection in collections]
    if cursor is not None:
        query.append(("cursor", str(int(cursor))))
    return split._replace(query=urlencode(query)).geturl()


def _safe_output_path(output: Path) -> Path:
    if not output.is_absolute():
        raise ValueError("output must be an absolute path outside the repository")
    path = output.expanduser().resolve()
    repo_root = Path(__file__).resolve().parents[3]
    try:
        path.relative_to(repo_root)
    except ValueError:
        return path
    raise ValueError(f"refusing output under repository root: {repo_root}")


@dataclass(frozen=True)
class CollectorConfig:
    output: Path
    seconds: float = 1800.0
    max_events: int = 300_000
    max_bytes: int = 1_000_000_000
    reconnect_every: float = 300.0
    overlap_seconds: float = 3.0
    endpoint: str = DEFAULT_ENDPOINT
    collections: tuple[str, ...] = DEFAULT_COLLECTIONS
    resume_field: str = CURSOR_FIELD
    clock_domain: str = CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS
    max_reconnects: int = 20
    retry_backoff: float = 2.0
    connect_timeout: float = 20.0

    def validate(self) -> None:
        numeric = (self.seconds, self.reconnect_every, self.overlap_seconds, self.retry_backoff, self.connect_timeout)
        if not all(math.isfinite(value) for value in numeric):
            raise ValueError("time bounds must be finite")
        if self.seconds < 0 or self.max_events < 0 or self.max_bytes < 0:
            raise ValueError("seconds, max-events, and max-bytes must be non-negative")
        if self.reconnect_every <= 0 or self.overlap_seconds < 0 or self.retry_backoff < 0 or self.connect_timeout <= 0:
            raise ValueError("reconnect and backoff values are invalid")
        if self.max_reconnects < 0:
            raise ValueError("max-reconnects must be non-negative")
        if self.resume_field not in {CURSOR_FIELD, LEGACY_CURSOR_FIELD}:
            raise ValueError(f"resume_field must be {CURSOR_FIELD!r} or {LEGACY_CURSOR_FIELD!r}")
        if self.clock_domain not in {CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS, CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US}:
            raise ValueError("unsupported decision clock domain")
        build_subscribe_uri(self.endpoint, collections=self.collections)


@dataclass
class _CaptureState:
    started_at_utc: str
    started_monotonic_ns: int
    event_count: int = 0
    frame_bytes: int = 0
    archive_bytes: int = 0
    last_time_us: int | None = None
    last_cursor: Any = None
    last_seq: Any = None
    connected_seconds: float = 0.0
    attempts: int = 0
    reconnects: int = 0
    overlap_observations: int = 0
    overlap_duplicate_count: int = 0
    caught_up_observations: int = 0
    caught_up_pending: bool = False
    attempt_highwater: int | None = None
    last_frame_sha256: str | None = None
    frame_hashes: set[str] = field(default_factory=set)
    error: dict[str, str] | None = None
    stop_reason: str | None = None
    acquisition_finished_at_utc: str | None = None
    acquisition_finished_monotonic_ns: int | None = None
    resume_field: str = CURSOR_FIELD
    clock_domain: str = CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS
    attempt_highwater_cursor: int | None = None


class JetstreamCollector:
    """Bounded append-only collector for the D-094 legacy source."""

    def __init__(self, config: CollectorConfig) -> None:
        config.validate()
        self.config = config
        self.output = _safe_output_path(config.output)
        if self.output.exists():
            raise FileExistsError(f"refusing to overwrite existing capture directory: {self.output}")

    async def run(self) -> Path:
        self.output.mkdir(parents=True, exist_ok=False)
        frames_path = self.output / "frames.ndjson"
        envelopes_path = self.output / "envelopes.ndjson"
        attempts_path = self.output / "attempts.ndjson"
        manifest_path = self.output / "manifest.json"
        state = _CaptureState(_utc_now(), time.monotonic_ns())
        state.resume_field = self.config.resume_field
        state.clock_domain = self.config.clock_domain
        started_mono = time.monotonic()
        deadline = started_mono + self.config.seconds
        self._write_manifest(manifest_path, state, started_mono, complete=False, files=())
        try:
            with frames_path.open("ab") as frames, envelopes_path.open("ab") as envelopes, attempts_path.open("ab") as attempts:
                if self.config.max_events == 0 or self.config.max_bytes == 0:
                    state.stop_reason = "max_events" if self.config.max_events == 0 else "max_bytes"
                elif websockets is None:
                    raise RuntimeError("websockets is required; install requirements-s10.txt")
                else:
                    await self._capture_loop(frames, envelopes, attempts, state, deadline)
        except (asyncio.CancelledError, KeyboardInterrupt) as exc:
            state.error = {"type": type(exc).__name__, "message": str(exc) or "capture interrupted"}
            state.stop_reason = "failed"
            raise
        except Exception as exc:
            state.error = {"type": type(exc).__name__, "message": str(exc)}
            state.stop_reason = "failed"
            LOGGER.exception("collector failed")
        finally:
            if state.stop_reason is None:
                state.stop_reason = "time_limit"
            state.acquisition_finished_at_utc = state.acquisition_finished_at_utc or _utc_now()
            state.acquisition_finished_monotonic_ns = state.acquisition_finished_monotonic_ns or time.monotonic_ns()
            files = tuple(_file_pin(p) for p in (frames_path, envelopes_path, attempts_path) if p.exists())
            self._write_manifest(manifest_path, state, started_mono, complete=state.error is None, files=files)
        if state.error is not None:
            raise RuntimeError(state.error["message"])
        return self.output

    async def _capture_loop(self, frames: Any, envelopes: Any, attempts: Any, state: _CaptureState, deadline: float) -> None:
        while time.monotonic() < deadline:
            if self.config.resume_field == CURSOR_FIELD:
                # Jetstream v1 cursor resume is inclusive (>= cursor). Reusing
                # the last observed cursor intentionally exercises overlap and
                # lets the fold prove idempotent duplicate handling.
                cursor = state.last_cursor if type(state.last_cursor) is int else None
                resume_value = cursor
            else:
                cursor = None if state.last_time_us is None else max(0, state.last_time_us - int(self.config.overlap_seconds * 1_000_000))
                resume_value = cursor
            uri = build_subscribe_uri(self.config.endpoint, collections=self.config.collections, cursor=cursor)
            state.attempts += 1
            attempt = state.attempts
            attempt_started = time.monotonic()
            state.attempt_highwater = state.last_time_us
            state.attempt_highwater_cursor = state.last_cursor if type(state.last_cursor) is int else None
            state.caught_up_pending = resume_value is not None
            if not self._append_attempt(attempts, {"attempt": attempt, "event": "connecting", "at_utc": _utc_now(), "at_monotonic_ns": time.monotonic_ns(), "uri": uri, "resume_field": self.config.resume_field, "cursor": cursor, "previous_time_us": state.last_time_us, "previous_cursor": state.last_cursor}, state, self.config.max_bytes):
                state.stop_reason = "max_bytes"
                break
            LOGGER.info("Jetstream connection attempt %d cursor=%s", attempt, cursor)
            connected_at: float | None = None
            connected_until: float | None = None
            reason = "closed"
            try:
                remaining = max(0.001, deadline - time.monotonic())
                open_timeout = min(self.config.connect_timeout, remaining)
                async with websockets.connect(uri, open_timeout=open_timeout, close_timeout=0.0, ping_interval=20) as socket:
                    connected_at = time.monotonic()
                    if not self._append_attempt(attempts, {"attempt": attempt, "event": "connected", "at_utc": _utc_now(), "at_monotonic_ns": time.monotonic_ns()}, state, self.config.max_bytes):
                        reason = "max_bytes"
                        break
                    try:
                        while time.monotonic() < deadline:
                            if state.event_count >= self.config.max_events:
                                reason = "max_events"
                                break
                            if state.frame_bytes >= self.config.max_bytes:
                                reason = "max_bytes"
                                break
                            elapsed = time.monotonic() - connected_at
                            if elapsed >= self.config.reconnect_every:
                                reason = "scheduled_reconnect"
                                break
                            timeout = min(max(0.001, deadline - time.monotonic()), max(0.001, self.config.reconnect_every - elapsed))
                            try:
                                message = await asyncio.wait_for(socket.recv(), timeout=timeout)
                            except asyncio.TimeoutError:
                                reason = "time_limit" if time.monotonic() >= deadline else "scheduled_reconnect"
                                break
                            if message is None:
                                reason = "closed"
                                break
                            raw = message if isinstance(message, bytes) else str(message).encode("utf-8")
                            if state.archive_bytes + len(raw) + 1 > self.config.max_bytes:
                                reason = "max_bytes"
                                break
                            if not self._append_frame(frames, envelopes, raw, state, self.config.max_bytes):
                                reason = "max_bytes"
                                break
                    finally:
                        connected_until = time.monotonic()
                    if reason in {"scheduled_reconnect", "closed"}:
                        state.reconnects += 1
            except Exception as exc:
                reason = "error"
                self._append_attempt(attempts, {"attempt": attempt, "event": "error", "at_utc": _utc_now(), "at_monotonic_ns": time.monotonic_ns(), "error_type": type(exc).__name__, "error": str(exc)}, state, self.config.max_bytes)
                LOGGER.warning("Jetstream attempt %d failed: %s", attempt, exc)
                if attempt > self.config.max_reconnects:
                    state.stop_reason = "failed"
                    state.error = {"type": type(exc).__name__, "message": str(exc)}
                    break
            finally:
                if connected_at is not None:
                    state.connected_seconds += max(0.0, (connected_until or time.monotonic()) - connected_at)
                self._append_attempt(attempts, {"attempt": attempt, "event": "disconnected", "at_utc": _utc_now(), "at_monotonic_ns": time.monotonic_ns(), "reason": reason, "attempt_duration_seconds": max(0.0, time.monotonic() - attempt_started)}, state, self.config.max_bytes)
            if reason in {"time_limit", "max_events", "max_bytes"} or state.stop_reason == "failed":
                state.stop_reason = reason if state.stop_reason != "failed" else "failed"
                break
            if attempt > self.config.max_reconnects:
                state.stop_reason = "failed"
                state.error = {"type": "ReconnectLimit", "message": f"reconnect limit exceeded after {attempt - 1} retries"}
                break
            if time.monotonic() >= deadline:
                state.stop_reason = "time_limit"
                break
            backoff = min(self.config.retry_backoff, max(0.0, deadline - time.monotonic()))
            if backoff:
                await asyncio.sleep(backoff)
        if state.stop_reason is None:
            state.stop_reason = "time_limit"

    @staticmethod
    def _append_attempt(handle: Any, value: Mapping[str, Any], state: _CaptureState, max_bytes: int) -> bool:
        encoded = _json_line(value)
        if state.archive_bytes + len(encoded) > max_bytes:
            return False
        handle.write(encoded)
        handle.flush()
        state.archive_bytes += len(encoded)
        return True

    @staticmethod
    def _append_frame(frames: Any, envelopes: Any, raw: bytes, state: _CaptureState, max_bytes: int = 1 << 63) -> bool:
        frame_hash = hashlib.sha256(raw).hexdigest()
        offset = frames.tell()
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            parsed = {"_invalid_json": True, "error": str(exc)}
        if not isinstance(parsed, dict):
            parsed = {"_frame": parsed}
        commit = parsed.get("commit") if isinstance(parsed.get("commit"), dict) else {}
        time_us = parsed.get("time_us")
        cursor = parsed.get("cursor")
        provider_seq = parsed.get("seq")
        if state.resume_field == CURSOR_FIELD and (parsed.get("kind") == "commit" or commit):
            if type(cursor) is not int or cursor < 0:
                raise ValueError("canonical Jetstream commit requires a non-negative integer cursor")
        previous_time = state.last_time_us
        envelope = {
            "schema_version": SCHEMA_VERSION,
            "local_seq": state.event_count,
            "received_at_utc": _utc_now(),
            "received_monotonic_ns": time.monotonic_ns(),
            "frame_path": "frames.ndjson",
            "frame_offset": offset,
            "frame_length": len(raw),
            "frame_sha256": frame_hash,
            "previous_frame_sha256": state.last_frame_sha256,
        }
        for key, value in (("time_us", time_us), ("cursor", cursor), ("seq", provider_seq)):
            if key in parsed:
                envelope[key] = value
        for key in ("collection", "operation", "rev", "cid"):
            if key in commit:
                envelope[key] = commit[key]
        encoded = _json_line(envelope)
        if state.archive_bytes + len(raw) + 1 + len(encoded) > max_bytes:
            return False
        frames.write(raw)
        frames.write(b"\n")
        frames.flush()
        envelopes.write(encoded)
        envelopes.flush()
        if isinstance(time_us, int):
            if state.resume_field == LEGACY_CURSOR_FIELD and previous_time is not None and time_us <= previous_time:
                state.overlap_observations += 1
            state.last_time_us = time_us if previous_time is None else max(previous_time, time_us)
        if type(cursor) is int:
            if state.resume_field == CURSOR_FIELD and state.attempt_highwater_cursor is not None and cursor <= state.attempt_highwater_cursor:
                state.overlap_observations += 1
            state.last_cursor = cursor if type(state.last_cursor) is not int else max(state.last_cursor, cursor)
        if provider_seq is not None:
            state.last_seq = provider_seq
        if state.caught_up_pending:
            if state.resume_field == CURSOR_FIELD and type(cursor) is int and state.attempt_highwater_cursor is not None and cursor > state.attempt_highwater_cursor:
                state.caught_up_observations += 1
                state.caught_up_pending = False
            elif state.resume_field == LEGACY_CURSOR_FIELD and isinstance(time_us, int) and state.attempt_highwater is not None and time_us > state.attempt_highwater:
                state.caught_up_observations += 1
                state.caught_up_pending = False
        if frame_hash in state.frame_hashes:
            state.overlap_duplicate_count += 1
        state.frame_hashes.add(frame_hash)
        state.last_frame_sha256 = frame_hash
        state.event_count += 1
        state.frame_bytes += len(raw) + 1
        state.archive_bytes += len(raw) + 1 + len(encoded)
        return True

    def _write_manifest(self, path: Path, state: _CaptureState, started_mono: float, *, complete: bool, files: Iterable[Mapping[str, Any]]) -> None:
        ended_mono = time.monotonic()
        wall_seconds = max(0.0, ended_mono - started_mono)
        acquisition_wall_seconds = (
            max(0.0, (state.acquisition_finished_monotonic_ns / 1_000_000_000) - started_mono)
            if state.acquisition_finished_monotonic_ns is not None
            else wall_seconds
        )
        payload = {
            "schema_version": SCHEMA_VERSION,
            "kind": "lab002_jetstream_capture",
            "complete": complete,
            "incomplete": not complete,
            "created_at_utc": state.started_at_utc,
            "finished_at_utc": _utc_now(),
            "wall_seconds": wall_seconds,
            "acquisition_wall_seconds": acquisition_wall_seconds,
            "acquisition_finished_at_utc": state.acquisition_finished_at_utc,
            "acquisition_finished_monotonic_ns": state.acquisition_finished_monotonic_ns,
            "started_monotonic_ns": state.started_monotonic_ns,
            "finished_monotonic_ns": time.monotonic_ns(),
            "source": {"endpoint": self.config.endpoint, "host": urlsplit(self.config.endpoint).netloc, "legacy_contract": self.config.resume_field == LEGACY_CURSOR_FIELD, "collections": list(self.config.collections), "cursor_field": self.config.resume_field, "overlap_seconds": self.config.overlap_seconds if self.config.resume_field == LEGACY_CURSOR_FIELD else 0.0},
            "decision_clock": {"domain": self.config.clock_domain, "field": "received_monotonic_ns" if self.config.clock_domain == CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS else "time_us"},
            "durability": {"frame_and_envelope": "flushed", "crash_durability_claim": False},
            "bounds": {"seconds": self.config.seconds, "max_events": self.config.max_events, "max_bytes": self.config.max_bytes, "reconnect_every": self.config.reconnect_every},
            "counts": {"events": state.event_count, "frame_bytes_with_delimiters": state.frame_bytes, "archive_payload_bytes": state.archive_bytes, "attempts": state.attempts, "reconnects": state.reconnects, "overlap_observations": state.overlap_observations, "cursor_overlap_observations": state.overlap_observations if self.config.resume_field == CURSOR_FIELD else 0, "overlap_duplicate_count": state.overlap_duplicate_count, "caught_up_observations": state.caught_up_observations},
            "coverage": {"connected_seconds": state.connected_seconds, "connected_fraction_full_wall": state.connected_seconds / wall_seconds if wall_seconds else 0.0, "denominator": "full_wall_seconds_including_handshake_backoff"},
            "highwater": {"time_us": state.last_time_us, "cursor": state.last_cursor, "seq": state.last_seq},
            "stop_reason": state.stop_reason,
            "error": state.error,
            "files": list(files),
        }
        temp = path.with_suffix(".json.tmp")
        temp.write_bytes(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8"))
        os.replace(temp, path)


def build_manifest(config: CollectorConfig, state: _CaptureState, started_mono: float, *, complete: bool, files: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """Build a manifest payload for tests and audit tooling."""
    ended_mono = time.monotonic()
    wall_seconds = max(0.0, ended_mono - started_mono)
    return {"schema_version": SCHEMA_VERSION, "complete": complete, "incomplete": not complete, "wall_seconds": wall_seconds, "connected_seconds": state.connected_seconds, "connected_fraction_full_wall": state.connected_seconds / wall_seconds if wall_seconds else 0.0, "files": list(files), "stop_reason": state.stop_reason, "error": state.error}


def _parse_collections(values: list[str]) -> tuple[str, ...]:
    collections: list[str] = []
    for value in values:
        collections.extend(part.strip() for part in value.split(",") if part.strip())
    return tuple(collections) or DEFAULT_COLLECTIONS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="new absolute output directory outside the repository")
    parser.add_argument("--seconds", type=float, default=1800.0)
    parser.add_argument("--max-events", type=int, default=300_000)
    parser.add_argument("--max-bytes", type=int, default=1_000_000_000)
    parser.add_argument("--reconnect-every", type=float, default=300.0)
    parser.add_argument("--overlap-seconds", type=float, default=3.0)
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--resume-field", choices=(CURSOR_FIELD, LEGACY_CURSOR_FIELD), default=CURSOR_FIELD)
    parser.add_argument("--clock-domain", choices=(CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS, CLOCK_DOMAIN_LEGACY_PROVIDER_TIME_US), default=CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS)
    parser.add_argument("--collection", action="append", default=[])
    parser.add_argument("--max-reconnects", type=int, default=20)
    parser.add_argument("--retry-backoff", type=float, default=2.0)
    parser.add_argument("--connect-timeout", type=float, default=20.0)
    parser.add_argument("--log-level", default="INFO", choices=("DEBUG", "INFO", "WARNING", "ERROR"))
    return parser


async def _async_main(args: argparse.Namespace) -> int:
    logging.basicConfig(level=getattr(logging, args.log_level), format="%(asctime)s %(levelname)s %(message)s")
    config = CollectorConfig(output=args.output, seconds=args.seconds, max_events=args.max_events, max_bytes=args.max_bytes, reconnect_every=args.reconnect_every, overlap_seconds=args.overlap_seconds, endpoint=args.endpoint, collections=_parse_collections(args.collection), resume_field=args.resume_field, clock_domain=args.clock_domain, max_reconnects=args.max_reconnects, retry_backoff=args.retry_backoff, connect_timeout=args.connect_timeout)
    try:
        output = await JetstreamCollector(config).run()
    except (FileExistsError, ValueError, RuntimeError) as exc:
        LOGGER.error("%s", exc)
        return 2
    LOGGER.info("capture complete: %s", output)
    return 0


def main(argv: list[str] | None = None) -> int:
    return asyncio.run(_async_main(build_parser().parse_args(argv)))


if __name__ == "__main__":
    raise SystemExit(main())
