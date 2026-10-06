"""Evidence verification and arrival-order idempotent folding for LAB-002."""
from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any


class EvidenceError(ValueError):
    """Raised when a raw capture cannot be verified against its evidence index."""


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceError(f"invalid JSON evidence: {path}: {exc}") from exc


def _verify_pin(path: Path, expected: Mapping[str, Any]) -> None:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    actual = digest.hexdigest()
    if actual != expected.get("sha256"):
        raise EvidenceError(f"file hash mismatch for {path.name}: {actual} != {expected.get('sha256')}")
    expected_bytes = expected.get("bytes")
    if expected_bytes is not None and path.stat().st_size != expected_bytes:
        raise EvidenceError(f"file size mismatch for {path.name}")


def _directory_files(rawpath: Path) -> tuple[Path, Path | None, Mapping[str, Any] | None]:
    if rawpath.is_dir():
        manifest_path = rawpath / "manifest.json"
        if not manifest_path.exists():
            raise EvidenceError(f"capture has no manifest.json: {rawpath}")
        manifest = _load_json(manifest_path)
        envelopes = rawpath / "envelopes.ndjson"
        frames = rawpath / "frames.ndjson"
        if not envelopes.exists():
            raise EvidenceError(f"capture has no envelopes.ndjson: {rawpath}")
        if not frames.exists():
            raise EvidenceError(f"capture has no frames.ndjson: {rawpath}")
        for pin in manifest.get("files", ()):
            candidate = rawpath / str(pin["path"])
            if not candidate.exists():
                raise EvidenceError(f"manifest-pinned file is missing: {candidate.name}")
            _verify_pin(candidate, pin)
        return envelopes, frames, manifest
    if rawpath.name == "envelopes.ndjson":
        frames = rawpath.with_name("frames.ndjson")
        return rawpath, frames if frames.exists() else None, None
    if rawpath.suffix in {".jsonl", ".ndjson"}:
        return rawpath, None, None
    raise EvidenceError(f"rawpath must be a capture directory or NDJSON file: {rawpath}")


def _read_frame(frames: Path, offset: int, length: int, expected_hash: str) -> bytes:
    with frames.open("rb") as handle:
        handle.seek(offset)
        raw = handle.read(length)
        delimiter = handle.read(1)
    if len(raw) != length or delimiter not in {b"\n", b""}:
        raise EvidenceError(f"invalid frame offset/length at {offset}")
    if _sha256(raw) != expected_hash:
        raise EvidenceError(f"frame hash mismatch at {offset}")
    return raw


