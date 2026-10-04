from __future__ import annotations

import hashlib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.a5_v1.dataset import verify_protocol
from labflybain.a5_v1.evidence import ledger
from labflybain.a5_v1.payload import Exposure, build_bin, decode, encode, normalize
from labflybain.a5_v1.recipe import FAMILIES, parameters, ticks
from labflybain.a5_v1.validator import oracle_q, oracle_rows


class PayloadTests(unittest.TestCase):
    def test_exact_example_and_frozen_pins(self):
        self.assertEqual(verify_protocol(ROOT)["byte_count"], 34270)
        q = [40_000_000] * 6 + [0] * 18
        line = b'{"v":1,"k":0,"kind":"OBS","q":[40000000,40000000,40000000,40000000,40000000,40000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]}\n'
        self.assertEqual(encode(0, "OBS", q), line)
        self.assertEqual(normalize([1000]*6 + [0]*18), q)

    def test_largest_remainder_tie_by_channel(self):
        raw = [1]*7 + [0]*17
        self.assertEqual(normalize(raw), [34_285_715]*2 + [34_285_714]*5 + [0]*17)
        self.assertEqual(tuple(normalize(raw)), oracle_q(tuple(raw)))

    def test_aggregation_no_clipping_and_representation_aliases(self):
        raw = [1_000_000]*6 + [0]*18
        exposures = [Exposure(tuple(raw), 500_000, 500_000)] * 64
        self.assertEqual(decode(build_bin(0, exposures, True))["q"], normalize(raw))
        with self.assertRaises(ValueError):
            build_bin(0, exposures + exposures[:1], True)
        with self.assertRaises(ValueError):
            build_bin(0, [Exposure(tuple([1_000_001]+[0]*23), 1, 1)], True)
        self.assertEqual(normalize([1000]*24), [0]*24)
        self.assertEqual(normalize([1000]*6+[0]*18), normalize([2000]*6+[0]*18))

    def test_silence_degenerate_unknown_and_late_boundary(self):
        zeros = Exposure((1000,)*24, 500_000, 500_000)
        self.assertEqual(decode(build_bin(0, [zeros], True))["kind"], "OBS")
        self.assertEqual(decode(build_bin(0, [], True))["kind"], "SILENCE")
        self.assertEqual(decode(build_bin(0, [zeros], False))["q"], None)
        late = Exposure((1000,)*24, 999_999, 1_000_000)
        self.assertEqual(decode(build_bin(0, [late], True))["kind"], "UNKNOWN")
        with self.assertRaises(ValueError):
            build_bin(0, [Exposure((1000,)*24, 1_000_000, 1_000_000)], True)

    def test_wire_rejects_evaluator_fields_and_noncanonical_forms(self):
        good = encode(0, "OBS", [0]*24)
        variants = [good.replace(b'"v":1', b'"v":true'), good.replace(b'"k":0', b'"k":0.0'),
                    good.replace(b'"v":1', b'"v":1,"family":"F13"'),
                    good.replace(b'"v":1', b'"v":1,"v":1'), good.replace(b':', b': '),
                    b'\xef\xbb\xbf'+good, good.replace(b'\n', b'\r\n'), good[:-1],
                    good.replace(b'"q":[0', b'"q":[-0')]
        for bad in variants:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decode(bad)
        with self.assertRaises(ValueError):
            encode(0, "OBS", [1]*24)
        with self.assertRaises(ValueError):
            encode(0, "UNKNOWN", [0]*24)


class RecipeTests(unittest.TestCase):
    def test_independent_recipe_oracle_every_family_and_split(self):
        for split, run in (("dev", 23), ("locked", 63)):
            for family in FAMILIES:
                actual = list(ticks(split, family, run))
                expected = list(oracle_rows(split, family, run, "regular"))
                self.assertEqual(len(actual), 1024)
                for k, (line, raw) in enumerate(actual):
                    self.assertEqual((line, raw), expected[k][:2], (split, family, k))

    def test_jitter_preserves_exact_payload_changes_only_arrival(self):
        regular = list(ticks("dev", "F11", 0))
        jitter = list(ticks("dev", "F11", 0, "jitter"))
        self.assertEqual([x[0] for x in regular], [x[0] for x in jitter])
        self.assertNotEqual([x[1] for x in regular], [x[1] for x in jitter])
        with self.assertRaises(ValueError):
            list(ticks("dev", "F06", 0, "jitter"))

    def test_known_gaps_missing_suffix_and_unfavorable_families_retained(self):
        for run, gap in enumerate((1,16,64,256)):
            rows = list(ticks("dev", "F09", run))
            tau = parameters("dev", "F09", run)[1]
            silence = [decode(line)["k"] for line, _ in rows if decode(line)["kind"] == "SILENCE"]
            self.assertEqual(silence, list(range(tau,tau+gap)))
            info = ledger("dev", "F09", run, "regular", rows)
            self.assertEqual(next(x for x in info["transitions"] if x["k"] == tau+gap)["controller_target"], "KNOWN_GAP_REAPPEARANCE")
        rows = list(ticks("dev", "F12", 0))
        info = ledger("dev", "F12", 0, "regular", rows)
        self.assertTrue(all(x["controller_target"] == "UNKNOWN_HISTORY" for x in info["transitions"] if x["k"] >= info["tau"]))
        for family in ("F05", "F13"):
            rows = list(ticks("dev", family, 0))
            info = ledger("dev", family, 0, "regular", rows)
            self.assertEqual(sum("REPRESENTATION_LOSS" in x["representation_flags"] for x in info["transitions"]), 2)
            self.assertEqual(sum(x["controller_target"] == "OBSERVABLE_MATERIAL_ONSET" for x in info["transitions"]), 0)
            self.assertTrue(all(decode(line)["kind"] == "OBS" for line, _ in rows))

    def test_no_seed_replacement_out_of_registry(self):
        for args in (("dev","F01",24), ("locked","F01",64), ("dev","F14",0), ("tuning","F01",0)):
            with self.assertRaises(ValueError):
                list(ticks(*args))


if __name__ == "__main__":
    unittest.main()
