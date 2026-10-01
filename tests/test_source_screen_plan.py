from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceScreenPlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = json.loads((EXP / "source_screen_plan.json").read_text(encoding="utf-8"))
        self.d016_path = EXP / "gdelt_qualification_config.json"
        self.d016 = json.loads(self.d016_path.read_text(encoding="utf-8"))
        self.pool_manifest = EXP / "manifests" / "gdelt-broad-development-candidate-pool.json"
        self.d017_policy = EXP / "gdelt_broad_pool_policy.json"

    def test_plan_preserves_scope_and_development_only_selection_firewall(self):
        self.assertEqual(self.plan["objective"]["preserve_intended_universe_size"], 100)
        firewall = self.plan["selection_firewall"]
        self.assertEqual(firewall["allowed_evidence_start_utc"], "2018-01-01T00:00:00Z")
        self.assertEqual(
            firewall["allowed_evidence_end_exclusive_utc"],
            "2021-01-01T00:00:00Z",
        )
        self.assertEqual(firewall["later_period_selection_effect"], "none")
        self.assertEqual(
            firewall["broad_fnspid_pool"]["raw_candidate_count"],
            889,
        )

    def test_plan_pins_existing_precoverage_evidence_by_hash(self):
        firewall = self.plan["selection_firewall"]["broad_fnspid_pool"]
        self.assertEqual(
            firewall["manifest_sha256"],
            sha256_file(self.pool_manifest),
        )
        assoc = self.plan["issuer_association_contract"]
        self.assertEqual(
            assoc["d017_policy_sha256"],
            sha256_file(self.d017_policy),
        )
        coverage = self.plan["coverage_feasibility_contract"]
        self.assertEqual(
            coverage["d016_config_sha256"],
            sha256_file(self.d016_path),
        )

    def test_coverage_floors_match_d016_without_relaxation(self):
        expected = self.d016["qualification_rule"]
        coverage = self.plan["coverage_feasibility_contract"]
        self.assertTrue(coverage["all_gates_required"])
        self.assertEqual(coverage["target_qualified_issuers_min"], 100)
        self.assertEqual(
            coverage["min_active_day_fraction"],
            expected["min_active_day_fraction"],
        )
        self.assertEqual(
            coverage["min_active_days_each_development_year"],
            expected["min_active_days_each_development_year"],
        )
        self.assertEqual(
            coverage["min_active_bin_fraction"],
            expected["min_active_bin_fraction"],
        )
        self.assertEqual(
            coverage["min_median_distinct_sources_per_active_day"],
            expected["min_median_distinct_sources_per_active_day"],
        )
        self.assertEqual(
            coverage["min_total_distinct_sources"],
            expected["min_total_distinct_sources"],
        )


if __name__ == "__main__":
    unittest.main()