def iter_envelopes(rawpath: str | Path, *, allow_embedded: bool = False) -> Iterator[dict[str, Any]]:
    """Yield verified envelopes in recorded arrival order; never replay-sort them."""
    path = Path(rawpath).expanduser().resolve()
    envelope_path, frames_path, manifest = _directory_files(path)
    canonical_cursor = (
        isinstance(manifest, Mapping)
        and isinstance(manifest.get("source"), Mapping)
        and manifest["source"].get("cursor_field") == "cursor"
    )
    expected_local_seq = 0
    expected_offset = 0
    previous_cursor: int | None = None
    previous_received_ns: int | None = None
    cursor_frame_hashes: dict[int, str] = {}
    with envelope_path.open("rb") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                envelope = json.loads(line)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise EvidenceError(f"invalid envelope line {line_number}: {exc}") from exc
            if not isinstance(envelope, dict):
                raise EvidenceError(f"envelope line {line_number} is not an object")
            if "local_seq" in envelope and envelope["local_seq"] != expected_local_seq:
                raise EvidenceError(f"local_seq discontinuity at envelope {line_number}")
            verified_frame = False
            if frames_path is not None and {"frame_offset", "frame_length", "frame_sha256"} <= envelope.keys():
                if int(envelope["frame_offset"]) != expected_offset:
                    raise EvidenceError(f"frame offset discontinuity at envelope {line_number}")
                raw = _read_frame(
                    frames_path,
                    int(envelope["frame_offset"]),
                    int(envelope["frame_length"]),
                    str(envelope["frame_sha256"]),
                )
                try:
                    frame = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise EvidenceError(f"invalid raw frame at envelope {line_number}: {exc}") from exc
                verified = dict(envelope)
                verified["event"] = frame
                envelope = verified
                verified_frame = True
            elif "event" not in envelope or not allow_embedded:
                raise EvidenceError(
                    f"envelope {line_number} has no pinned raw frame; pass allow_embedded=True only for synthetic evidence"
                )
            if verified_frame:
                expected_offset += int(envelope["frame_length"]) + 1
            cursor = _optional(envelope, "cursor")
            if canonical_cursor and (type(cursor) is not int or cursor < 0):
                raise EvidenceError(f"canonical cursor must be a non-negative integer at envelope {line_number}")
            if cursor is not None and type(cursor) is not int:
                raise EvidenceError(f"cursor must be an integer at envelope {line_number}")
            if cursor is not None:
                if previous_cursor is not None and cursor < previous_cursor:
                    raise EvidenceError(f"cursor regression at envelope {line_number}")
                frame_hash = str(envelope.get("frame_sha256", ""))
                prior_hash = cursor_frame_hashes.get(cursor)
                if prior_hash is not None and frame_hash != prior_hash:
                    raise EvidenceError(f"cursor {cursor} reused for different frame at envelope {line_number}")
                cursor_frame_hashes[cursor] = frame_hash
                previous_cursor = cursor
            if canonical_cursor:
                frame_event = envelope.get("event")
                if not isinstance(frame_event, Mapping) or type(frame_event.get("cursor")) is not int or frame_event["cursor"] < 0:
                    raise EvidenceError(f"canonical frame cursor must be a non-negative integer at envelope {line_number}")
                if frame_event["cursor"] != cursor:
                    raise EvidenceError(f"envelope/frame cursor mismatch at envelope {line_number}")
            received_ns = envelope.get("received_monotonic_ns")
            if isinstance(received_ns, bool) or not isinstance(received_ns, int) or received_ns < 0:
                raise EvidenceError(f"invalid received_monotonic_ns at envelope {line_number}")
            if previous_received_ns is not None and received_ns < previous_received_ns:
                raise EvidenceError(f"received_monotonic_ns regression at envelope {line_number}")
            previous_received_ns = received_ns
            expected_local_seq += 1
            yield envelope


def _event_payload(event: Mapping[str, Any]) -> dict[str, Any]:
    frame = event.get("event")
    if isinstance(frame, Mapping):
        return dict(frame)
    return dict(event)


def _commit(event: Mapping[str, Any]) -> dict[str, Any]:
    frame = _event_payload(event)
    commit = frame.get("commit")
    return dict(commit) if isinstance(commit, Mapping) else {}


def _optional(event: Mapping[str, Any], key: str) -> Any:
    if key in event:
        return event[key]
    frame = _event_payload(event)
    return frame.get(key)


def _operation_key(event: Mapping[str, Any]) -> tuple[Any, ...]:
    commit = _commit(event)
    did = _event_payload(event).get("did")
    collection = commit.get("collection", event.get("collection"))
    rkey = commit.get("rkey")
    return (did, collection, rkey)


def _operation_id(event: Mapping[str, Any]) -> tuple[Any, ...]:
    commit = _commit(event)
    return (
        _operation_key(event),
        commit.get("operation", event.get("operation")),
        commit.get("rev", event.get("rev")),
        commit.get("cid", event.get("cid")),
        _optional(event, "time_us"),
    )


class ApplyResult(dict[str, Any]):
    """Mapping result whose string form and equality expose the status directly."""

    def __init__(self, status: str, **fields: Any) -> None:
        super().__init__(status=status, **fields)
        self.status = status

    def __str__(self) -> str:
        return self.status

    def __eq__(self, other: object) -> bool:
        if isinstance(other, str):
            return self.status == other
        return dict.__eq__(self, other)


@dataclass(frozen=True)
class Tombstone:
    key: tuple[Any, ...]
    operation: str
    time_us: Any
    cid: Any
    rev: Any
    received_at_utc: Any
    cursor: Any = None
    seq: Any = None
    received_monotonic_ns: Any = None


