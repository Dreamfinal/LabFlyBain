from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        self.gate = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2.json"
            ).read_text(encoding="utf-8")
        )

    def test_gate_is_documentation_only_and_pins_v2(self):
        self.assertEqual(
            self.gate["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        boundary = self.gate["evidence_boundary"]
        self.assertTrue(boundary["documentation_only"])
        self.assertFalse(boundary["new_candidate_source_records_acquired"])
        self.assertFalse(boundary["new_candidate_source_coverage_inspected"])
        self.assertFalse(boundary["later_period_2021_2023_selection_evidence_used"])
        self.assertFalse(boundary["benchmark_or_model_evidence_used"])

    def test_no_candidate_is_authorized_for_probe(self):
        result = self.gate["screen_result"]
        self.assertEqual(
            result["status"],
            "no_documentation_qualified_free_source_architecture",
        )
        self.assertTrue(result["s10_design_failure"])
        self.assertIsNone(result["authorized_schema_provenance_probe"])
        self.assertFalse(result["broad_coverage_authorized"])

    def test_free_and_commercial_failures_are_fail_closed(self):
        candidates = {item["id"]: item for item in self.gate["candidates"]}
        self.assertIn(
            "direct_path_ineligible_under_D018",
            candidates["gdelt"]["status"],
        )
        self.assertEqual(
            candidates["tiingo-news-api"]["hard_failure"],
            "free_access",
        )
        self.assertEqual(
            candidates["nela-gt-2018-2020"]["hard_failure"],
            "free_access_reproducibility_and_commercial_use",
        )
        self.assertEqual(
            candidates["mediastack"]["hard_failure"],
            "commercial_use_and_free_access",
        )
        self.assertTrue(self.gate["screen_result"]["s10_design_failure"])
        self.assertFalse(self.gate["architecture_conclusion"]["paid_access_used"])
        self.assertFalse(self.gate["architecture_conclusion"]["thresholds_changed"])
        self.assertFalse(
            self.gate["architecture_conclusion"]["d017_aliases_or_mappings_broadened"]
        )


if __name__ == "__main__":
    unittest.main()
