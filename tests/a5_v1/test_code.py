"""Synthetic conformance before the one frozen dev cycle; no data file reads."""
from decimal import Decimal, localcontext
import importlib.util
import math
from pathlib import Path
import random
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from labflybain.a5_v1.code import Adaptive24, GRID

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

SELECT = load('a5_s40_select')
SCORE = load('a5_s40_score')

def event(k, q, kind='OBS'):
    return {'v': 1, 'k': k, 'kind': kind, 'q': q}

def reference(state, q, params):
    """Each binary operation independently evaluated at 180 decimal digits then rounded."""
    with localcontext() as context:
        context.prec = 180
        def d(x): return Decimal.from_float(x)
        def add(a, b): return float(d(a) + d(b))
        def sub(a, b): return float(d(a) - d(b))
        def mul(a, b): return float(d(a) * d(b))
        def div(a, b): return float(d(a) / d(b))
        lb, lf, lv, rho, kappa = params
        result = [[0.0] * 24 for _ in range(5)]
        b, f, v, p, n = state
        sums = [0.0, 0.0, 0.0]
        peak = 0.0
        for i in range(24):
            s = div(float(q[i]), 1000000.0)
            delta = sub(s, b[i])
            z = div(delta, float(d(add(v[i], 1.0)).sqrt()))
            pp = max(0.0, sub(add(mul(rho, p[i]), z), kappa))
            nn = max(0.0, sub(sub(mul(rho, n[i]), z), kappa))
            sums[0] = add(sums[0], abs(delta))
            sums[1] = add(sums[1], abs(z))
            sums[2] = add(sums[2], abs(sub(f[i], b[i])))
            peak = max(peak, pp, nn)
            result[0][i] = add(b[i], mul(lb, delta))
            result[1][i] = add(f[i], mul(lf, sub(s, f[i])))
            result[2][i] = add(v[i], mul(lv, sub(mul(delta, delta), v[i])))
            result[3][i], result[4][i] = pp, nn
        score = max(div(div(sums[0], 24.0), 10.0), div(sums[1], 24.0),
                    div(div(sums[2], 24.0), 10.0), div(peak, 8.0))
        return result, score

