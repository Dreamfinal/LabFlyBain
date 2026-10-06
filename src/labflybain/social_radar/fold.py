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
    envelope_path, frames_path, _manifest = _directory_files(path)
    expected_local_seq = 0
    expected_offset = 0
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


class Fold:
    """Arrival-order fold preserving every distinct operation and tombstone."""

    def __init__(self) -> None:
        self.operations: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.operation_order: list[tuple[Any, ...]] = []
        self.active_records: dict[tuple[Any, ...], dict[str, Any]] = {}
        self.tombstones: dict[tuple[Any, ...], Tombstone] = {}
        self._latest_time_us: dict[tuple[Any, ...], int] = {}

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
        out_of_order = isinstance(time_us, int) and previous_time is not None and time_us < previous_time
        self.operations[op_id] = dict(event)
        self.operation_order.append(op_id)
        if isinstance(time_us, int):
            self._latest_time_us[key] = max(previous_time or time_us, time_us)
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
