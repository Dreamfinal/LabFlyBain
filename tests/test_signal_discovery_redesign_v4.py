from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / "experiments" / "LAB-001-market-loom"


class SignalDiscoveryRedesignV4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = json.loads(
            (EXP / "signal_discovery_redesign_plan_v4.json").read_text(
                encoding="utf-8"
            )
        )
        self.protocol_v2 = (EXP / "PROTOCOL_V2.md").read_text(encoding="utf-8")
        self.current_state = (ROOT / "current_state.md").read_text(encoding="utf-8")

    def test_stream_first_owner_goal_is_frozen(self):
        self.assertEqual(self.plan["decision"], "D-035")
        self.assertTrue(
            self.plan["core_detector_role"]["must_discover_signal_from_stream_itself"]
        )
        self.assertTrue(
            self.plan["core_detector_role"][
                "must_not_receive_hidden_ground_truth_or_future_outcomes"
            ]
        )
        self.assertEqual(
            self.plan["owner_hard_gates"]["mandatory_source_access_fee_usd"], 0
        )

    def test_sec_is_hidden_auxiliary_evidence_not_sampling(self):
        sec = self.plan["preserved_evidence_and_infrastructure"][
            "sec_target_manifest"
        ]
        self.assertEqual(sec["candidate_count"], 302)
        self.assertIn("hidden auxiliary evaluation", sec["role_v3"])
        prohibited = self.plan["material_correction"]["prohibited_for_v3"]
        self.assertTrue(
            any("SEC events to select" in item for item in prohibited)
        )
        self.assertTrue(
            any("five SEC positives" in item for item in prohibited)
        )

    def test_protocol_v2_is_audit_only_and_d035_recorded_s10_return(self):
        self.assertIn(
            "Audit-only after D-035. Not authorized for future benchmark execution.",
            self.protocol_v2,
        )
        transition = self.plan["state_transition"]
        self.assertEqual(transition["from"], "S20_EXPERIMENT_LOCKED")
        self.assertEqual(transition["to"], "S10_LAB_READY")
        self.assertEqual(transition["status"], "redesign_required_signal_discovery")

    def test_protocol_v3_must_cover_stream_routing_comparators(self):
        requirements = self.plan["protocol_v3_design_requirements"]
        self.assertTrue(requirements["stream_first"])
        self.assertEqual(
            requirements["source_classes_to_cover"],
            ["news", "social_or_community", "official_or_primary"],
        )
        self.assertIn(
            "strong classical temporal/statistical baseline",
            requirements["cheap_detectors"],
        )
        self.assertIn(
            "fly/connectome or fly-inspired detector",
            requirements["cheap_detectors"],
        )
        self.assertIn(
            "LLM-everything reference path",
            requirements["expensive_reasoning_paths"],
        )
        self.assertIn(
            "fly-to-LLM hybrid",
            requirements["expensive_reasoning_paths"],
        )


if __name__ == "__main__":
    unittest.main()
