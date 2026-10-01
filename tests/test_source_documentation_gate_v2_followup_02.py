from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateV2Followup02Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        self.prior_gate = json.loads(
            (EXP / "manifests" / "source-screen-documentation-gate-v2.json").read_text(
                encoding="utf-8"
            )
        )
        self.followup1 = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-01.json"
            ).read_text(encoding="utf-8")
        )
        self.followup2 = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-02.json"
            ).read_text(encoding="utf-8")
        )

    def test_followup2_preserves_v2_contract_and_evidence_boundary(self):
        self.assertEqual(
            self.followup2["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        boundary = self.followup2["evidence_boundary"]
        self.assertTrue(boundary["documentation_only"])
        self.assertFalse(boundary["new_candidate_source_records_acquired"])
        self.assertFalse(boundary["new_candidate_source_coverage_inspected"])
        self.assertFalse(boundary["paid_access_used"])
        self.assertFalse(boundary["free_trial_or_credit_used"])
        self.assertFalse(boundary["d016_thresholds_changed"])
        self.assertFalse(boundary["d017_aliases_or_mappings_broadened"])

    def test_followup2_candidates_are_new_relative_to_prior_screens(self):
        prior_ids = {item["id"] for item in self.prior_gate["candidates"]}
        prior_ids.update(item["id"] for item in self.followup1["candidates"])
        new_ids = {item["id"] for item in self.followup2["candidates"]}
        self.assertEqual(len(new_ids), self.followup2["architecture_conclusion"]["reviewed_candidate_count"])
        self.assertTrue(prior_ids.isdisjoint(new_ids))

    def test_followup2_authorizes_no_probe(self):
        result = self.followup2["screen_result"]
        self.assertEqual(result["status"], "no_new_candidate_authorized_for_probe")
        self.assertTrue(result["s10_design_failure_persists"])
        self.assertIsNone(result["authorized_schema_provenance_probe"])
        self.assertFalse(result["broad_coverage_authorized"])
        self.assertFalse(self.followup2["architecture_conclusion"]["new_component_admissible"])
        self.assertFalse(self.followup2["architecture_conclusion"]["protocol_v1_1_authorized"])
        self.assertFalse(self.followup2["architecture_conclusion"]["s20_authorized"])


if __name__ == "__main__":
    unittest.main()
