from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class RawNewsSignalArenaV4Tests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(
            (EXP / "raw_news_signal_arena_plan_v4.json").read_text(
                encoding="utf-8"
            )
        )

    def test_active_state_obeys_sequential_v4_lifecycle(self):
        state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        import re
        state_id = re.search(r"^state_id: (S\d+)$", state, re.MULTILINE)
        self.assertIsNotNone(state_id)
        states = {
            "S10": "LAB_READY", "S20": "EXPERIMENT_LOCKED",
            "S30": "DATA_READY", "S40": "BASELINES_READY",
            "S50": "FLY_READY", "S60": "BENCHMARK_READY",
            "S70": "RUNNING", "S80": "ANALYZING",
            "S90": "DECISION", "S99": "ARCHIVED",
        }
        self.assertIn(state_id.group(1), states)
        self.assertIn("state: " + states[state_id.group(1)], state)
        self.assertIn("D-049", state)

    def test_referee_does_not_supply_signal_intelligence(self):
        fairness = self.plan["fairness"]
        self.assertTrue(fairness["same_raw_news"])
        self.assertFalse(fairness["shared_derived_signal_features"])
        prohibited = set(fairness["referee_must_not_supply"])
        for field in {
            "matrix_candidates",
            "topic_clusters",
            "N",
            "S",
            "B",
            "SignalScore",
            "WATCH",
            "SIGNAL",
            "ROUTE",
            "future_data",
        }:
            self.assertIn(field, prohibited)

    def test_three_competitors_are_autonomous(self):
        contestants = self.plan["contestants"]
        self.assertEqual(
            set(contestants),
            {"CODE_STRONG_V4", "FLY_BIO_V4", "LUNA_HIGH_V4"},
        )
        self.assertEqual(
            contestants["CODE_STRONG_V4"]["input"],
            "raw_news_only",
        )
        self.assertEqual(
            contestants["FLY_BIO_V4"]["input"],
            "raw_news_only",
        )
        self.assertEqual(
            contestants["LUNA_HIGH_V4"]["input"],
            "raw_news_only",
        )
        self.assertFalse(
            contestants["LUNA_HIGH_V4"]["local_model_substitution"]
        )
        self.assertEqual(
            contestants["LUNA_HIGH_V4"]["reasoning"],
            "High",
        )
        self.assertEqual(contestants["LUNA_HIGH_V4"]["model_id"], "gpt-6-luna")

    def test_v4_requires_new_untouched_holdout(self):
        split = self.plan["split_rules"]
        self.assertTrue(split["new_untouched_windows_required"])
        self.assertTrue(split["choose_from_source_coverage_only"])
        self.assertTrue(split["content_based_selection_forbidden"])
        self.assertEqual(
            split["forbidden_v3_1_dates"],
            ["2018-10-17", "2019-08-21", "2020-02-18"],
        )

    def test_quantity_quality_and_matrix_quality_are_tied(self):
        scoring = self.plan["scoring"]
        self.assertEqual(scoring["quantity"], "Recall")
        self.assertIn("Precision", scoring["quality"])
        self.assertIn("MatrixMatchQuality", scoring["quality"])
        self.assertEqual(
            scoring["F2_formula"],
            "5*Precision*Recall/(4*Precision+Recall)",
        )
        self.assertEqual(
            scoring["discovery_score"],
            "100*F2*MatrixMatchQuality",
        )
        self.assertEqual(
            scoring["overall_weights"],
            {
                "DiscoveryScore": 0.70,
                "TimeScore": 0.15,
                "CostScore": 0.15,
            },
        )

    def test_codex_is_the_execution_owner(self):
        ownership = self.plan["ownership"]
        self.assertIn("run_Luna_High", ownership["Codex"])
        self.assertIn("run_holdout_once", ownership["Codex"])
        self.assertIn("test_commit_push", ownership["Rex_pre_handoff"])


if __name__ == "__main__":
    unittest.main()
