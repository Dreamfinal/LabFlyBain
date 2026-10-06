import unittest
from labflybain.social_radar.development import describe, prepare_packets

def doc(i, cluster, time):
    return dict(id=str(i), cluster_id=cluster, text_hash="hash"+str(i), urls=[],
                text="Company announces profit", tokens=["company", "profit"],
                event_index=i, time_us=time, observed_ns=time*1000)

class DevelopmentTests(unittest.TestCase):
    def test_followup_censoring_and_rolling_eligibility_projection(self):
        docs = [doc(1, "a", 0), doc(2, "b", 1_000_000_000)]
        rows = [dict(kind="create", cluster_id="a", time_us=0, account="x",
                     eligible=False, reason="new", time_regression=False, observed_ns=0),
                dict(kind="repost", cluster_id="a", time_us=5_000_000, account="y",
                     eligible=True, reason="repost", time_regression=False, observed_ns=5_000_000_000)]
        aggregate, sizing, followed = describe(rows, docs, 0, 2_100_000_000_000)
        self.assertEqual(aggregate["fully_followed_30m_clusters"], 1)
        self.assertEqual(aggregate["right_censored_clusters"], 1)
        self.assertEqual(followed[0]["followup_accounts"], 2)
        self.assertIsNone(sizing["expected_ROUTE_story_count"])

    def test_packet_masks_prediction_and_only_first_snapshot(self):
        docs = [doc(1, "a", 0), doc(2, "a", 100), doc(3, "b", 200)]
        followed = [dict(cluster_id="a", first_time_us=0, first_event_index=1,
                         followup_accounts=1, documents=docs)]
        packet, hidden = prepare_packets(docs, followed)
        entry = packet["editorial_packets"][0]
        self.assertNotIn("cluster_id", entry)
        self.assertNotIn("followup_accounts", entry)
        self.assertEqual(len(entry["posts"]), 1)
        self.assertEqual(len(hidden["within_pairs"]), 1)
        self.assertGreater(len(hidden["cross_pairs"]), 0)
        self.assertEqual({p["audit_id"].split("-")[0] for p in packet["pair_packets"]}, {"q"})
        self.assertTrue(all(set(p) == {"audit_id", "a", "b"} for p in packet["pair_packets"]))
        self.assertEqual(hidden["reference_universe"]["excluded_by_account_count"], 0)
        self.assertEqual(hidden["reference_universe"]["single_source_clusters_preserved"], 1)

    def test_packet_includes_only_causal_quote_context_and_preserves_single_source(self):
        target = doc(1, "a", 0)
        quote = doc(2, "a", 100)
        quote["text"] = "A quote comment"
        quote["quote_context"] = {
            "text": target["text"], "urls": [], "time_us": target["time_us"],
            "decision_clock": target["observed_ns"],
            "decision_clock_domain": "received_monotonic_ns",
            "provenance": {
                "source": "causal_active_record", "target_event_index": 1,
                "assignment_event_index": 2, "target_uri": "at://secret/target",
                "target_cid": "secret", "target_observed_before_assignment": True,
                "assignment_decision_clock": quote["observed_ns"],
                "assignment_decision_clock_domain": "received_monotonic_ns",
                "future_hydration": False,
            },
        }
        followed = [dict(cluster_id="a", first_time_us=0, first_event_index=1,
                         first_observed_ns=0, first_decision_clock=0,
                         decision_clock_domain="received_monotonic_ns",
                         followup_accounts=1, documents=[target, quote])]
        packet, hidden = prepare_packets([target, quote], followed, per_stratum=1)
        self.assertTrue(any("quote_context" in p["a"] or "quote_context" in p["b"]
                            for p in packet["pair_packets"]))
        quoted_views = [p["a"] for p in packet["pair_packets"] if "quote_context" in p["a"]]
        if not quoted_views:
            quoted_views = [p["b"] for p in packet["pair_packets"] if "quote_context" in p["b"]]
        self.assertNotIn("target_uri", quoted_views[0]["quote_context"]["provenance"])
        self.assertEqual(hidden["reference_universe"]["single_source_clusters_preserved"], 1)

    def test_provider_time_regression_cannot_move_first_observation(self):
        first = doc(1, "a", 100)
        later = doc(2, "a", 90)
        later["observed_ns"] = first["observed_ns"] + 1_000_000_000
        rows = [dict(kind="create", cluster_id="a", time_us=d["time_us"],
                     observed_ns=d["observed_ns"], account="x", eligible=False,
                     reason="new", time_regression=d is later) for d in [first, later]]
        _, _, followed = describe(rows, [first, later], 0, 1_801_000_000_000)
        packet, _ = prepare_packets([first, later], followed)
        entry = packet["editorial_packets"][0]
        self.assertEqual(entry["snapshot_time_us"], 100)
        self.assertEqual([p["time_us"] for p in entry["posts"]], [100])

    def test_explicit_decision_clock_requires_explicit_domain(self):
        with self.assertRaisesRegex(ValueError, "decision_clock_domain"):
            describe([], [{"id": "1", "cluster_id": "a", "event_index": 1,
                           "time_us": 0, "decision_clock": 10}], 0, 1)

if __name__ == "__main__":
    unittest.main()
