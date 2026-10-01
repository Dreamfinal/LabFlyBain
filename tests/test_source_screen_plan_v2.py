from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceScreenPlanV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.v1_path = EXP / "source_screen_plan.json"
        self.v2 = json.loads((EXP / "source_screen_plan_v2.json").read_text(encoding="utf-8"))
        self.d016 = json.loads((EXP / "gdelt_qualification_config.json").read_text(encoding="utf-8"))

    def test_v2_supersedes_v1_and_requires_zero_source_fee(self):
        self.assertEqual(self.v2["schema_version"], 2)
        self.assertEqual(self.v2["supersedes"]["plan_sha256"], sha256_file(self.v1_path))
        self.assertTrue(self.v2["objective"]["free_experimental_source_required"])
        self.assertEqual(self.v2["objective"]["source_access_fee_budget_usd"], 0)
        free = self.v2["free_access_contract"]
        self.assertTrue(free["hard_gate"])
        self.assertEqual(free["maximum_mandatory_source_api_license_fee_usd"], 0)

    def test_free_gate_does_not_remove_existing_commercial_use_gate(self):
        commercial = self.v2["commercial_use_contract"]
        self.assertTrue(commercial["hard_gate"])
        self.assertTrue(commercial["free_access_also_required"])
        self.assertTrue(
            any("NonCommercial" in item for item in self.v2["hard_exclusions"])
        )
        self.assertTrue(
            any("requires payment" in item for item in self.v2["hard_exclusions"])
        )

    def test_scientific_scope_and_d016_coverage_floors_are_unchanged(self):
        self.assertEqual(self.v2["objective"]["preserve_intended_universe_size"], 100)
        self.assertEqual(
            self.v2["selection_firewall"]["broad_fnspid_pool"]["raw_candidate_count"],
            889,
        )
        expected = self.d016["qualification_rule"]
        coverage = self.v2["coverage_feasibility_contract"]
        self.assertEqual(coverage["target_qualified_issuers_min"], 100)
        for key in (
            "min_active_day_fraction",
            "min_active_days_each_development_year",
            "min_active_bin_fraction",
            "min_median_distinct_sources_per_active_day",
            "min_total_distinct_sources",
        ):
            self.assertEqual(coverage[key], expected[key])

    def test_tiingo_is_not_authorized_under_free_source_requirement(self):
        note = self.v2["prior_evidence_boundary"]["tiingo_after_owner_free_requirement"]
        self.assertIn("no longer qualifies", note.lower())
        self.assertIn("paid", note.lower())
        self.assertIn(
            "paid source/API/license acquisition for LAB-001 experimental source screening",
            self.v2["not_authorized"],
        )


if __name__ == "__main__":
    unittest.main()
