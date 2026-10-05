"""Dev-only shared S60 input, guard, scheduler, and numeric harness.

The benchmark boundary deliberately has no dataset or evaluator identity.  A
worker can therefore receive only the stored JSONL bytes (and an optional
warm-up stream).  The decoder is the one place where integer payload values
become binary64 values; both frozen numeric adapters consume that same tuple.

This module does not replace or modify :mod:`code`, :mod:`fly`, or
:mod:`payload`.  The adapters below are small, metadata-free implementations
of their already-frozen recurrences so that the shared harness can bracket
only numeric update/request work for ``process_time_ns``.
"""

from __future__ import annotations

from array import array
from dataclasses import dataclass
import hashlib
import json
import math
import struct
from typing import Iterable, Iterator, Sequence

try:  # Supports the package path and the flat worker staging used by S60.
    from . import payload
except ImportError:  # pragma: no cover - exercised by the isolated worker.
    import payload  # type: ignore[no-redef]


CHANNELS = 24
TOTAL = 240_000_000
TICKS = 1024
WINDOW = 64
WINDOW_GRANTS = 4

CODE_PARAMETERS = (0.05, 0.10, 0.05, 0.90, 0.50)
CODE_THRESHOLD = float.fromhex("0x1.64b1e5e797e9ap+1")
FLY_ALPHA = 0.05
FLY_BETA = 0.01
FLY_THRESHOLD = float.fromhex("0x1.b27a5bdadee8fp-3")


def _hex(value: float) -> str:
    """Canonical binary64 spelling, including positive zero."""

    return float.hex(0.0 if value == 0.0 else value)


def _hex_values(values: Iterable[float]) -> list[str]:
    return [_hex(value) for value in values]


@dataclass(frozen=True)
class DecodedEvent:
    """The only contestant-facing result of shared decoding.

    ``q`` and the original line are intentionally not retained.  The integer
    wire representation is an evaluator concern; numeric code sees only the
    shared binary64 tuple ``s``.  Iteration follows the compact ``kind, k, s``
    API used by workers.
    """

    kind: str
    k: int
    s: tuple[float, ...] | None

    def __iter__(self) -> Iterator[object]:
        yield self.kind
        yield self.k
        yield self.s


class SharedDecoder:
    """Strict one-pass decoder for the frozen A5 contestant wire format."""

    __slots__ = ("decode_count",)

    def __init__(self) -> None:
        self.decode_count = 0

    def decode(self, line: bytes) -> DecodedEvent:
        # payload.decode performs the canonical-byte check.  It is called once
        # here and the returned integers are divided exactly once below.
        event = payload.decode(line)
        self.decode_count += 1
        q = event["q"]
        s = None if q is None else tuple(value / 1_000_000.0 for value in q)
        return DecodedEvent(event["kind"], event["k"], s)

    decode_line = decode


def decode_event(line: bytes) -> DecodedEvent:
    """Convenience one-shot shared decode."""

    return SharedDecoder().decode(line)


class ReliabilityGuard:
    """Shared consecutive-clock and UNKNOWN quarantine guard.

    The guard advances the clock for every valid tick, including UNKNOWN.  An
    UNKNOWN tick and every suffix tick are quarantined.  Reset is the only way
    to clear taint or rewind the run clock.
    """

    __slots__ = ("next_k", "tainted", "quarantine_ticks")

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.next_k = 0
        self.tainted = False
        self.quarantine_ticks = 0

    def advance(self, event: DecodedEvent | int, kind: str | None = None) -> bool:
        """Advance from either a decoded event or ``(k, kind)`` pair."""

        if isinstance(event, DecodedEvent):
            k, event_kind = event.k, event.kind
        elif type(event) is int and kind is not None:
            k, event_kind = event, kind
        else:
            raise TypeError("guard requires DecodedEvent or (k, kind)")
        if k != self.next_k or self.next_k >= TICKS:
            raise ValueError("not consecutive scheduled clock")
        self.next_k += 1
        if event_kind not in ("OBS", "SILENCE", "UNKNOWN"):
            raise ValueError("invalid kind")
        if event_kind == "UNKNOWN":
            self.tainted = True
        if self.tainted:
            self.quarantine_ticks += 1
            return False
        return True


