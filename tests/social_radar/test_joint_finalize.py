import copy
import unittest
from labflybain.social_radar.joint_finalize import (
    disagreement_packet, finalize_joint, validate_pass,
)


class JointFinalizeTests(unittest.TestCase):
    def setUp(self):
        self.packet = {"pairs": [{"audit_id": "q1"}],
                       "cards": [{"card_id": "a"}, {"card_id": "b"}], "waste": []}
        self.hidden = {"within_pairs": [{"audit_id": "q1", "stratum": "exact"}],
                       "pair_populations": {"exact": 3}, "primary_pairs": [],
                       "primary_pair_populations": {}, "primary_card_ids": ["a", "b"],
                       "primary_clusters_by_card": {"a": "p1", "b": "p2"},
                       "residual_card_ids_by_stratum": {}, "waste_population": 0,
                       "waste_frame": "primary-only"}
        self.cards = [{"card_id": "a", "observed_ns": 20},
                      {"card_id": "b", "observed_ns": 30}]
        self.pass_a = {"pairs": [{"audit_id": "q1", "label": "SAME", "reason": "event"}],
                       "cards": [{"card_id": c["card_id"], "label": "ROUTE", "reason": "new fact",
                                  "event_key": "event", "event_descriptor": "Issuer opened plant X"}
                                 for c in self.cards], "waste": [],
                       "timing": {"elapsed_wall_seconds": 5}}
        self.pass_b = copy.deepcopy(self.pass_a)
        self.adj = {"pairs": [], "cards": copy.deepcopy(self.pass_a["cards"]),
                    "waste": [], "timing": {"elapsed_wall_seconds": 3}}

    def test_complete_joint_denominator_and_semantic_identity(self):
        report, hidden_labels = finalize_joint(self.packet, self.hidden, self.cards,
                                               self.pass_a, self.pass_b, self.adj)
        self.assertEqual(report["primary_reference"]["route_story_ids"], 1)
        self.assertEqual(report["primary_reference"]["fragmentation_rate"], 1)
        self.assertEqual(report["judging"]["total_measured_judging_wall_seconds"], 13)
        self.assertEqual(report["global_create_pair_audit"]["weighted_conservative_precision"], 1)
        self.assertIsNone(report["primary_create_pair_audit"]["weighted_conservative_precision"])
        self.assertEqual(len(set(hidden_labels["primary_story_by_card"].values())), 1)

    def test_disagreement_adjudication_uncertain_is_not_success(self):
        self.pass_b["pairs"][0]["label"] = "DIFFERENT"
        desired = disagreement_packet(self.packet, self.pass_a, self.pass_b)
        self.assertEqual(len(desired["pairs"]), 1)
        self.adj["pairs"] = [{"audit_id": "q1", "label": "UNCERTAIN", "reason": "opaque"}]
        report, _ = finalize_joint(self.packet, self.hidden, self.cards,
                                   self.pass_a, self.pass_b, self.adj)
        self.assertEqual(report["global_create_pair_audit"]["weighted_conservative_precision"], 0)
        self.assertEqual(report["judging"]["label_disagreements"]["pairs"], 1)

    def test_reject_duplicate_missing_extra_ids(self):
        for rows in [self.pass_a["pairs"] * 2, [],
                     [{"audit_id": "unknown", "label": "SAME", "reason": "wrong"}]]:
            judgment = {**self.pass_a, "pairs": rows}
            with self.assertRaises(ValueError):
                validate_pass(self.packet, judgment)

    def test_reject_rewriting_agreement_or_inconsistent_identity(self):
        self.adj["cards"][0]["label"] = "IGNORE"
        with self.assertRaises(ValueError):
            finalize_joint(self.packet, self.hidden, self.cards, self.pass_a, self.pass_b, self.adj)
        self.adj["cards"][0]["label"] = "ROUTE"
        self.adj["cards"][0]["event_descriptor"] = "A different event"
        with self.assertRaises(ValueError):
            finalize_joint(self.packet, self.hidden, self.cards, self.pass_a, self.pass_b, self.adj)

    def test_zero_story_frame_stays_unmeasured(self):
        empty = {"pairs": [], "cards": [], "waste": [], "timing": {"elapsed_wall_seconds": 0}}
        hidden = {**self.hidden, "within_pairs": [], "pair_populations": {},
                  "primary_card_ids": [], "primary_clusters_by_card": {}}
        report, _ = finalize_joint(empty, hidden, [], empty, empty, empty)
        self.assertIsNone(report["primary_reference"]["scoped_layer_coverage"])
        self.assertIsNone(report["primary_reference"]["fragmentation_rate"])

    def test_identity_disagreements_are_reported_even_when_route_labels_agree(self):
        self.pass_b["cards"][1]["event_key"] = "different-event"
        self.pass_b["cards"][1]["event_descriptor"] = "Issuer opened a separate plant Y"
        report, _ = finalize_joint(self.packet, self.hidden, self.cards,
                                   self.pass_a, self.pass_b, self.adj)
        judging = report["judging"]
        self.assertEqual(judging["label_disagreements"]["cards"], 0)
        self.assertEqual(judging["identity_descriptor_text_disagreements"], 1)
        self.assertEqual(judging["semantic_grouping_comparable_card_pairs"], 1)
        self.assertEqual(judging["semantic_grouping_disagreement_rate"], 1)

    def test_adjudication_preserves_same_warmup_causal_evidence(self):
        self.packet["warmup_context"] = [{"card_id": "prior", "text": "Already observed claim"}]
        desired = disagreement_packet(self.packet, self.pass_a, self.pass_b)
        self.assertEqual(desired["warmup_context"], self.packet["warmup_context"])

    def test_distinct_event_keys_cannot_silently_collide_on_descriptor_hash(self):
        self.adj["cards"][1]["event_key"] = "separate-event"
        with self.assertRaises(ValueError):
            finalize_joint(self.packet, self.hidden, self.cards, self.pass_a, self.pass_b, self.adj)


if __name__ == "__main__":
    unittest.main()
