from __future__ import annotations

import json
import unittest
from pathlib import Path

from labflybain.historical_core_cli_v3_1 import build_parser
from labflybain.historical_core_v3_1 import load_config


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class HistoricalCoreV31Tests(unittest.TestCase):
    def setUp(self):
        self.config = load_config()

    def test_windows_and_grid_are_frozen(self):
        self.assertEqual(self.config["protocol_version"], "3.1-historical-core")
        self.assertEqual(
            self.config["candidate_grid"]["total_entity_ticks"],
            960,
        )
        self.assertEqual(
            self.config["windows"]["development"]["replay_start_utc"],
            "2018-10-17T16:00:00Z",
        )
        self.assertEqual(
            self.config["windows"]["tuning"]["replay_start_utc"],
            "2019-08-21T16:00:00Z",
        )
        self.assertEqual(
            self.config["windows"]["holdout"]["replay_start_utc"],
            "2020-02-18T16:00:00Z",
        )

    def test_phase_b_social_does_not_block_core(self):
        self.assertTrue(
            self.config["phase_b"]["social_hn_prospective_deferred"]
        )
        self.assertFalse(self.config["phase_b"]["blocks_core_poc"])
        self.assertFalse(self.config["source"]["community_leg_required"])

    def test_six_feature_schema_is_reused(self):
        self.assertEqual(
            self.config["feature_schema"]["features"],
            [
                "log_mentions_15m",
                "log_mentions_60m",
                "growth_15m",
                "acceleration_15m",
                "log_unique_sources_60m",
                "source_growth_60m",
            ],
        )
        self.assertEqual(self.config["feature_schema"]["warmup_bins"], 8)

    def test_cli_has_no_model_commands(self):
        parser = build_parser()
        subparsers = next(
            action
            for action in parser._actions
            if action.__class__.__name__ == "_SubParsersAction"
        )
        commands = set(subparsers.choices)
        self.assertEqual(
            commands,
            {"status", "build-dataset", "check-dataset"},
        )
        self.assertNotIn("train", commands)
        self.assertNotIn("benchmark", commands)

    def test_v31_history_is_preserved_but_v4_is_active(self):
        state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        decisions = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertIn("Historical v3.1", state)
        self.assertIn("exploratory/audit evidence only", state)
        self.assertIn("## D-040", decisions)
        self.assertIn("## D-049", decisions)


if __name__ == "__main__":
    unittest.main()