class CausalScheduler:
    """Identical 4-per-64 causal scheduler for both contestants.

    Requests are considered once, at their tick.  The first four requests in a
    fixed window are granted.  Denials are dropped; there is no queue,
    carryover, future ranking, or feedback to a controller.
    """

    __slots__ = ("max_requests", "window", "next_k", "used", "last_grant")

    def __init__(self, max_requests: int = WINDOW_GRANTS, window: int = WINDOW) -> None:
        if type(max_requests) is not int or max_requests < 0:
            raise ValueError("invalid scheduler grant limit")
        if type(window) is not int or window <= 0:
            raise ValueError("invalid scheduler window")
        self.max_requests = max_requests
        self.window = window
        self.reset()

    def reset(self) -> None:
        self.next_k = 0
        self.used = 0
        self.last_grant = False

    def grant(self, k: int | bool, request: bool | None = None) -> bool:
        # Accept grant(request) as a small convenience for sequential workers;
        # grant(k, request) remains the explicit and preferred API.
        if request is None:
            request = bool(k)
            k = self.next_k
        if type(k) is not int or k != self.next_k or k < 0:
            raise ValueError("not consecutive scheduled scheduler clock")
        if type(request) is not bool:
            raise TypeError("scheduler request must be bool")
        if k % self.window == 0:
            self.used = 0
        self.next_k += 1
        self.last_grant = bool(request and self.used < self.max_requests)
        if self.last_grant:
            self.used += 1
        return self.last_grant

    step = grant
    submit = grant


class _NumericAdapter:
    """Common reset/taint surface for the two frozen numeric adapters."""

    tainted: bool
    last_diagnostics: dict[str, object] | None

    def mark_tainted(self) -> None:
        self.tainted = True
        state = self.state_hex()
        if "w" in state:
            self.last_diagnostics = {"w_before": state, "w_after": state,
                                     "x": None, "r": None}
        else:
            self.last_diagnostics = {"state_before": state, "state_after": state}

    def _validate_input(self, s: Sequence[float] | None, kind: str) -> None:
        if kind not in ("OBS", "SILENCE", "UNKNOWN"):
            raise ValueError("invalid kind")
        if kind == "UNKNOWN":
            if s is not None:
                raise ValueError("UNKNOWN requires null shared input")
            return
        if not isinstance(s, (tuple, list)) or len(s) != CHANNELS:
            raise ValueError("known event requires 24 shared channels")
        if any(not math.isfinite(value) for value in s):
            raise ArithmeticError("non-finite shared input")

    def validate(self) -> None:
        """Raise if persistent numeric state is outside frozen safety bounds."""

        raise NotImplementedError


