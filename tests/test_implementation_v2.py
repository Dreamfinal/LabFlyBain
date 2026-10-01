from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class ImplementationV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.impl = json.loads(
            (EXP / "implementation_config_v2.json").read_text(encoding="utf-8")
        )
        self.smoke = json.loads(
            (EXP / "manifests" / "poc-v2-development-smoke.json").read_text(
                encoding="utf-8"
            )
        )

    def test_implementation_rules_are_frozen_fail_closed(self):
        self.assertEqual(
            self.impl["feature_warmup"]["source_bins_before_first_emitted_tick"], 8
        )
        self.assertEqual(self.impl["feature_warmup"]["minutes"], 120)
        self.assertTrue(self.impl["required_source_bin_policy"]["not_zero"])
        self.assertTrue(self.impl["required_source_bin_policy"]["not_shifted"])
        negative = self.impl["negative_candidate_generation"]
        self.assertEqual(negative["weekly_offsets"]["weeks_max"], 26)
        self.assertIn("warmup", negative["split_boundary"])
        self.assertEqual(
            self.impl["positive_pair_admission"]["max_admitted_pairs_per_issuer_per_split"],
            5,
        )

    def test_development_smoke_pins_current_v2_artifacts(self):
        config_hash = hashlib.sha256((EXP / "frozen_config_v2.json").read_bytes()).hexdigest()
        schema_hash = hashlib.sha256((EXP / "feature_schema_v2.json").read_bytes()).hexdigest()
        self.assertEqual(self.smoke["frozen_config_v2_sha256"], config_hash)
        self.assertEqual(self.smoke["feature_schema_v2_sha256"], schema_hash)
        self.assertEqual(self.smoke["ticker"], "GOOG")
        self.assertEqual(self.smoke["matched_records_after_exact_dedupe"], 7)
        self.assertEqual(len(self.smoke["feature_rows"]), 4)

    def test_smoke_does_not_cross_s20_evidence_boundary(self):
        boundary = self.smoke["evidence_boundary"]
        self.assertEqual(boundary["split"], "development")
        self.assertFalse(boundary["model_training"])
        self.assertFalse(boundary["model_tuning"])
        self.assertFalse(boundary["benchmark"])
        self.assertFalse(boundary["holdout_inspected"])
        self.assertFalse(boundary["sec_network_access"])
        self.assertTrue(
            all(item["status"] == "available" for item in self.smoke["source_files"])
        )


if __name__ == "__main__":
    unittest.main()