class CodeConformance(unittest.TestCase):
    def test_all32_exact_binary_operation_oracle(self):
        rng = random.Random(173)
        inputs = []
        for _ in range(8):
            # Exact transmitted sum; different channel arrangements/magnitudes.
            cuts = sorted([0, 240000000, *[rng.randrange(240000001) for _ in range(23)]])
            inputs.append([cuts[i+1] - cuts[i] for i in range(24)])
        inputs += [[0] * 24, [10000000] * 24, [240000000] + [0] * 23]
        for parameters in GRID:
            model = Adaptive24(parameters)
            state = [[0.0]*24, [0.0]*24, [1.0]*24, [0.0]*24, [0.0]*24]
            for k, q in enumerate(inputs):
                expected_state, expected_score = reference(state, q, parameters)
                score, _ = model.step(event(k, q))
                self.assertEqual(score.hex(), expected_score.hex())
                for name, expected in zip(('b', 'f', 'v', 'P', 'N'), expected_state):
                    self.assertEqual([x.hex() for x in getattr(model, name)], [x.hex() for x in expected])
                state = expected_state

    def test_guard_silence_threshold_no_feedback_and_reset(self):
        for parameters in GRID:
            a, b = Adaptive24(parameters), Adaptive24(parameters)
            self.assertEqual(len(a.state_bytes()), 960)
            for k in range(20):
                q = [40000000]*6+[0]*18 if k < 10 else [0]*6+[40000000]*6+[0]*12
                self.assertEqual(a.step(event(k, q), 0.0)[0], b.step(event(k, q), 1000000.0)[0])
                self.assertEqual(a.state_bytes(), b.state_bytes())
            # Establish a baseline before requiring a negative CUSUM response.
            decrease = Adaptive24(parameters)
            for tick in range(200): decrease.step(event(tick, [40000000]*6+[0]*18))
            decrease.step(event(200, [0]*6+[40000000]*6+[0]*12))
            self.assertGreater(max(decrease.N), 0.0)
            self.assertFalse(a.step(event(20, [0]*24, 'SILENCE'), 0.0)[1])
            state = a.state_bytes()
            for k in range(21, 30):
                self.assertEqual(a.step(event(k, None if k == 21 else [10000000]*24,
                                                   'UNKNOWN' if k == 21 else 'OBS'), 0.0), (None, None))
                self.assertEqual(a.state_bytes(), state)
            fresh = Adaptive24(parameters)
            score, _ = fresh.step(event(0, [40000000]*6+[0]*18))
            equal = Adaptive24(parameters)
            self.assertFalse(equal.step(event(0, [40000000]*6+[0]*18), score)[1])
            with self.assertRaises(ValueError): fresh.step(event(2, [0]*24))

    def test_runtime_rounding_sqrt(self):
        self.assertEqual(SCORE.runtime_check()['sqrt_exact_rational_midpoint_checks'], 1005)

    def test_threshold_and_all_tie_breakers(self):
        values, positions = SELECT.threshold_candidates([3.0, 1.0, 1.0, 2.0])
        self.assertEqual(values, [0.0, 1.0, 2.0, 3.0, 4.0])
        self.assertEqual(positions, [j * 3 // 127 for j in range(128)])
        base = {'J': .8, 'Q': .03, 'L': .9, 'R': .95, 'theta': 1.0,
                'parameters': list(GRID[0]), 'qualified': True}
        for field, better in [('J', .81), ('Q', .02), ('L', .91), ('R', .96), ('theta', 2.0)]:
            candidate = dict(base, **{field: better})
            self.assertEqual(SELECT.select([base, candidate])[0], candidate)
        larger = dict(base, parameters=list(GRID[-1]))
        self.assertEqual(SELECT.select([larger, base])[0], base)
        unsafe = dict(base, J=.99, qualified=False)
        self.assertEqual(SELECT.select([unsafe, base])[0], base)
        self.assertFalse(SELECT.select([unsafe])[1])

    def test_objective_vs_independent_full_scheduler(self):
        rng = random.Random(912)
        raw = []
        for family in SELECT.STABLE:
            scores = [rng.choice([0.0, .2, .5, 1.0, 2.0, None]) for _ in range(1024)]
            onsets = [63, 64, 125, 127] if family in SELECT.MATERIAL else []
            ranges = [[128, 256], [450, 511]]
            for lo, hi in ranges:
                for k in range(lo, hi+1): scores[k] = rng.choice([0.0, .2, .5, 1.0, 2.0])
            label = {'split': 'dev', 'family': family, 'quality_weight': 1,
                     'material_onsets': onsets, 'stable_repeat_ranges': ranges, 'stable_nuisance_ranges': []}
            raw.append((scores, label))
        runs = [SELECT.prepare_run(scores, label) for scores, label in raw]
        for theta in (0.0, .2, .5, 1.0, 2.0, 3.0):
            result = SELECT.objective(runs, theta)
            for scores, label in raw:
                requests = [x is not None and x > theta for x in scores]
                grants = []
                used = 0
                for k, request in enumerate(requests):
                    if k % 64 == 0: used = 0
                    grant = request and used < 4
                    used += grant
                    grants.append(grant)
                count = result['families'][label['family']]
                self.assertEqual(count['requests_hit'], sum(any(requests[k:k+4]) for k in label['material_onsets']))
                self.assertEqual(count['deliveries_hit'], sum(any(grants[k:k+4]) for k in label['material_onsets']))
                self.assertEqual(count['false_requests'], sum(requests[k] for lo, hi in label['stable_repeat_ranges'] for k in range(lo, hi+1)))

if __name__ == '__main__': unittest.main()
