from __future__ import annotations

import json
import unittest
from pathlib import Path

from labflybain.common import sha256_file
from labflybain.poc_cli_v3 import build_parser


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class ImplementationV3Tests(unittest.TestCase):
    def setUp(self):
        self.implementation = json.loads(
            (EXP / "implementation_config_v3.json").read_text(encoding="utf-8")
        )

    def test_protocol_pins_match_locked_v3_files(self):
        pins = self.implementation["protocol_pins"]
        self.assertEqual(
            sha256_file(ROOT / pins["protocol_path"]),
            pins["protocol_sha256"],
        )
        self.assertEqual(
            sha256_file(ROOT / pins["config_path"]),
            pins["config_sha256"],
        )

    def test_feature_warmup_and_dual_views_are_frozen(self):
        warmup = self.implementation["feature_warmup"]
        self.assertEqual(warmup["bins"], 96)
        self.assertEqual(warmup["minutes"], 1440)
        self.assertFalse(warmup["shakedown_ticks_are_scientific"])
        views = self.implementation["dedup"]["feature_views"]
        self.assertIn("exact-deduped", views["content_view"])
        self.assertIn("all causal matched", views["provenance_view"])

    def test_hn_is_prospective_immutable_and_no_backfill(self):
        hn = self.implementation["hn"]
        self.assertEqual(hn["initialize_backfill_ids"], 0)
        self.assertTrue(hn["immutable_first_observed"])
        self.assertIn("score", hn["prohibited_causal_fields"])
        self.assertEqual(hn["poll_interval_seconds_max"], 60)

    def test_cli_has_s20_commands_and_no_model_commands(self):
        parser = build_parser()
        subparsers = next(
            action
            for action in parser._actions
            if action.__class__.__name__ == "_SubParsersAction"
        )
        commands = set(subparsers.choices)
        expected = set(self.implementation["s20_cli_commands"])
        self.assertEqual(commands, expected)
        self.assertTrue(
            commands.isdisjoint(
                set(self.implementation["prohibited_s20_cli_commands"])
            )
        )
        self.assertNotIn("train", commands)
        self.assertNotIn("benchmark", commands)

    def test_reference_firewall_blocks_holdout_for_tuning(self):
        firewall = self.implementation["reference_firewall"]
        self.assertFalse(
            firewall["holdout_labels_loadable_in_training_or_tuning"]
        )
        self.assertIn("route", firewall["prohibited_bundle_keys"])

    def test_d037_state_is_shakedown_pending_not_running(self):
        current_state = (ROOT / "current_state.md").read_text(encoding="utf-8")
        decisions = (ROOT / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertEqual(self.implementation["decision"], "D-037")
        self.assertIn("## D-037", decisions)
        self.assertIn(
            "status: implementation_v3_frozen_shakedown_pending",
            current_state,
        )
        self.assertIn(
            "official HN scientific cursor is not initialized",
            current_state,
        )


if __name__ == "__main__":
    unittest.main()
