from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class WikinewsFederationProbeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan_v2.json"
        self.doc_gate = json.loads(
            (
                EXP
                / "manifests"
                / "source-screen-documentation-gate-v2-followup-05.json"
            ).read_text(encoding="utf-8")
        )
        self.probe = json.loads(
            (
                EXP
                / "manifests"
                / "wikinews-federation-schema-provenance-probe.json"
            ).read_text(encoding="utf-8")
        )

    def test_probe_is_authorized_by_d027_and_pins_v2(self):
        self.assertEqual(
            self.probe["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        self.assertEqual(
            self.doc_gate["screen_result"]["authorized_schema_provenance_probe"],
            self.probe["candidate"],
        )
        self.assertTrue(self.probe["authorization"]["schema_provenance_probe_authorized"])
        self.assertFalse(self.probe["authorization"]["broad_coverage_authorized"])

    def test_probe_preserves_precoverage_evidence_boundary(self):
        boundary = self.probe["evidence_boundary"]
        self.assertTrue(boundary["development_only"])
        self.assertFalse(boundary["d017_issuer_matching_run"])
        self.assertFalse(boundary["issuer_or_article_coverage_counts_computed"])
        self.assertFalse(boundary["qualified_issuer_count_computed"])
        self.assertFalse(boundary["later_period_2021_2023_selection_evidence_used"])
        self.assertFalse(boundary["benchmark_or_model_evidence_used"])
        self.assertFalse(boundary["paid_access_used"])

    def test_translation_provenance_failure_blocks_coverage(self):
        dedup = self.probe["translation_repost_dedup_probe"]
        self.assertEqual(dedup["status"], "fail")
        self.assertFalse(dedup["historical_effective_timestamp_present"])
        self.assertFalse(dedup["mediawiki_history_contains_langlink_history"])
        result = self.probe["probe_result"]
        self.assertEqual(result["status"], "schema_provenance_probe_failed")
        self.assertFalse(result["candidate_advances_to_parser_dedup_freeze"])
        self.assertFalse(result["candidate_advances_to_broad_coverage"])
        self.assertFalse(result["source_pin_authorized"])
        self.assertFalse(result["protocol_v1_1_authorized"])
        self.assertFalse(result["s20_authorized"])


if __name__ == "__main__":
    unittest.main()