class CodeNumeric(_NumericAdapter):
    """Frozen Adaptive24 recurrence consuming shared normalized ``s``."""

    __slots__ = ("parameters", "b", "f", "v", "P", "N", "tainted", "last_diagnostics")

    def __init__(self, parameters: Sequence[float] = CODE_PARAMETERS) -> None:
        if tuple(parameters) not in (CODE_PARAMETERS,):
            raise ValueError("only frozen selected Code parameters are allowed")
        self.parameters = tuple(parameters)
        self.reset()

    def reset(self) -> None:
        self.b = array("d", [0.0] * CHANNELS)
        self.f = array("d", [0.0] * CHANNELS)
        self.v = array("d", [1.0] * CHANNELS)
        self.P = array("d", [0.0] * CHANNELS)
        self.N = array("d", [0.0] * CHANNELS)
        self.tainted = False
        self.last_diagnostics = None

    def state_bytes(self) -> bytes:
        return b"".join(values.tobytes() for values in (self.b, self.f, self.v, self.P, self.N))

    def state_hex(self) -> dict[str, list[str]]:
        return {name: _hex_values(getattr(self, name)) for name in ("b", "f", "v", "P", "N")}

    def validate(self) -> None:
        for values, upper in ((self.b, 240.0), (self.f, 240.0), (self.v, 57600.0),
                              (self.P, 24000.0), (self.N, 24000.0)):
            if any(not math.isfinite(x) or x < -1e-8 or x > upper + 1e-8 for x in values):
                raise ArithmeticError("frozen numeric state bounds violated")

    def update(
        self, s: Sequence[float] | None, kind: str, theta: float | None = None
    ) -> tuple[float | None, bool | None]:
        self._validate_input(s, kind)
        if kind == "UNKNOWN":
            self.mark_tainted()
        before = self.state_hex()
        if self.tainted:
            self.last_diagnostics = {"state_before": before, "state_after": before}
            return None, None
        score, request = self.update_numeric(s, kind, theta)
        self.validate()
        if not math.isfinite(score) or not -1e-8 <= score <= 1000000.0 + 1e-8:
            raise ArithmeticError("frozen score bounds violated")
        after = self.state_hex()
        self.last_diagnostics = {
            "state_before": before, "state_after": after,
            "score": _hex(score), "request": request,
        }
        return score, request

    def update_numeric(
        self, s: Sequence[float] | None, kind: str, theta: float | None = None
    ) -> tuple[float | None, bool | None]:
        """Pure recurrence/request section for the CPU timing bracket.

        Shared decoding, input validation, safety validation and diagnostics
        are deliberately outside this method.
        """

        if kind == "UNKNOWN":
            self.tainted = True
        if self.tainted:
            return None, None
        lb, lf, lv, rho, kappa = self.parameters
        bn, fn, vn, pn, nn = (array("d", [0.0] * CHANNELS) for _ in range(5))
        sd = sz = sf = peak = 0.0
        for i in range(CHANNELS):
            d = s[i] - self.b[i]
            z = d / math.sqrt(self.v[i] + 1.0)
            pn[i] = max(0.0, (rho * self.P[i] + z) - kappa)
            nn[i] = max(0.0, (rho * self.N[i] - z) - kappa)
            sd = sd + abs(d)
            sz = sz + abs(z)
            sf = sf + abs(self.f[i] - self.b[i])
            peak = max(peak, max(pn[i], nn[i]))
            bn[i] = self.b[i] + lb * d
            fn[i] = self.f[i] + lf * (s[i] - self.f[i])
            vn[i] = self.v[i] + lv * (d * d - self.v[i])
        score = max((sd / 24.0) / 10.0, sz / 24.0,
                    (sf / 24.0) / 10.0, peak / 8.0)
        request = None if theta is None else (kind == "OBS" and score > theta)
        self.b, self.f, self.v, self.P, self.N = bn, fn, vn, pn, nn
        return score, request

    step = update


