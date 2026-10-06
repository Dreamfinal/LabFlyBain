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

if __name__ == "__main__":
    unittest.main()
