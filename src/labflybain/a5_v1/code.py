"""Exact A5-Code-Adaptive24-V1 (§4); input/guard only, no labels or IDs."""
from array import array
import itertools
import math

GRID = tuple(itertools.product((0.01, 0.05), (0.10, 0.30), (0.01, 0.05),
                               (0.90, 0.99), (0.25, 0.50)))

class Adaptive24:
    __slots__ = ('parameters', 'b', 'f', 'v', 'P', 'N', 'tainted', 'next_k')

    def __init__(self, parameters):
        if tuple(parameters) not in GRID:
            raise ValueError('outside frozen grid')
        self.parameters = tuple(parameters)
        self.b = array('d', [0.0] * 24)
        self.f = array('d', [0.0] * 24)
        self.v = array('d', [1.0] * 24)
        self.P = array('d', [0.0] * 24)
        self.N = array('d', [0.0] * 24)
        self.tainted, self.next_k = False, 0

    def step(self, event, threshold=None):
        if event['k'] != self.next_k or self.next_k >= 1024:
            raise ValueError('not consecutive scheduled clock')
        self.next_k += 1
        self.tainted = self.tainted or event['kind'] == 'UNKNOWN'
        if self.tainted:
            return None, None  # ABSTAIN; absolutely no numeric update
        lb, lf, lv, rho, kappa = self.parameters
        s = array('d', (q / 1000000.0 for q in event['q']))
        bn, fn, vn, pn, nn = (array('d', [0.0] * 24) for _ in range(5))
        sd = sz = sf = peak = 0.0
        for i in range(24):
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
        request = (event['kind'] == 'OBS' and score > threshold) if threshold is not None else None
        self.b, self.f, self.v, self.P, self.N = bn, fn, vn, pn, nn
        # Diagnostic failures abort; no clipping or state repair.
        for values, upper in ((bn, 240.0), (fn, 240.0), (vn, 57600.0),
                              (pn, 24000.0), (nn, 24000.0)):
            if any(not math.isfinite(x) or x < -1e-8 or x > upper + 1e-8 for x in values):
                raise ArithmeticError('frozen numeric state bounds violated')
        if not math.isfinite(score) or not -1e-8 <= score <= 1000000.0 + 1e-8:
            raise ArithmeticError('frozen score bounds violated')
        return score, request

    def state_bytes(self):
        return b''.join(x.tobytes() for x in (self.b, self.f, self.v, self.P, self.N))

    def state_hex(self):
        return {name: [float.hex(0.0 if x == 0.0 else x) for x in getattr(self, name)]
                for name in ('b', 'f', 'v', 'P', 'N')}