class FlyNumeric(_NumericAdapter):
    """Frozen PN24 negative-image recurrence consuming shared normalized ``s``."""

    __slots__ = ("alpha", "beta", "w", "tainted", "last_diagnostics")

    def __init__(self, alpha: float = FLY_ALPHA, beta: float = FLY_BETA) -> None:
        if alpha != FLY_ALPHA or beta != FLY_BETA:
            raise ValueError("only frozen selected Fly parameters are allowed")
        self.alpha, self.beta = alpha, beta
        self.reset()

    def reset(self) -> None:
        self.w = array("d", [0.0] * CHANNELS)
        self.tainted = False
        self.last_diagnostics = None

    def state_bytes(self) -> bytes:
        return self.w.tobytes()

    def state_hex(self) -> dict[str, list[str]]:
        return {"w": _hex_values(self.w)}

    def validate(self) -> None:
        if any(not math.isfinite(value) or value < -1e-10 or value > 240.0 + 1e-10
               for value in self.w):
            raise ArithmeticError("frozen Fly numeric state bounds violated")

    def update(
        self, s: Sequence[float] | None, kind: str, theta: float | None = None
    ) -> tuple[float | None, bool | None]:
        self._validate_input(s, kind)
        if kind == "UNKNOWN":
            self.mark_tainted()
        before = self.state_hex()
        if self.tainted:
            self.last_diagnostics = {
                "w_before": before, "w_after": before, "x": None, "r": None,
            }
            return None, None

        result = self.update_numeric(s, kind, theta)
        r, request = result
        self.validate()
        if not math.isfinite(r) or r < -1e-10 or r > 1.0 + 1e-10:
            raise ArithmeticError("frozen scalar response bounds violated")
        after = self.state_hex()
        # The pure method intentionally does not retain x; this wrapper is for
        # diagnostics and is outside the timed numeric section.
        x = [_hex(max(s[i] - float.fromhex(before["w"][i]), 0.0)) for i in range(CHANNELS)]
        self.last_diagnostics = {
            "w_before": before, "w_after": after,
            "x": x, "r": _hex(r),
        }
        return result

    def update_numeric(
        self, s: Sequence[float] | None, kind: str, theta: float | None = None
    ) -> tuple[float | None, bool | None]:
        """Pure recurrence/request section for the CPU timing bracket."""

        if kind == "UNKNOWN":
            self.tainted = True
        if self.tainted:
            return None, None
        old = self.w
        x = array("d", [0.0] * CHANNELS)
        for i in range(CHANNELS):
            delta = s[i] - old[i]
            x[i] = delta if delta > 0.0 else 0.0
        total_x = 0.0
        for value in x:
            total_x = total_x + value
        r = total_x / 240.0
        request = None if theta is None else (kind == "OBS" and r > theta)
        new = array("d", [0.0] * CHANNELS)
        decay = 1.0 - self.beta
        for i in range(CHANNELS):
            decayed = decay * old[i]
            increment = self.alpha * x[i]
            new[i] = decayed + increment
        self.w = new
        return r, request

    step = update


def canonical(value: object) -> bytes:
    """Legacy-compatible deterministic JSON line encoding."""

    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def quality_row_bytes(row: dict[str, object]) -> bytes:
    return canonical(row)


