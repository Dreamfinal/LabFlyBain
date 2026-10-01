from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class ProtocolV3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = json.loads(
            (EXP / "frozen_config_v3.json").read_text(encoding="utf-8")
        )
        self.protocol = (EXP / "PROTOCOL_V3.md").read_text(encoding="utf-8")

    def test_stream_first_grid_cannot_use_hidden_labels(self):
        grid = self.config["candidate_grid"]
        self.assertEqual(grid["unit"], "entity_x_15_minute_tick")
        self.assertEqual(grid["cadence_minutes"], 15)
        self.assertTrue(grid["all_ticks_exist"])
        self.assertFalse(grid["hidden_label_conditioning_allowed"])

    def test_social_leg_is_prospective_and_causal(self):
        community = self.config["sources"]["community"]
        self.assertEqual(community["provider"], "Hacker News")
        self.assertEqual(community["mode"], "prospective_first_observed_capture_only")
        self.assertFalse(community["historical_snapshot_replay_authorized"])
        self.assertIn("score", community["prohibited_detector_fields"])
        self.assertIn("later_mutated_content_backfilled_into_past", community["prohibited_detector_fields"])

    def test_sec_is_hidden_auxiliary_only(self):
        official = self.config["sources"]["official"]
        self.assertEqual(official["candidate_count"], 302)
        self.assertFalse(official["detector_input"])
        self.assertFalse(official["candidate_selection"])
        self.assertEqual(official["role"], "hidden_auxiliary_evaluation_only")

    def test_reference_sampling_is_detector_independent(self):
        reference = self.config["reference"]
        self.assertEqual(reference["selection"], "all_entity_days_in_fixed_calendar_splits")
        self.assertEqual(reference["review_unit_count_expected"], 280)
        self.assertFalse(reference["detector_outputs_visible"])
        self.assertFalse(reference["sec_visible"])
        self.assertFalse(reference["holdout_labels_visible_to_training_tuning"])

    def test_required_comparators_are_frozen(self):
        competitors = self.config["competitors"]
        for name in (
            "CODE_CUSUM",
            "CODE_HGB",
            "CODE_STRONG",
            "FLY_BIO",
            "EDITOR_LLM",
            "LLM_EVERYTHING",
            "CODE_TO_LLM",
            "FLY_TO_LLM",
        ):
            self.assertIn(name, competitors)
        self.assertFalse(competitors["FLY_BIO"]["label_trained_topology"])
        self.assertFalse(competitors["FLY_BIO"]["per_issuer_parameters_allowed"])

    def test_collection_split_and_sufficiency_are_fixed(self):
        collection = self.config["collection"]
        self.assertEqual(collection["scientific_days"], 28)
        self.assertEqual(
            collection["splits"],
            {
                "development": {"day_start_inclusive": 1, "day_end_inclusive": 10},
                "tuning": {"day_start_inclusive": 11, "day_end_inclusive": 18},
                "holdout": {"day_start_inclusive": 19, "day_end_inclusive": 28},
            },
        )
        self.assertFalse(collection["date_replacement_allowed"])
        gates = self.config["data_integrity_gates"]
        self.assertEqual(gates["holdout_min_positive_reference_stories"], 20)
        self.assertEqual(gates["holdout_min_positive_issuers"], 5)

    def test_protocol_freezes_numeric_business_gates(self):
        criteria = self.config["continuation_criteria"]
        self.assertEqual(criteria["fly_bio_min_holdout_reference_story_recall"], 0.80)
        self.assertEqual(criteria["fly_bio_max_recall_loss_vs_code_strong"], 0.05)
        self.assertEqual(
            criteria["hybrid_vs_llm_everything_min_llm_call_or_cost_reduction"],
            0.40,
        )
        self.assertEqual(
            criteria["hybrid_vs_llm_everything_max_reference_recall_loss"],
            0.05,
        )
        self.assertIn("Protocol_v2_benchmark_execution", self.config["prohibited"])
        self.assertIn("No training, tuning, benchmark", self.protocol)

    def test_repository_state_advances_only_to_s20(self):
        current_state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        decisions = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertIn("state_id: S20", current_state)
        self.assertIn("state: EXPERIMENT_LOCKED", current_state)
        self.assertIn(
            "status: protocol_v3_locked_collection_implementation_pending",
            current_state,
        )
        self.assertIn("## D-036", decisions)
        self.assertIn("S20 authorizes implementation/acquisition only", decisions)


if __name__ == "__main__":
    unittest.main()
