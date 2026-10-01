from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateV2Followup05Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        prior_names = [
            "source-screen-documentation-gate-v2.json",
            "source-screen-documentation-gate-v2-followup-01.json",
            "source-screen-documentation-gate-v2-followup-02.json",
            "source-screen-documentation-gate-v2-followup-03.json",
            "source-screen-documentation-gate-v2-followup-04.json",
        ]
        self.prior = [
            json.loads((EXP / "manifests" / name).read_text(encoding="utf-8"))
            for name in prior_names
        ]
        self.followup = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-05.json"
            ).read_text(encoding="utf-8")
        )

    def test_followup05_preserves_contract_and_boundary(self):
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

    def test_followup05_candidate_is_new_and_has_26_editions(self):
        prior_ids = {
            item["id"]
            for gate in self.prior
            for item in gate["candidates"]
        }
        candidate = self.followup["candidates"][0]
        self.assertNotIn(candidate["id"], prior_ids)
        self.assertEqual(candidate["edition_count"], 26)
        self.assertEqual(len(candidate["edition_codes"]), 26)
        self.assertEqual(len(set(candidate["edition_codes"])), 26)

    def test_followup05_authorizes_only_schema_probe(self):
        result = self.followup["screen_result"]
        candidate = self.followup["candidates"][0]
        self.assertEqual(
            result["authorized_schema_provenance_probe"],
            candidate["id"],
        )
        self.assertTrue(candidate["probe_authorization"]["authorized"])
        self.assertFalse(result["broad_coverage_authorized"])
        self.assertFalse(self.followup["architecture_conclusion"]["coverage_inspected"])
        self.assertFalse(self.followup["architecture_conclusion"]["protocol_v1_1_authorized"])
        self.assertFalse(self.followup["architecture_conclusion"]["s20_authorized"])
        self.assertIn("issuer coverage counts", candidate["probe_authorization"]["forbidden_checks"])
        self.assertEqual(
            candidate["gates"]["issuer_association"]["method"],
            "unchanged D-017 title/alias registry applied to page_title_historical only",
        )


if __name__ == "__main__":
    unittest.main()
