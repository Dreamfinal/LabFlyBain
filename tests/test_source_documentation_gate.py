from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceDocumentationGateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan_path = EXP / "source_screen_plan.json"
        self.gate = json.loads(
            (EXP / "manifests" / "source-screen-documentation-gate.json").read_text(
                encoding="utf-8"
            )
        )

    def test_gate_is_precoverage_and_pins_frozen_plan(self):
        self.assertEqual(
            self.gate["source_screen_plan"]["sha256"],
            sha256_file(self.plan_path),
        )
        boundary = self.gate["evidence_boundary"]
        self.assertTrue(boundary["documentation_only"])
        self.assertFalse(boundary["new_candidate_source_records_acquired"])
        self.assertFalse(boundary["new_candidate_source_coverage_inspected"])
        self.assertEqual(boundary["years_used_for_coverage_selection"], [])
        self.assertFalse(boundary["benchmark_or_model_evidence_used"])

    def test_only_tiingo_advances_and_is_blocked_before_data_probe(self):
        candidates = {item["id"]: item for item in self.gate["candidates"]}
        self.assertEqual(
            self.gate["selected_next_candidate"]["id"],
            "tiingo-news-api",
        )
        self.assertTrue(
            self.gate["selected_next_candidate"]["blocked_before_data_probe"]
        )
        self.assertEqual(
            candidates["tiingo-news-api"]["gates"]["causal_clock_and_provenance"][
                "canonical_candidate_field"
            ],
            "crawlDate",
        )
        self.assertIn(
            "hold_before_probe",
            candidates["finnhub-company-news"]["status"],
        )
        self.assertIn(
            "hold_before_probe",
            candidates["newsapi-ai-event-registry"]["status"],
        )
        self.assertEqual(
            candidates["newscatcher-news-api"]["status"],
            "fail_as_standalone_replacement_chronology",
        )


if __name__ == "__main__":
    unittest.main()