class Fold:
    """Arrival-order fold preserving every distinct operation and tombstone."""

    def __init__(self, *, clock_domain: str | None = None) -> None:
        if clock_domain not in {None, "received_monotonic_ns", "legacy_provider_time_us"}:
            raise ValueError("unsupported fold clock domain")
        self.clock_domain = clock_domain
        self.operations: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.operation_order: list[tuple[Any, ...]] = []
        self.active_records: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.tombstones: dict[tuple[Any, ...], Tombstone] = {}
        self._latest_time_us: dict[tuple[Any, ...], int] = {}
        self._latest_order: dict[tuple[Any, ...], int] = {}

    def apply(self, event: Mapping[str, Any]) -> ApplyResult:
        if not isinstance(event, Mapping):
            raise TypeError("Fold.apply expects a mapping envelope")
        op_id = _operation_id(event)
        key = _operation_key(event)
        if op_id in self.operations:
            return ApplyResult("duplicate", key=key, operation_id=op_id, event=event)
        commit = _commit(event)
        operation = str(commit.get("operation", event.get("operation", "")))
        if operation not in {"create", "update", "delete"} or any(part is None for part in key):
            return ApplyResult("ignored", key=key, operation_id=op_id, event=event)
        time_us = _optional(event, "time_us")
        previous_time = self._latest_time_us.get(key)
        cursor = _optional(event, "cursor")
        receive_ns = _optional(event, "received_monotonic_ns")
        # Jetstream's cursor is the transport/order key whenever available.
        # For legacy captures, the explicitly selected provider-time domain is
        # retained. Local receive time is the repaired decision clock and is
        # naturally arrival ordered, but remains checked when supplied.
        if type(cursor) is int:
            order_value = cursor
        elif self.clock_domain == "received_monotonic_ns":
            order_value = receive_ns if isinstance(receive_ns, int) else None
        else:
            order_value = time_us if isinstance(time_us, int) else None
        previous_order = self._latest_order.get(key)
        out_of_order = isinstance(order_value, int) and previous_order is not None and order_value < previous_order
        self.operations[op_id] = dict(event)
        self.operation_order.append(op_id)
        if isinstance(time_us, int):
            self._latest_time_us[key] = max(previous_time or time_us, time_us)
        if isinstance(order_value, int):
            self._latest_order[key] = max(previous_order or order_value, order_value)
        if out_of_order:
            return ApplyResult("out_of_order", key=key, operation_id=op_id, event=event)
        if operation == "delete":
            tombstone = Tombstone(
                key=key,
                operation=operation,
                time_us=time_us,
                cid=commit.get("cid", event.get("cid")),
                rev=commit.get("rev", event.get("rev")),
                received_at_utc=event.get("received_at_utc"),
                cursor=cursor,
                seq=_optional(event, "seq"),
                received_monotonic_ns=receive_ns,
            )
            self.tombstones[key] = tombstone
            self.active_records.pop(key, None)
            status = "tombstone"
        else:
            record = {
                "key": key,
                "did": _event_payload(event).get("did"),
                "collection": commit.get("collection", event.get("collection")),
                "rkey": commit.get("rkey"),
                "operation": operation,
                "record": commit.get("record"),
                "cid": commit.get("cid", event.get("cid")),
                "rev": commit.get("rev", event.get("rev")),
                "time_us": time_us,
                "cursor": _optional(event, "cursor"),
                "seq": _optional(event, "seq"),
                "received_at_utc": event.get("received_at_utc"),
                "received_monotonic_ns": event.get("received_monotonic_ns"),
                "clock_domain": self.clock_domain,
            }
            self.active_records[key] = record
            self.tombstones.pop(key, None)
            status = "applied"
        return ApplyResult(status, key=key, operation_id=op_id, event=event, record=self.active_records.get(key), tombstone=self.tombstones.get(key))

    @property
    def active(self) -> dict[tuple[Any, ...], dict[str, Any]]:
        return self.active_records

    @property
    def records(self) -> dict[tuple[Any, ...], dict[str, Any]]:
        return self.active_records

    def audit_operations(self) -> Iterator[dict[str, Any]]:
        for operation_id in self.operation_order:
            yield self.operations[operation_id]
