import unittest

from labflybain.social_radar.reference import (
    blind_card, domain_links, enumerate_reference, story_metrics, validate_capture_contract,
)


MANIFEST = {"issuers": [{"did": "did:plc:official"}],
            "residual_domains": ["issuer.example"]}


def event(seq, author="did:plc:official", text="New plant opens", operation="create",
          rkey=None, record=None, collection="app.bsky.feed.post"):
    if record is None:
        record = {"text": text, "langs": ["en"]}
    return {"local_seq": seq, "received_monotonic_ns": seq * 1_000_000_000,
            "event": {"kind": "commit", "did": author, "cursor": seq,
                      "time_us": 999_000 - seq, "commit": {
                          "collection": collection, "operation": operation,
                          "rkey": rkey or str(seq), "cid": f"cid{seq}",
                          "rev": f"rev{seq}", "record": record}}}


class ReferenceTests(unittest.TestCase):
    def test_primary_is_did_only_and_facets_embed_residual(self):
        foreign = event(2, author="did:plc:third", record={"text": "Claim", "langs": ["en"],
            "facets": [{"features": [{"uri": "https://issuer.example/story/abc"}]}],
            "embed": {"external": {"uri": "https://issuer.example/news/xyz"}}})
        primary, residual, volume = enumerate_reference([event(1), foreign], MANIFEST, 0, 3e9)
        self.assertEqual(len(primary), 1)
        self.assertEqual(len(residual["third_party_issuer_domain"]), 1)
        self.assertEqual(len(residual["third_party_issuer_domain"][0]["urls"]), 2)
        self.assertEqual(volume["counts"]["primary_review_no_link"], 1)

    def test_exact_redelivery_revision_no_semantic_dedup(self):
        first = event(1, rkey="x")
        update = event(2, operation="update", rkey="x")
        changed = event(3, operation="update", rkey="x", text="New plant opens in March")
        primary, _, v = enumerate_reference([first, first, update, changed, event(4)], MANIFEST, 0, 5e9)
        self.assertEqual(len(primary), 3)
        self.assertEqual(v["counts"]["fold_duplicate"], 1)
        self.assertEqual(v["counts"]["primary_same_content_update"], 1)
        self.assertEqual(v["counts"]["primary_post_update"], 2)
        self.assertEqual(v["counts"]["primary_post_content_operation_no_link"], 4)
        self.assertEqual(v["counts"]["primary_review_no_link"], 3)

    def test_warmup_context_is_version_checked_and_not_future_hydrated(self):
        uri = "at://did:plc:official/app.bsky.feed.post/x"
        target = event(1, rkey="x")
        def quote(seq, cid):
            return event(seq, record={"text": "Comment", "langs": ["en"],
                                      "embed": {"record": {"uri": uri, "cid": cid}}})
        primary, _, _ = enumerate_reference([target, quote(2, "cid1"), quote(3, "cid4"),
                                            event(4, rkey="x", operation="update")], MANIFEST, 2e9, 4e9)
        self.assertEqual(len(primary), 2)
        self.assertEqual(primary[0]["quote_context"]["observed_ns"], 1e9)
        self.assertIsNone(primary[1]["quote_context"])
        self.assertNotIn("cid", blind_card(primary[0])["quote_context"])

    def test_language_transition_and_left_censored_update_retained(self):
        events = [event(1, record={"text": "not declared English"}),
                  event(2, operation="update", rkey="1"),
                  event(3, operation="update", rkey="unknown")]
        primary, _, v = enumerate_reference(events, MANIFEST, 0, 4e9)
        self.assertEqual(len(primary), 2)
        self.assertEqual(v["counts"]["primary_non_en_or_missing_langs"], 1)
        self.assertTrue(primary[1]["left_censored_revision"])

    def test_scored_window_excludes_boundaries_and_warmup(self):
        primary, _, v = enumerate_reference([event(1), event(2), event(3)], MANIFEST, 2e9, 3e9)
        self.assertEqual(len(primary), 1)
        self.assertEqual(v["scored_seconds"], 1)
        self.assertEqual(v["counts"]["primary_post_create"], 1)

    def test_related_repost_delete_remembers_target(self):
        uri = "at://did:plc:official/app.bsky.feed.post/x"
        repost = event(2, author="did:plc:third", collection="app.bsky.feed.repost",
                       rkey="r", record={"subject": {"uri": uri, "cid": "cid1"}})
        delete = event(3, author="did:plc:third", collection="app.bsky.feed.repost",
                       rkey="r", operation="delete", record={})
        _, _, v = enumerate_reference([event(1, rkey="x"), repost, delete], MANIFEST, 0, 4e9)
        self.assertEqual(v["counts"]["related_native_repost_create"], 1)
        self.assertEqual(v["counts"]["related_native_repost_delete"], 1)

    def test_domain_boundary(self):
        self.assertEqual(domain_links(["https://evilissuer.example/x"], ["issuer.example"]), [])
        self.assertEqual(domain_links(["https://ir.issuer.example/x"], ["issuer.example"]), ["issuer.example"])

    def test_capture_contract_rejects_prior_interval_and_changed_bounds(self):
        manifest = {"complete": True, "stop_reason": "time_limit",
                    "bounds": {"seconds": 1200, "reconnect_every": 86400,
                               "max_events": 300000, "max_bytes": 1000000000},
                    "source": {"endpoint": "wss://jetstream.us-east.bsky.network/subscribe",
                               "cursor_field": "cursor",
                               "collections": ["app.bsky.feed.post", "app.bsky.feed.repost"]},
                    "decision_clock": {"domain": "received_monotonic_ns"}}
        validate_capture_contract(manifest)
        for key, value in [("seconds", 210), ("reconnect_every", 60),
                           ("max_events", 42), ("max_bytes", 400)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_capture_contract({**manifest, "bounds": {**manifest["bounds"], key: value}})
        with self.assertRaises(ValueError):
            validate_capture_contract(manifest, 0)

    def test_null_story_denominator_and_missing_assignments(self):
        cards = [{"card_id": "a", "observed_ns": 20}]
        result = story_metrics(cards, {"a": "IGNORE"}, {"a": None}, {"a": "p1"})
        self.assertIsNone(result["scoped_layer_coverage"])
        result = story_metrics(cards, {"a": "ROUTE"}, {"a": "truth1"}, {"a": None})
        self.assertEqual(result["scoped_layer_coverage"], 0)
        with self.assertRaises(ValueError):
            story_metrics(cards, {"a": "ROUTE"}, {"a": None}, {"a": "p1"})

    def test_complete_story_fragmentation_false_merge_and_local_route_time(self):
        cards = [{"card_id": i, "observed_ns": t} for i, t in [("a", 10), ("b", 20), ("c", 30)]]
        result = story_metrics(cards, dict.fromkeys("abc", "ROUTE"),
                               {"a": "truth1", "b": "truth1", "c": "truth2"},
                               {"a": "p1", "b": "p2", "c": "p2"})
        self.assertEqual(result["fragmentation_rate"], 0.5)
        self.assertEqual(result["primary_known_false_merged_story_ids"], 2)
        self.assertEqual(result["reference_route_times_ns"]["truth1"], 10)
        with self.assertRaises(ValueError):
            story_metrics(cards, {"a": "ROUTE"}, {"a": "truth1"}, {"a": "p1"})


if __name__ == "__main__":
    unittest.main()
