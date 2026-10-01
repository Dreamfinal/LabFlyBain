from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class ProtocolV2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.config_path = EXP / "frozen_config_v2.json"
        self.cfg = json.loads(self.config_path.read_text(encoding="utf-8"))
        self.feature_schema = json.loads(
            (EXP / "feature_schema_v2.json").read_text(encoding="utf-8")
        )
        self.protocol = (EXP / "PROTOCOL_V2.md").read_text(encoding="utf-8")

    def test_poc_scope_source_universe_and_clock_are_frozen(self):
        self.assertEqual(self.cfg["protocol_version"], "2.0-poc")
        self.assertEqual(self.cfg["scope"]["kind"], "proof_of_concept")
        self.assertEqual(self.cfg["source"]["provider"], "GDELT")
        self.assertEqual(self.cfg["source"]["decision_cadence_minutes"], 15)
        self.assertEqual(self.cfg["universe"]["issuer_count"], 10)
        self.assertEqual(
            self.cfg["universe"]["tickers"],
            ["INTC", "GILD", "GOOG", "BABA", "BA", "DIS", "T", "WMT", "FDX", "MU"],
        )

    def test_splits_episode_selection_and_holdout_sufficiency_are_frozen(self):
        self.assertEqual(
            self.cfg["splits"]["development"],
            ["2018-01-01T00:00:00Z", "2019-01-01T00:00:00Z"],
        )
        self.assertEqual(
            self.cfg["splits"]["tuning"],
            ["2019-01-01T00:00:00Z", "2020-01-01T00:00:00Z"],
        )
        self.assertEqual(
            self.cfg["splits"]["holdout"],
            ["2020-01-01T00:00:00Z", "2021-01-01T00:00:00Z"],
        )
        episodes = self.cfg["episodes"]
        self.assertEqual(episodes["max_positive_episodes_per_issuer_per_split"], 5)
        self.assertEqual(episodes["holdout_min_observable_targets"], 20)
        self.assertEqual(episodes["holdout_min_distinct_target_issuers"], 5)
        self.assertEqual(episodes["negative_pairing"]["count_per_positive"], 1)

    def test_feature_schema_is_six_causal_features(self):
        schema = self.cfg["feature_schema"]
        names = [item["name"] for item in schema["features"]]
        self.assertEqual(
            names,
            [
                "log_mentions_15m",
                "log_mentions_60m",
                "growth_15m",
                "acceleration_15m",
                "log_unique_sources_60m",
                "source_growth_60m",
            ],
        )
        self.assertEqual(schema["history_ticks_visible_to_models"], 8)
        self.assertEqual(schema["scaling"]["fit_split"], "development")


    def test_feature_schema_manifest_pins_frozen_config_v2(self):
        import hashlib

        digest = hashlib.sha256(self.config_path.read_bytes()).hexdigest()
        self.assertEqual(self.feature_schema["frozen_config_sha256"], digest)
        self.assertEqual(
            [item["name"] for item in self.feature_schema["features"]],
            [item["name"] for item in self.cfg["feature_schema"]["features"]],
        )
        self.assertEqual(self.feature_schema["decision_cadence_minutes"], 15)

    def test_sec_contact_and_holdout_firewall_are_explicit(self):
        truth = self.cfg["ground_truth"]
        self.assertTrue(truth["sec_user_agent_required"])
        self.assertTrue(truth["sec_user_agent_must_include_real_contact_email"])
        self.assertEqual(truth["foreign_private_issuer_overrides"]["BABA"], "6-K")
        self.assertIn("final holdout performance inspection", self.cfg["not_authorized_before_S70"])
        self.assertIn("post-hoc issuer replacement", self.cfg["not_authorized_before_S70"])
        self.assertIn("S20 — EXPERIMENT_LOCKED", self.protocol)

    def test_numeric_poc_stop_continue_contract_is_frozen(self):
        criteria = self.cfg["continuation_criteria"]
        self.assertEqual(criteria["fly_bio_min_observable_event_recall"], 0.70)
        self.assertEqual(criteria["fly_bio_max_recall_loss_vs_code_strong"], 0.10)
        self.assertEqual(
            criteria["hybrid_vs_llm_only_min_llm_call_or_cost_reduction"], 0.40
        )
        self.assertEqual(criteria["hybrid_vs_llm_only_max_recall_loss"], 0.05)
        self.assertEqual(self.cfg["operating_point"]["tuning_negative_episode_far_max"], 0.10)


if __name__ == "__main__":
    unittest.main()