def quality_rows_sha256(rows: Iterable[dict[str, object]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(quality_row_bytes(row))
    return digest.hexdigest()


def state_score_sha256(states_and_scores: Iterable[tuple[bytes, float | None]]) -> str:
    """Hash state bytes and score bytes exactly as the legacy S50 replays."""

    digest = hashlib.sha256()
    for state, score in states_and_scores:
        digest.update(state)
        digest.update(b"A" if score is None else struct.pack("=d", score))
    return digest.hexdigest()


def _quality_row(
    event: DecodedEvent,
    guard: bool,
    score: float | None,
    request: bool | None,
    grant: bool,
    diagnostics: dict[str, object] | None,
) -> dict[str, object]:
    """Build a deterministic legacy-shaped quality row without file metadata."""

    row: dict[str, object] = {
        "k": event.k,
        "kind": event.kind,
        "guard": not guard,
        "score": None if score is None else _hex(score),
        "request": request,
        "grant": grant,
        "denial": request is True and not grant,
        "delivery": grant,
    }
    if diagnostics is not None and "w_before" in diagnostics:
        row.update({key: diagnostics.get(key) for key in ("w_before", "w_after", "x", "r")})
    elif diagnostics is not None:
        row.update({"code_before": diagnostics.get("state_before"),
                    "code_after": diagnostics.get("state_after"),
                    "code_diagnostics": diagnostics})
    else:
        row.update({"code_before": None, "code_after": None, "code_diagnostics": None})
    return row


class SharedHarness:
    """Compose the shared boundary around one frozen numeric adapter."""

    __slots__ = ("decoder", "guard", "scheduler", "numeric", "theta", "rows")

    def __init__(
        self,
        numeric: CodeNumeric | FlyNumeric,
        theta: float | None = None,
        *,
        decoder: SharedDecoder | None = None,
        guard: ReliabilityGuard | None = None,
        scheduler: CausalScheduler | None = None,
    ) -> None:
        self.numeric = numeric
        self.theta = theta
        self.decoder = decoder or SharedDecoder()
        self.guard = guard or ReliabilityGuard()
        self.scheduler = scheduler or CausalScheduler()
        self.rows: list[dict[str, object]] = []

    def reset(self) -> None:
        self.decoder.decode_count = 0
        self.guard.reset()
        self.scheduler.reset()
        self.numeric.reset()
        self.rows.clear()

    def numeric_update(
        self, s: Sequence[float] | None, kind: str, theta: float | None = None
    ) -> tuple[float | None, bool | None]:
        """Call only the numeric update/request section.

        Workers place their ``process_time_ns`` bracket around this method.
        Decoder, guard, scheduler, diagnostics and deterministic logging remain
        outside that bracket.
        """

        return self.numeric.update_numeric(s, kind, self.theta if theta is None else theta)

    def process(self, line: bytes) -> dict[str, object]:
        event = self.decoder.decode(line)
        before = self.numeric.state_hex()
        allowed = self.guard.advance(event)
        x = None
        if allowed and isinstance(self.numeric, FlyNumeric):
            x = [_hex(max(s - w, 0.0)) for s, w in zip(event.s, self.numeric.w)]
        if event.kind == "UNKNOWN":
            self.numeric.mark_tainted()
        if allowed:
            score, request = self.numeric_update(event.s, event.kind)
            self.numeric.validate()
            if isinstance(self.numeric, CodeNumeric):
                if not math.isfinite(score) or not -1e-8 <= score <= 1000000.0 + 1e-8:
                    raise ArithmeticError("frozen score bounds violated")
            elif not math.isfinite(score) or not -1e-10 <= score <= 1.0 + 1e-10:
                raise ArithmeticError("frozen scalar response bounds violated")
        else:
            score, request = None, None
        after = self.numeric.state_hex()
        if isinstance(self.numeric, FlyNumeric):
            self.numeric.last_diagnostics = {
                "w_before": before, "w_after": after,
                "x": x, "r": None if score is None else _hex(score),
            }
        else:
            self.numeric.last_diagnostics = {"state_before": before, "state_after": after,
                                             "score": None if score is None else _hex(score),
                                             "request": request}
        grant = self.scheduler.grant(event.k, request is True)
        row = _quality_row(event, allowed, score, request, grant, self.numeric.last_diagnostics)
        self.rows.append(row)
        return row

    def replay(self, lines: Iterable[bytes], *, reset: bool = True) -> list[dict[str, object]]:
        if reset:
            self.reset()
        for line in lines:
            self.process(line)
        return list(self.rows)


# Names used by the isolated worker manifest.  The descriptive names above
# remain available for direct package users.
NumericCode = CodeNumeric
NumericFly = FlyNumeric


__all__ = [
    "CHANNELS", "TOTAL", "TICKS", "WINDOW", "WINDOW_GRANTS",
    "CODE_PARAMETERS", "CODE_THRESHOLD", "FLY_ALPHA", "FLY_BETA", "FLY_THRESHOLD",
    "DecodedEvent", "SharedDecoder", "decode_event", "ReliabilityGuard", "CausalScheduler",
    "CodeNumeric", "FlyNumeric", "NumericCode", "NumericFly", "SharedHarness", "canonical", "quality_row_bytes",
    "quality_rows_sha256", "state_score_sha256",
]
