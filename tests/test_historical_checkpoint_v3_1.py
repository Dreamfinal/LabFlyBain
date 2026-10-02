from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class HistoricalCheckpointV31Tests(unittest.TestCase):
    def test_v31_is_preserved_while_v4_is_active(self):
        state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        decisions = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertIn("state_id: S10", state)
        self.assertIn("state: LAB_READY", state)
        self.assertIn("status: raw_news_arena_v4_design_handoff", state)
        self.assertIn("## D-048", decisions)
        self.assertIn("## D-049", decisions)

    def test_pairwise_holdout_is_preliminary_not_final_verdict(self):
        payload = json.loads(
            (ROOT / "results" / "historical-core-v3-1-local-holdout.json")
            .read_text(encoding="utf-8")
        )
        self.assertEqual(payload["holdout_rows"], 320)
        self.assertEqual(payload["reference_story_count"], 13)
        self.assertAlmostEqual(
            payload["CODE_STRONG"]["metrics"]["story_recall"],
            12 / 13,
        )
        self.assertAlmostEqual(
            payload["FLY_BIO"]["metrics"]["story_recall"],
            1.0,
        )
        self.assertEqual(payload["CODE_STRONG"]["metrics"]["route_count"], 88)
        self.assertEqual(payload["FLY_BIO"]["metrics"]["route_count"], 67)
        self.assertFalse(payload["full_hybrid_verdict_authorized"])
        self.assertFalse(
            payload["evidence_boundary"]["semantic_llm_tranche_run"]
        )

    def test_semantic_packages_are_frozen_but_not_semantic_results(self):
        payload = json.loads(
            (
                EXP
                / "manifests"
                / "historical-core-v3-1-semantic-packages.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(payload["active_packages"], 218)
        self.assertEqual(payload["llm_everything_calls_planned"], 218)
        self.assertEqual(payload["code_to_llm_calls_planned"], 88)
        self.assertEqual(payload["fly_to_llm_calls_planned"], 67)
        self.assertFalse(payload["reference_labels_in_packages"])
        self.assertFalse(payload["sec_in_packages"])
        self.assertFalse(payload["market_outcomes_in_packages"])

    def test_local_semantic_environment_is_preserved_as_audit_only(self):
        payload = json.loads(
            (
                EXP
                / "manifests"
                / "historical-core-v3-1-environment.json"
            ).read_text(encoding="utf-8")
        )
        ollama = payload["ollama"]
        self.assertEqual(ollama["selected_model"], "gemma4:12b-it-qat")
        self.assertFalse(payload["semantic_holdout_executed"])
        state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        self.assertIn("D-048's local Gemma/Ollama direction is superseded", state)


if __name__ == "__main__":
    unittest.main()
