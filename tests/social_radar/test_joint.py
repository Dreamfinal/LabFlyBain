import unittest
from labflybain.social_radar.joint import prepare_joint


def card(i, observed, uri=None, text="A specific plant opening"):
    return {"card_id": i, "observed_ns": observed, "uri": uri or "at://" + i,
            "cid": "cid" + i, "author": "did:issuer", "text": text,
            "urls": [], "time_us": 2000 - observed, "operation": "create"}


def row(c, cluster="predicted1"):
    return {"uri": c["uri"], "cid": c["cid"], "observed_ns": c["observed_ns"],
            "cluster_id": cluster, "kind": "create"}


class JointTests(unittest.TestCase):
    def test_empty_scope_has_no_perfect_precision_or_waste(self):
        packet, hidden = prepare_joint([], {}, [], [], 0, 1000)
        self.assertEqual(packet, {"pairs": [], "cards": [], "warmup_context": [], "waste": []})
        self.assertEqual(hidden["primary_pair_populations"], {})
        self.assertIsNone(hidden["waste_inclusion_probability"])

    def test_blind_boundary_and_unrepresented_primary_retained(self):
        a, b = card("a", 10), card("b", 20)
        packet, hidden = prepare_joint([a, b], {}, [], [row(a)], 0, 1000)
        self.assertEqual(len(packet["cards"]), 2)
        self.assertIsNone(hidden["primary_clusters_by_card"]["b"])
        for c in packet["cards"] + packet["waste"][0]["cards"]:
            self.assertNotIn("author", c)
            self.assertNotIn("uri", c)
            self.assertNotIn("cluster_id", c)
        self.assertEqual(hidden["waste_population"], 1)

    def test_waste_snapshot_does_not_hydrate_prior_unit_with_future_revision(self):
        a = card("a", 10, uri="at://versioned", text="First claim")
        b = card("b", 301 * 10**9, uri="at://versioned", text="Later material change")
        c = card("c", 302 * 10**9, text="A different record")
        packet, hidden = prepare_joint([a, b, c], {}, [], [row(a), row(b), row(c)], 0, 400 * 10**9)
        snapshots = sorted(packet["waste"], key=lambda w: w["observed_ns"])
        self.assertEqual(snapshots[0]["cards"][0]["text"], "First claim")
        self.assertEqual([x["text"] for x in snapshots[1]["cards"]],
                         ["Later material change", "A different record"])
        self.assertEqual(hidden["waste_population"], 2)

    def test_quality_pair_population_excludes_warmup_and_reports_primary_separately(self):
        a, b = card("a", 10), card("b", 20)
        documents = [{**c, "id": c["card_id"], "cluster_id": "cluster", "text_hash": "exact"}
                     for c in [card("warmup", 1), a, b]]
        packet, hidden = prepare_joint([a, b], {}, documents, [row(a), row(b)], 10, 30)
        self.assertEqual(hidden["pair_populations"], {"exact": 1})
        self.assertEqual(hidden["primary_pair_populations"], {"exact": 1})
        self.assertEqual(len(packet["pairs"]), 2)
        self.assertEqual(len({p["audit_id"] for p in packet["pairs"]}), 2)

    def test_native_only_bucket_after_warmup_primary_is_retained(self):
        a = card("warmup", 1)
        native = {**row(a), "uri": "at://reposter", "cid": "nativecid",
                  "observed_ns": 20, "kind": "repost"}
        packet, hidden = prepare_joint([], {}, [], [row(a), native], 10, 30, warmup_context=[a])
        self.assertEqual(hidden["waste_population"], 1)
        self.assertEqual(len(packet["cards"]), 0)
        self.assertEqual(len(packet["warmup_context"]), 1)
        self.assertEqual(packet["waste"][0]["cards"][0]["text"], a["text"])

    def test_revisions_not_in_primary_create_pair_precision(self):
        a, b, c = card("a", 10), card("b", 20), card("c", 25)
        c["operation"] = "update"
        packet, hidden = prepare_joint([a, b, c], {}, [], [row(a), row(b), row(c)], 0, 30)
        self.assertEqual(hidden["primary_pair_populations"], {"exact": 1})
        self.assertEqual(len(packet["cards"]), 3)

    def test_capped_waste_payload_reports_omissions_without_dropping_review_cards(self):
        cards = [card(str(i), i) for i in range(11)]
        packet, hidden = prepare_joint(cards, {}, [], [row(c) for c in cards], 0, 20)
        self.assertEqual(len(packet["cards"]), 11)
        self.assertEqual(len(packet["waste"][0]["cards"]), 10)
        self.assertEqual(hidden["waste_selected_omitted_primary_members"], [1])


if __name__ == "__main__":
    unittest.main()
