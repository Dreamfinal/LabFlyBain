"""Independent synthetic conformance tests for the exact A5 Fly core."""

from decimal import Decimal, localcontext
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.a5_v1.fly import PN24


CHANNELS = 24
TOTAL = 240_000_000
FROZEN_ALPHA = 0.05
FROZEN_BETA = 0.01


def event(k, q, kind="OBS"):
    return {"v": 1, "k": k, "kind": kind, "q": q}


def decimal_reference(old, q):
    """Independent per-operation decimal-rounding oracle.

    Every arithmetic operation is evaluated at high precision and converted
    back to binary64 before the next operation, matching the declared no-FMA,
    left-to-right recurrence without reusing implementation expressions.
    """

    with localcontext() as context:
        context.prec = 180

        def d(value):
            return Decimal.from_float(value)

        def add(left, right):
            return float(d(left) + d(right))

        def sub(left, right):
            return float(d(left) - d(right))

        def mul(left, right):
            return float(d(left) * d(right))

        def div(left, right):
            return float(d(left) / d(right))

        response = []
        total_x = 0.0
        for i in range(CHANNELS):
            s = div(float(q[i]), 1_000_000.0)
            delta = sub(s, old[i])
            value = delta if delta > 0.0 else 0.0
            response.append(value)
            total_x = add(total_x, value)
        score = div(total_x, 240.0)

        new = []
        decay = sub(1.0, FROZEN_BETA)
        for old_value, value in zip(old, response):
            decayed = mul(decay, old_value)
            increment = mul(FROZEN_ALPHA, value)
            new.append(add(decayed, increment))
        return score, new, response


def vectors():
    """Synthetic normalized payloads, including ties and zero input."""

    yield [10_000_000] * 24
    yield [40_000_000] * 6 + [0] * 18
    yield [0] * 18 + [40_000_000] * 6
    yield [240_000_000] + [0] * 23
    yield [0] * 24
    yield [10_000_001] * 12 + [9_999_999] * 12


def varied_normalized_stream(count=256):
    """Deterministic synthetic normalized payloads with exact integer sums."""

    for k in range(count):
        raw = [1 + ((k + 3) * (i + 5) * 7919 % 1_000_003)
               for i in range(CHANNELS)]
        total = sum(raw)
        divisions = [divmod(TOTAL * value, total) for value in raw]
        q = [floor for floor, _ in divisions]
        remainder = TOTAL - sum(q)
        order = sorted(range(CHANNELS), key=lambda i: (-divisions[i][1], i))
        for i in order[:remainder]:
            q[i] += 1
        yield q


