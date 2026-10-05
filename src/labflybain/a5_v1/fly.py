"""Exact A5-Fly-AL2020-PN24-V1 core (Protocol V1, section 3).

The controller deliberately exposes only its scalar response and request.  The
per-channel negative-image response is a transient working value and is not
stored as controller state; callers that need diagnostics can reconstruct it
from the pre-step weights and the event.
"""

from __future__ import annotations

from array import array
import math


CHANNELS = 24
TOTAL = 240_000_000
TICKS = 1024


class PN24:
    """The frozen PN24 negative-image Fly controller."""

    ALPHA = 0.05
    BETA = 0.01

    __slots__ = ("w", "tainted", "next_k")

    def __init__(self) -> None:
        self.w = array("d", [0.0] * CHANNELS)
        self.tainted = False
        self.next_k = 0

    @staticmethod
    def _validate_event(event: object) -> tuple[int, str, object]:
        if not isinstance(event, dict) or list(event) != ["v", "k", "kind", "q"]:
            raise ValueError("event keys/order differ from SensoryEventV1-A5")
        if type(event["v"]) is not int or event["v"] != 1:
            raise ValueError("version must be integer 1")
        try:
            k = event["k"]
            kind = event["kind"]
            q = event["q"]
        except KeyError as exc:
            raise ValueError("event is missing a required field") from exc
        if type(k) is not int or not 0 <= k < TICKS:
            raise ValueError("invalid clock")
        if kind not in ("OBS", "SILENCE", "UNKNOWN"):
            raise ValueError("invalid kind")
        if kind == "UNKNOWN":
            if q is not None:
                raise ValueError("UNKNOWN requires null q")
            return k, kind, q
        if not isinstance(q, (list, tuple)) or len(q) != CHANNELS:
            raise ValueError("known event requires 24 channels")
        if any(type(value) is not int or not 0 <= value <= TOTAL for value in q):
            raise ValueError("invalid transmitted channel value")
        if kind == "SILENCE" and any(q):
            raise ValueError("SILENCE requires zeroes")
        if kind == "OBS" and sum(q) not in (0, TOTAL):
            raise ValueError("OBS sum differs from frozen normalization")
        return k, kind, q

    @staticmethod
    def _check_bounds(values: object, upper: float, what: str) -> None:
        for value in values:
            if not math.isfinite(value) or value < -1e-10 or value > upper + 1e-10:
                raise ArithmeticError(f"frozen {what} bounds violated")

    def step(self, event: object, threshold: float | None = None):
        """Process one scheduled event and return ``(r, request)``.

        ``request`` is ``None`` when no threshold is supplied, otherwise it is
        true only for an OBS event with strict ``r > threshold``.  A tainted
        run returns ``(None, None)`` for every remaining scheduled tick.
        """

        k, kind, q = self._validate_event(event)
        if k != self.next_k or self.next_k >= TICKS:
            raise ValueError("not consecutive scheduled clock")
        self.next_k += 1

        if self.tainted or kind == "UNKNOWN":
            self.tainted = self.tainted or kind == "UNKNOWN"
            return None, None

        old = self.w
        self._check_bounds(old, 240.0, "weight")

        # Compute every x against the entire old weight vector before installing
        # any new weight.  The explicit branch canonicalizes equality to +0.0.
        x = array("d", [0.0] * CHANNELS)
        for i in range(CHANNELS):
            s = q[i] / 1_000_000.0
            delta = s - old[i]
            x[i] = delta if delta > 0.0 else 0.0

        total_x = 0.0
        for value in x:
            total_x = total_x + value
        r = total_x / 240.0
        self._check_bounds(x, 240.0, "response")
        if not math.isfinite(r) or r < -1e-10 or r > 1.0 + 1e-10:
            raise ArithmeticError("frozen scalar response bounds violated")

        request = None if threshold is None else (kind == "OBS" and r > threshold)

        new = array("d", [0.0] * CHANNELS)
        decay = 1.0 - self.BETA
        for i in range(CHANNELS):
            decayed = decay * old[i]
            increment = self.ALPHA * x[i]
            new[i] = decayed + increment
        self._check_bounds(new, 240.0, "weight")
        self.w = new
        return r, request

    def state_bytes(self) -> bytes:
        """Return the 24 binary64 weights in array storage order."""

        return self.w.tobytes()

    def state_hex(self) -> dict[str, list[str]]:
        """Return canonical hexadecimal binary64 spellings for diagnostics."""

        return {
            "w": [float.hex(0.0 if value == 0.0 else value) for value in self.w]
        }
