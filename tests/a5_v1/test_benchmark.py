"""Focused S60 shared-boundary and frozen-adapter conformance tests."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.a5_v1.benchmark import (  # noqa: E402
    CausalScheduler,
    CodeNumeric,
    CODE_PARAMETERS,
    CODE_THRESHOLD,
    FlyNumeric,
    FLY_THRESHOLD,
    ReliabilityGuard,
    SharedDecoder,
    SharedHarness,
    canonical,
    quality_rows_sha256,
    state_score_sha256,
)
from labflybain.a5_v1.code import Adaptive24  # noqa: E402
from labflybain.a5_v1.fly import PN24  # noqa: E402
from labflybain.a5_v1.payload import encode  # noqa: E402


def line(k, kind="OBS", q=None):
    if q is None and kind != "UNKNOWN":
        q = [10_000_000] * 24
    return encode(k, kind, q)


class SharedBoundaryTests(unittest.TestCase):
    def test_decoder_is_one_shared_integer_to_binary64_boundary(self):
        decoder = SharedDecoder()
        event = decoder.decode(line(0, q=[40_000_000] * 6 + [0] * 18))
        self.assertEqual(tuple(event), ("OBS", 0, (40.0,) * 6 + (0.0,) * 18))
        self.assertEqual(decoder.decode_count, 1)
        with self.assertRaises(ValueError):
            decoder.decode(b'{"v":1,"k":0,"kind":"OBS","q":[0]}\n')
        self.assertEqual(decoder.decode_count, 1)

    def test_guard_quarantines_unknown_suffix_and_reset_restarts_clock(self):
        guard = ReliabilityGuard()
        decoder = SharedDecoder()
        self.assertTrue(guard.advance(decoder.decode(line(0))))
        self.assertFalse(guard.advance(decoder.decode(line(1, "UNKNOWN", None))))
        self.assertTrue(guard.tainted)
        self.assertFalse(guard.advance(decoder.decode(line(2))))
        with self.assertRaises(ValueError):
            guard.advance(decoder.decode(line(4)))
        guard.reset()
        self.assertEqual((guard.next_k, guard.tainted, guard.quarantine_ticks), (0, False, 0))
        self.assertTrue(guard.advance(decoder.decode(line(0))))

    def test_scheduler_is_first_four_per_window_without_carryover(self):
        scheduler = CausalScheduler()
        grants = [scheduler.grant(k, True) for k in range(64)]
        self.assertEqual(sum(grants), 4)
        self.assertEqual(grants[:4], [True] * 4)
        self.assertTrue(all(value is False for value in grants[4:]))
        self.assertTrue(scheduler.grant(64, True))
        self.assertEqual(scheduler.used, 1)
        with self.assertRaises(ValueError):
            scheduler.grant(64, True)
        scheduler.reset()
        self.assertTrue(scheduler.grant(True))

    def test_scheduler_adversarial_oracle_and_denial_has_no_controller_feedback(self):
        requests = [((k % 64) in (0, 1, 2, 3, 4, 7, 31, 63) or k in (64, 65, 127, 128, 1023))
                    for k in range(1024)]
        for limit in (0, 1, 2, 4, 7):
            scheduler = CausalScheduler(max_requests=limit, window=64)
            expected = []
            used = 0
            for k, request in enumerate(requests):
                if k % 64 == 0:
                    used = 0
                grant = request and used < limit
                used += grant
                expected.append(grant)
                self.assertEqual(scheduler.grant(k, request), grant)
            self.assertEqual(scheduler.next_k, 1024)
            self.assertEqual(sum(expected), min(limit, 8) * 16)

        # Changing only scheduler capacity cannot alter a controller's
        # intrinsic state, score, or request sequence.
        stream = [line(k, "SILENCE", [0] * 24) if k % 17 == 0 else line(k)
                  for k in range(1024)]
        outputs = []
        for limit in (2, 4, 7):
            harness = SharedHarness(FlyNumeric(), theta=-1.0,
                                    scheduler=CausalScheduler(max_requests=limit))
            rows = harness.replay(stream)
            outputs.append([(row["score"], row["request"], row["w_after"]) for row in rows])
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[1], outputs[2])


class FrozenAdapterTests(unittest.TestCase):
    def _compare(self, ours, reference, threshold):
        decoder, guard = SharedDecoder(), ReliabilityGuard()
        events = [
            line(0, q=[40_000_000] * 6 + [0] * 18),
            line(1, "SILENCE", [0] * 24),
            line(2, q=[0] * 24),
            line(3, "UNKNOWN", None),
            line(4, "OBS", [10_000_000] * 24),
        ]
        for wire in events:
            event = decoder.decode(wire)
            parsed = {"v": 1, "k": event.k, "kind": event.kind,
                      "q": None if event.s is None else [int(value * 1_000_000) for value in event.s]}
            allowed = guard.advance(event)
            if event.kind == "UNKNOWN":
                expected = reference.step(parsed, threshold)
                ours.mark_tainted()
                actual = (None, None)
            elif allowed:
                expected = reference.step(parsed, threshold)
                actual = ours.update(event.s, event.kind, threshold)
            else:
                expected = reference.step(parsed, threshold)
                actual = (None, None)
            self.assertEqual(actual[0] is None, expected[0] is None)
            if expected[0] is not None:
                self.assertEqual(actual[0].hex(), expected[0].hex())
            self.assertEqual(actual[1], expected[1])
            self.assertEqual(ours.state_bytes(), reference.state_bytes())
        before = ours.state_bytes()
        ours.reset()
        self.assertNotEqual(ours.state_bytes(), before)
        self.assertFalse(ours.tainted)

    def test_code_adapter_matches_frozen_recurrence_known_silence_unknown_and_reset(self):
        self._compare(CodeNumeric(CODE_PARAMETERS), Adaptive24(CODE_PARAMETERS), CODE_THRESHOLD)

    def test_fly_adapter_matches_frozen_recurrence_and_exposes_diagnostics(self):
        ours, reference = FlyNumeric(), PN24()
        decoder, guard = SharedDecoder(), ReliabilityGuard()
        wire = line(0, q=[40_000_000] * 6 + [0] * 18)
        event = decoder.decode(wire)
        self.assertTrue(guard.advance(event))
        expected = reference.step({"v": 1, "k": 0, "kind": "OBS",
                                   "q": [40_000_000] * 6 + [0] * 18}, FLY_THRESHOLD)
        actual = ours.update(event.s, event.kind, FLY_THRESHOLD)
        self.assertEqual(actual[0].hex(), expected[0].hex())
        self.assertEqual(actual[1], expected[1])
        self.assertEqual(ours.state_bytes(), reference.state_bytes())
        self.assertEqual(set(ours.last_diagnostics), {"w_before", "w_after", "x", "r"})
        self.assertEqual(ours.last_diagnostics["r"], actual[0].hex())
        self.assertEqual(ours.last_diagnostics["w_after"], ours.state_hex())

        unknown = decoder.decode(line(1, "UNKNOWN", None))
        self.assertFalse(guard.advance(unknown))
        ours.mark_tainted()
        before = ours.state_bytes()
        self.assertEqual(ours.update(None, "UNKNOWN", FLY_THRESHOLD), (None, None))
        self.assertEqual(ours.state_bytes(), before)
        ours.reset()
        self.assertEqual(ours.state_bytes(), PN24().state_bytes())

    def test_full_mixed_1024_stream_matches_frozen_classes_at_every_tick(self):
        stream = []
        for k in range(1024):
            if k == 513:
                stream.append(line(k, "UNKNOWN", None))
            elif k % 19 == 0:
                stream.append(line(k, "SILENCE", [0] * 24))
            elif k % 3 == 0:
                stream.append(line(k, q=[40_000_000] * 6 + [0] * 18))
            else:
                stream.append(line(k))

        for ours, reference, threshold in (
            (CodeNumeric(CODE_PARAMETERS), Adaptive24(CODE_PARAMETERS), CODE_THRESHOLD),
            (FlyNumeric(), PN24(), FLY_THRESHOLD),
        ):
            decoder, guard = SharedDecoder(), ReliabilityGuard()
            for wire in stream:
                event = decoder.decode(wire)
                q = None if event.s is None else [int(value * 1_000_000) for value in event.s]
                parsed = {"v": 1, "k": event.k, "kind": event.kind, "q": q}
                allowed = guard.advance(event)
                expected = reference.step(parsed, threshold)
                if event.kind == "UNKNOWN":
                    ours.mark_tainted()
                actual = ours.update_numeric(event.s, event.kind, threshold) if allowed else (None, None)
                self.assertEqual(actual[0] is None, expected[0] is None)
                if expected[0] is not None:
                    self.assertEqual(actual[0].hex(), expected[0].hex())
                self.assertEqual(actual[1], expected[1])
                self.assertEqual(ours.state_bytes(), reference.state_bytes())
            ours.reset()
            reset_reference = (Adaptive24(CODE_PARAMETERS) if isinstance(reference, Adaptive24)
                               else PN24())
            self.assertEqual(ours.state_bytes(), reset_reference.state_bytes())


class SharedHarnessTests(unittest.TestCase):
    def test_numeric_update_is_separate_and_harness_has_common_scheduler_logging(self):
        harness = SharedHarness(FlyNumeric(), theta=-1.0)
        # Direct numeric work does not decode, advance the guard, schedule, or log.
        direct = harness.numeric_update((10.0,) * 24, "OBS")
        self.assertEqual(direct, (1.0, True))
        self.assertEqual((harness.decoder.decode_count, harness.guard.next_k,
                          harness.scheduler.next_k, harness.rows), (0, 0, 0, []))
        harness.reset()
        rows = harness.replay([line(k) for k in range(8)])
        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(row["grant"] for row in rows), 4)
        self.assertEqual(rows[0]["w_before"], {"w": ["0x0.0p+0"] * 24})
        self.assertEqual(rows[0]["r"], rows[0]["score"])
        self.assertEqual(rows[0]["score"], "0x1.0000000000000p+0")

        fresh = SharedHarness(FlyNumeric(), theta=-1.0).replay([line(k) for k in range(8)])
        self.assertEqual(rows, fresh)
        self.assertEqual(quality_rows_sha256(rows), quality_rows_sha256(fresh))

    def test_unknown_row_has_no_numeric_update_and_deterministic_hashes(self):
        harness = SharedHarness(CodeNumeric(), theta=CODE_THRESHOLD)
        rows = harness.replay([line(0), line(1, "UNKNOWN", None), line(2)])
        self.assertEqual(rows[1]["score"], None)
        self.assertEqual(rows[1]["request"], None)
        self.assertEqual(rows[1]["guard"], True)
        self.assertEqual(rows[1]["code_before"], rows[1]["code_after"])
        self.assertEqual(rows[2]["score"], None)
        fresh = SharedHarness(CodeNumeric(), theta=CODE_THRESHOLD).replay(
            [line(0), line(1, "UNKNOWN", None), line(2)])
        self.assertEqual(rows, fresh)
        self.assertEqual(quality_rows_sha256(rows), quality_rows_sha256(fresh))
        self.assertEqual(len(state_score_sha256([(harness.numeric.state_bytes(), None)])), 64)
        self.assertEqual(len(canonical(rows[0])), len(canonical(fresh[0])))


if __name__ == "__main__":
    unittest.main()
