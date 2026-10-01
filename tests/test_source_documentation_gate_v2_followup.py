from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateV2FollowupTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        self.prior_gate = json.loads(
            (EXP / "manifests" / "source-screen-documentation-gate-v2.json").read_text(
                encoding="utf-8"
            )
        )
        self.followup = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-01.json"
            ).read_text(encoding="utf-8")
        )

    def test_followup_preserves_v2_contract_and_evidence_boundary(self):
        self.assertEqual(
            self.followup["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        self.assertTrue(
            self.followup["owner_direction"]["retain_d021_contract_unchanged"]
        )
        self.assertEqual(
            self.followup["owner_direction"]["free_source_requirement_usd"], 0
        )
        self.assertEqual(
            self.followup["owner_direction"]["intended_universe_size"], 100
        )
        boundary = self.followup["evidence_boundary"]
        self.assertTrue(boundary["documentation_only"])
        self.assertFalse(boundary["new_candidate_source_records_acquired"])
        self.assertFalse(boundary["new_candidate_source_coverage_inspected"])
        self.assertFalse(boundary["paid_access_used"])

    def test_followup_candidates_are_genuinely_new(self):
        prior_ids = {item["id"] for item in self.prior_gate["candidates"]}
        new_ids = {item["id"] for item in self.followup["candidates"]}
        self.assertTrue(new_ids)
        self.assertTrue(prior_ids.isdisjoint(new_ids))

    def test_no_followup_candidate_is_authorized_for_probe(self):
        result = self.followup["screen_result"]
        self.assertEqual(result["status"], "no_new_candidate_authorized_for_probe")
        self.assertTrue(result["s10_design_failure_persists"])
        self.assertIsNone(result["authorized_schema_provenance_probe"])
        self.assertFalse(result["broad_coverage_authorized"])
        self.assertFalse(
            self.followup["architecture_conclusion"]["new_component_admissible"]
        )


if __name__ == "__main__":
    unittest.main()
