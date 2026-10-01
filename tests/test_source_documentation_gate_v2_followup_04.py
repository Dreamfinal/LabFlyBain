from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateV2Followup04Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        prior_names = [
            "source-screen-documentation-gate-v2.json",
            "source-screen-documentation-gate-v2-followup-01.json",
            "source-screen-documentation-gate-v2-followup-02.json",
            "source-screen-documentation-gate-v2-followup-03.json",
        ]
        self.prior = [
            json.loads((EXP / "manifests" / name).read_text(encoding="utf-8"))
            for name in prior_names
        ]
        self.followup = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-04.json"
            ).read_text(encoding="utf-8")
        )

    def test_followup04_preserves_contract_and_boundary(self):
        self.assertEqual(
            self.followup["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        b = self.followup["evidence_boundary"]
        self.assertTrue(b["documentation_only"])
        for key in (
            "new_candidate_source_records_acquired",
            "new_candidate_source_coverage_inspected",
            "paid_access_used",
            "free_trial_or_credit_used",
            "d016_thresholds_changed",
            "d017_aliases_or_mappings_broadened",
        ):
            self.assertFalse(b[key])

    def test_followup04_candidates_are_new(self):
        prior_ids = {
            item["id"]
            for gate in self.prior
            for item in gate["candidates"]
        }
        new_ids = {item["id"] for item in self.followup["candidates"]}
        self.assertEqual(
            len(new_ids),
            self.followup["architecture_conclusion"]["reviewed_candidate_count"],
        )
        self.assertTrue(prior_ids.isdisjoint(new_ids))

    def test_followup04_authorizes_no_probe(self):
        result = self.followup["screen_result"]
        self.assertEqual(result["status"], "no_new_candidate_authorized_for_probe")
        self.assertTrue(result["s10_design_failure_persists"])
        self.assertIsNone(result["authorized_schema_provenance_probe"])
        self.assertFalse(result["broad_coverage_authorized"])
        self.assertFalse(self.followup["architecture_conclusion"]["new_component_admissible"])
        self.assertFalse(self.followup["architecture_conclusion"]["protocol_v1_1_authorized"])
        self.assertFalse(self.followup["architecture_conclusion"]["s20_authorized"])


if __name__ == "__main__":
    unittest.main()