class FlyConformance(unittest.TestCase):
    def test_frozen_constants_are_fixed_and_oracle_is_independent(self):
        self.assertEqual(PN24.ALPHA, FROZEN_ALPHA)
        self.assertEqual(PN24.BETA, FROZEN_BETA)

    def test_exact_decimal_oracle_and_ascending_left_sum(self):
        model = PN24()
        old = [0.0] * CHANNELS
        for k, q in enumerate(vectors()):
            expected_score, expected_state, expected_x = decimal_reference(old, q)
            score, request = model.step(event(k, q), threshold=1_000_000.0)
            self.assertTrue(math.isfinite(score))
            self.assertFalse(request)
            self.assertEqual(score.hex(), expected_score.hex())
            self.assertEqual(model.state_hex()["w"], [value.hex() for value in expected_state])
            self.assertEqual(len(expected_x), CHANNELS)
            old = expected_state

    def test_strict_threshold_silence_and_threshold_no_feedback(self):
        equal = PN24()
        no_threshold = PN24()
        q = [40_000_000] * 6 + [0] * 18
        score, _ = equal.step(event(0, q))
        score2, _ = no_threshold.step(event(0, q), threshold=-1.0)
        self.assertEqual(score.hex(), score2.hex())
        self.assertFalse(equal.step(event(1, [0] * 24, "SILENCE"), score)[1])
        self.assertFalse(no_threshold.step(event(1, [0] * 24, "SILENCE"), -1.0)[1])
        self.assertEqual(equal.state_bytes(), no_threshold.state_bytes())

        strict = PN24()
        r, request = strict.step(event(0, q), threshold=0.25)
        self.assertEqual(r.hex(), float(1.0).hex())
        self.assertTrue(request)
        strict_equal = PN24()
        equal_score, equal_request = strict_equal.step(event(0, q), threshold=1.0)
        self.assertEqual(equal_score.hex(), r.hex())
        self.assertFalse(equal_request)
        self.assertEqual(strict.step(event(1, [0] * 24, "SILENCE"), threshold=-1.0)[1], False)

    def test_unknown_taints_suffix_without_numeric_update(self):
        model = PN24()
        model.step(event(0, [40_000_000] * 6 + [0] * 18))
        before = model.state_bytes()
        self.assertEqual(model.step(event(1, None, "UNKNOWN"), threshold=-1.0), (None, None))
        self.assertTrue(model.tainted)
        for k in range(2, 8):
            self.assertEqual(model.step(event(k, [10_000_000] * 24), threshold=-1.0), (None, None))
            self.assertEqual(model.state_bytes(), before)

    def test_clock_guard_reset_and_deterministic_state_serialization(self):
        model = PN24()
        with self.assertRaises(ValueError):
            model.step(event(1, [10_000_000] * 24))
        with self.assertRaises(ValueError):
            model.step(event(0, [1] * 24))
        model.step(event(0, [10_000_000] * 24))
        self.assertEqual(len(model.state_bytes()), 24 * 8)
        self.assertTrue(all(value.startswith("0x") for value in model.state_hex()["w"]))
        fresh = PN24()
        self.assertEqual(fresh.state_bytes(), PN24().state_bytes())
        self.assertEqual(fresh.state_hex(), {"w": ["0x0.0p+0"] * 24})

        capped = PN24()
        for k in range(1024):
            capped.step(event(k, [0] * 24, "SILENCE"))
        with self.assertRaises(ValueError):
            capped.step(event(0, [0] * 24, "SILENCE"))

    def test_binary64_no_fma_and_ties_to_even_probes(self):
        # These are exact halfway sums.  The even significand wins in both
        # directions, proving the reference runtime's ties-to-even behavior.
        half_ulp = float.fromhex("0x1.0p-53")
        self.assertEqual((1.0 + half_ulp).hex(), "0x1.0000000000000p+0")
        odd = math.nextafter(1.0, math.inf)
        self.assertEqual((odd + half_ulp).hex(), "0x1.0000000000002p+0")

        # This update within the declared weight bounds differs when decay and
        # increment are fused.  The expected path rounds each multiplication
        # and then the addition independently.
        old_weight = 202.66124436601154
        q = [203_461_835, 36_538_165] + [0] * 22
        model = PN24()
        model.w[0] = old_weight
        expected_score, expected_state, expected_x = decimal_reference(
            [old_weight] + [0.0] * 23, q
        )
        score, _ = model.step(event(0, q))
        self.assertEqual(score.hex(), expected_score.hex())
        self.assertEqual(model.w[0].hex(), expected_state[0].hex())

        with localcontext() as context:
            context.prec = 180

            def d(value):
                return Decimal.from_float(value)

            decay = float(d(1.0) - d(FROZEN_BETA))
            decayed = float(d(decay) * d(old_weight))
            increment = float(d(FROZEN_ALPHA) * d(expected_x[0]))
            independently_rounded = float(d(decayed) + d(increment))
            fused = float(d(decay) * d(old_weight) + d(increment))
        self.assertEqual(model.w[0].hex(), independently_rounded.hex())
        self.assertNotEqual(independently_rounded.hex(), fused.hex())

    def test_direct_boundary_rejects_wrong_version_order_and_extra_keys(self):
        q = [10_000_000] * 24
        wrong_version = {"v": 2, "k": 0, "kind": "OBS", "q": q}
        reordered = {"k": 0, "v": 1, "kind": "OBS", "q": q}
        extra = {"v": 1, "k": 0, "kind": "OBS", "q": q, "label": "synthetic"}
        for bad in (wrong_version, reordered, extra):
            with self.subTest(event=bad):
                with self.assertRaises(ValueError):
                    PN24().step(bad)

    def test_fresh_replay_is_byte_exact_and_threshold_is_not_feedback(self):
        stream = list(varied_normalized_stream(256))

        def run(threshold):
            model = PN24()
            scores = []
            states = []
            requests = []
            for k, q in enumerate(stream):
                score, request = model.step(event(k, q), threshold)
                scores.append(score.hex())
                states.append(model.state_bytes())
                requests.append(request)
            return scores, states, requests

        high_a = run(1_000_000.0)
        high_b = run(1_000_000.0)
        low_a = run(-1.0)
        low_b = run(-1.0)
        self.assertEqual(high_a, high_b)
        self.assertEqual(low_a, low_b)
        self.assertEqual(high_a[0], low_a[0])
        self.assertEqual(high_a[1], low_a[1])
        self.assertTrue(all(request is False for request in high_a[2]))
        self.assertTrue(all(request is True for request in low_a[2]))

    def test_analytic_constant_input_converges_to_five_sixths(self):
        model = PN24()
        q = [10_000_000] * 24
        final_score = None
        for k in range(1024):
            final_score, _ = model.step(event(k, q))
        # A run is deliberately capped at 1024 ticks; the finite recurrence is
        # already within binary64 tolerance of the analytic fixed point.
        expected = (FROZEN_ALPHA / (FROZEN_ALPHA + FROZEN_BETA)) * 10.0
        self.assertTrue(all(math.isclose(value, expected, rel_tol=0.0, abs_tol=1e-10)
                            for value in model.w))
        self.assertIsNotNone(final_score)
        self.assertTrue(math.isclose(final_score, 1.0 / 6.0,
                                     rel_tol=0.0, abs_tol=1e-10))

    def test_known_zero_input_decay_is_sequential(self):
        model = PN24()
        q = [40_000_000] * 6 + [0] * 18
        for k in range(200):
            model.step(event(k, q))
        old = list(model.w)
        for k in range(200, 400):
            model.step(event(k, [0] * 24, "SILENCE"))
        with localcontext() as context:
            context.prec = 180
            factor = float(Decimal.from_float(1.0) - Decimal.from_float(FROZEN_BETA))
            expected = old[0]
            for _ in range(200):
                expected = float(Decimal.from_float(expected) * Decimal.from_float(factor))
            exact_approx = float(Decimal.from_float(old[0]) * (Decimal("0.99") ** 200))
        self.assertEqual(model.w[0].hex(), expected.hex())
        self.assertTrue(math.isclose(model.w[0], exact_approx,
                                     rel_tol=0.0, abs_tol=1e-13))
        self.assertTrue(all(value == 0.0 for value in model.w[6:]))

    def test_numeric_failures_are_reported_without_repair(self):
        model = PN24()
        model.w[0] = math.nan
        with self.assertRaises(ArithmeticError):
            model.step(event(0, [0] * 24, "SILENCE"))

        model = PN24()
        model.w[0] = -1.0
        with self.assertRaises(ArithmeticError):
            model.step(event(0, [240_000_000] + [0] * 23))


if __name__ == "__main__":
    unittest.main()
