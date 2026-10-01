from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PocRedesignPlanV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.v2_path = EXP / "source_screen_plan_v2.json"
        self.v3 = json.loads(
            (EXP / "poc_redesign_plan_v3.json").read_text(encoding="utf-8")
        )

    def test_owner_hard_gates_are_only_investment_news_and_free_access(self):
        gates = self.v3["owner_hard_gates"]
        self.assertEqual(gates["count"], 2)
        self.assertTrue(gates["investment_news_relevance"]["hard_gate"])
        self.assertTrue(gates["free_source_access"]["hard_gate"])
        self.assertEqual(
            gates["free_source_access"]["maximum_mandatory_source_api_license_fee_usd"],
            0,
        )

    def test_old_production_like_source_gates_are_not_poc_hard_gates(self):
        removed = set(self.v3["old_constraints_no_longer_hard_gates_for_poc"])
        self.assertIn("exactly 100 issuers", removed)
        self.assertIn("D-016 recurring multi-source qualification floors", removed)
        self.assertIn("24 distinct sources per issuer", removed)
        self.assertIn(
            "commercial-production suitability as a source-selection hard gate",
            removed,
        )
        self.assertEqual(self.v3["poc_universe"]["issuer_count"], 10)
        self.assertFalse(self.v3["poc_universe"]["broad_d017_registry_required"])

    def test_v3_supersedes_v2_for_future_poc_and_selects_gdelt(self):
        sup = self.v3["supersedes_for_future_poc_work"]
        self.assertEqual(sup["plan_sha256"], sha256_file(self.v2_path))
        self.assertEqual(sup["decision"], "D-021")
        source = self.v3["initial_poc_source"]
        self.assertEqual(source["id"], "gdelt-gkg-observation-stream")
        self.assertFalse(source["new_source_search_required_before_poc"])
        self.assertEqual(source["clock"]["bin_minutes"], 15)

    def test_poc_is_not_authorized_to_benchmark_before_protocol_v2(self):
        self.assertIn("S20 transition", self.v3["not_authorized_yet"])
        self.assertIn("benchmarking", self.v3["not_authorized_yet"])
        self.assertEqual(
            self.v3["feature_redesign_direction"]["status"],
            "must_be_frozen_in_protocol_v2_before_S20",
        )


if __name__ == "__main__":
    unittest.main()
