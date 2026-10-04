"""Literal frozen §5 SHA recipe. No retries, seed selection or contestants."""
from __future__ import annotations

import hashlib

from .payload import Exposure, build_bin, decode

FAMILIES = tuple(f"F{i:02}" for i in range(1, 14))
SPLITS = {"dev": 24, "locked": 64}


def draw(split: str, family: str, run: int, name: str, counter: int, modulus: int) -> int:
    if split not in SPLITS or family not in FAMILIES or type(run) is not int or not 0 <= run < SPLITS[split]:
        raise ValueError("invalid recipe identity")
    if type(counter) is not int or counter < 0 or type(modulus) is not int or modulus <= 0:
        raise ValueError("invalid draw")
    message = f"A5-PCV1/{split}/{family}/{run}/{name}/{counter}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(message).digest()[:8], "big") % modulus


def parameters(split: str, family: str, run: int) -> tuple[list[int], int]:
    p = list(range(24))
    for i in range(23, 0, -1):
        j = draw(split, family, run, "perm", i, i + 1)
        p[i], p[j] = p[j], p[i]
    return p, 256 + draw(split, family, run, "tau", 0, 128)


def ticks(split: str, family: str, run: int, member: str = "regular"):
    if member not in ("regular", "jitter") or (member == "jitter" and family != "F11"):
        raise ValueError("invalid twin")
    p, tau = parameters(split, family, run)
    a = [1000 if i in p[:6] else 0 for i in range(24)]
    b = [1000 if i in p[6:12] else 0 for i in range(24)]
    c = [1000 if i in p[12:18] else 0 for i in range(24)]
    gap = (1, 16, 64, 256)[run % 4]
    for k in range(1024):
        raw, kind = a.copy(), "OBS"
        probe = tau <= k < tau + 192
        if family == "F02" and probe:
            raw = b.copy()
        elif family in ("F03", "F04") and probe:
            for i in p[:3]:
                raw[i] = 250 if family == "F03" else 2000
        elif family == "F05" and probe:
            raw = [2 * x for x in a]
        elif family in ("F06", "F11") and probe:
            raw = [1000 if i in p[:5] + p[6:7] else 0 for i in range(24)]
        elif family == "F07" and probe:
            raw = [x + y for x, y in zip(a, b)]
        elif family == "F08" and probe:
            raw = [1000 + 10 * (2 * draw(split, family, run, "noise", 24 * k + i, 2) - 1)
                   if i in p[:6] else 0 for i in range(24)]
        elif family == "F09" and tau <= k < tau + gap:
            kind, raw = "SILENCE", [0] * 24
        elif family == "F10":
            if tau <= k < tau + 64:
                raw = b.copy()
            elif tau + 64 <= k < tau + 128:
                raw = c.copy()
        elif family == "F12":
            if k == tau:
                kind, raw = "UNKNOWN", None
            elif tau + 1 <= k <= tau + 64:
                raw = b.copy()
        elif family == "F13":
            raw = [2000 if probe else 1000] * 24
        offset = 500_000
        if member == "jitter":
            offset = 100_000 + draw(split, family, run, "jitter", k, 800_001)
        time_us = k * 1_000_000 + offset
        events = [Exposure(tuple(raw), time_us, time_us)] if kind == "OBS" else []
        line = build_bin(k, events, kind != "UNKNOWN")
        event = decode(line)
        if event["kind"] != kind:
            raise ValueError("recipe/build disagreement")
        evidence = {"k": k, "coverage_complete": kind != "UNKNOWN",
                    "events": [{"u": list(e.vector), "event_time_us": e.event_time_us,
                                "arrival_time_us": e.arrival_time_us} for e in events],
                    "aggregate_u": raw}
        yield line, evidence
