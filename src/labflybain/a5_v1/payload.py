"""Exact integer builder and strict contestant wire boundary (protocol §§1–2)."""
from __future__ import annotations

import json
from dataclasses import dataclass

CHANNELS = 24
TOTAL = 240_000_000
TICKS = 1024


def integer(value: object, lower: int, upper: int) -> bool:
    return type(value) is int and lower <= value <= upper


def vector(value: object, upper: int) -> bool:
    return isinstance(value, (list, tuple)) and len(value) == CHANNELS and all(
        integer(x, 0, upper) for x in value
    )


def normalize(raw: list[int] | tuple[int, ...]) -> list[int]:
    if not vector(raw, 64_000_000):
        raise ValueError("invalid aggregate exposure")
    minimum = min(raw)
    a = [x - minimum for x in raw]
    total = sum(a)
    if total == 0:
        return [0] * CHANNELS
    divisions = [divmod(TOTAL * x, total) for x in a]
    q = [floor for floor, _ in divisions]
    order = sorted(range(CHANNELS), key=lambda i: (-divisions[i][1], i))
    for i in order[:TOTAL - sum(q)]:
        q[i] += 1
    return q


def validate_event(event: object) -> None:
    if not isinstance(event, dict) or list(event) != ["v", "k", "kind", "q"]:
        raise ValueError("wire keys/order differ from SensoryEventV1-A5")
    if type(event["v"]) is not int or event["v"] != 1:
        raise ValueError("version must be integer 1")
    if not integer(event["k"], 0, TICKS - 1):
        raise ValueError("invalid clock")
    kind, q = event["kind"], event["q"]
    if kind == "UNKNOWN":
        if q is not None:
            raise ValueError("UNKNOWN requires null")
    elif kind in ("OBS", "SILENCE"):
        if not vector(q, TOTAL) or not isinstance(q, list):
            raise ValueError("invalid transmitted vector")
        if kind == "SILENCE" and any(q):
            raise ValueError("SILENCE requires zeroes")
        if kind == "OBS" and sum(q) not in (0, TOTAL):
            raise ValueError("OBS sum differs from frozen normalization")
    else:
        raise ValueError("invalid kind")


def encode(k: int, kind: str, q: list[int] | None) -> bytes:
    event = {"v": 1, "k": k, "kind": kind, "q": q}
    validate_event(event)
    return (json.dumps(event, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def decode(line: bytes) -> dict:
    try:
        event = json.loads(line)
        validate_event(event)
        if encode(event["k"], event["kind"], event["q"]) != line:
            raise ValueError("noncanonical wire bytes")
    except (UnicodeError, json.JSONDecodeError, TypeError, KeyError) as exc:
        raise ValueError("invalid SensoryEventV1-A5 bytes") from exc
    return event


@dataclass(frozen=True)
class Exposure:
    """Builder-only event: integer microtime, original bin and arrival time."""
    vector: tuple[int, ...]
    event_time_us: int
    arrival_time_us: int


def build_bin(k: int, events: list[Exposure], complete: bool) -> bytes:
    if not integer(k, 0, TICKS - 1) or type(complete) is not bool or len(events) > 64:
        raise ValueError("invalid bin/coverage/event count")
    for event in events:
        if not isinstance(event, Exposure) or not vector(event.vector, 1_000_000):
            raise ValueError("invalid event exposure")
        if not integer(event.event_time_us, k * 1_000_000, (k + 1) * 1_000_000 - 1):
            raise ValueError("event outside fixed bin")
        if type(event.arrival_time_us) is not int or event.arrival_time_us < event.event_time_us:
            raise ValueError("invalid arrival time")
    if not complete or any(e.arrival_time_us >= (k + 1) * 1_000_000 for e in events):
        return encode(k, "UNKNOWN", None)
    if not events:
        return encode(k, "SILENCE", [0] * CHANNELS)
    raw = [sum(e.vector[i] for e in events) for i in range(CHANNELS)]
    return encode(k, "OBS", normalize(raw))
