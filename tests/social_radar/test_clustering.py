from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.social_radar.clustering import (  # noqa: E402
    CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS,
    ClusterConfig,
    Clusterer,
    informative_exact_text,
    is_specific_url,
    normalize_text,
    normalize_url,
)


def post(
    number: int,
    *,
    account: str = "did:alice",
    text: str = "Alpha event launches today",
    cid: str | None = None,
    uri: str | None = None,
    time_us: int | None = None,
    urls: list[str] | None = None,
    embed: dict | None = None,
    langs: list[str] | None = None,
    operation: str = "create",
) -> dict:
    return {
        "time_us": number * 1_000_000 if time_us is None else time_us,
        "operation": operation,
        "collection": "app.bsky.feed.post",
        "uri": uri or f"at://{account}/app.bsky.feed.post/{number}",
        "cid": cid or f"bafy-post-{number}",
        "account": account,
        "text": text,
        "langs": ["en"] if langs is None else langs,
        "urls": urls or [],
        "embed": embed,
    }


def repost(number: int, target_uri: str, target_cid: str, *, account: str, time_us: int | None = None) -> dict:
    return {
        "time_us": number * 1_000_000 if time_us is None else time_us,
        "operation": "create",
        "collection": "app.bsky.feed.repost",
        "uri": f"at://{account}/app.bsky.feed.repost/{number}",
        "cid": f"bafy-repost-{number}",
        "account": account,
        "subject": {"uri": target_uri, "cid": target_cid},
    }


class ClusteringTests(unittest.TestCase):
    def test_normalization_and_url_tracking_rules(self):
        self.assertEqual(normalize_text("  Ａlpha\n  BETA "), "alpha beta")
        self.assertEqual(
            normalize_url("HTTPS://Example.COM/story/?utm_source=x&ref=desk&fbclid=y"),
            "https://example.com/story?ref=desk",
        )

    def test_broad_url_is_retained_but_not_decisive(self):
        self.assertFalse(is_specific_url("https://example.test/"))
        self.assertFalse(is_specific_url("https://example.test/profile/alice/posts"))
        self.assertFalse(is_specific_url("https://example.test/index.html"))
        self.assertTrue(is_specific_url("https://example.test/story/company-launches"))
        c = Clusterer()
        first = c.apply(post(1, text="first report", urls=["https://example.test/news"]))
        second = c.apply(post(2, account="did:bob", text="second report", urls=["https://example.test/news"]))
        self.assertNotEqual(first["cluster_id"], second["cluster_id"])
        self.assertIn("broad_url", second["anchor_guards"])
        self.assertNotIn("canonical_url", second["reason"])

    def test_deep_navigation_and_recurring_surfaces_are_retained_but_not_decisive(self):
        navigation_urls = [
            "https://bsky.app/hashtag/finance",
            "https://source.example/archive/topic/finance/page/2",
            "https://source.example/news/search/results?q=market",
            "https://source.example/profile/alice/posts/2026/10",
            "https://source.example/channel/business/archive/page/7",
            "https://source.example/radio/station/business/live",
            "https://source.example/live/stream/index.html",
        ]
        for url in navigation_urls:
            with self.subTest(url=url):
                self.assertFalse(is_specific_url(url))

        c = Clusterer()
        first_url = navigation_urls[0]
        first = c.apply(post(1, text="first alpha report", urls=[first_url]))
        second = c.apply(post(2, account="did:bob", text="second beta report", urls=[first_url]))
        self.assertNotEqual(second["cluster_id"], first["cluster_id"])
        canonical = normalize_url(first_url)
        self.assertEqual(second["urls"], (canonical,))
        self.assertEqual(second["broad_urls"], (canonical,))
        self.assertEqual(second["specific_urls"], ())
        self.assertIn("broad_url", second["anchor_guards"])

    def test_bsky_post_url_and_article_url_remain_decisive_and_metadata_is_preserved(self):
        bsky_post_url = "https://bsky.app/profile/alice.example/post/3kabc"
        self.assertTrue(is_specific_url(bsky_post_url))
        c = Clusterer()
        first = c.apply(post(1, text="first alpha report", urls=[bsky_post_url]))
        second = c.apply(post(2, account="did:bob", text="second beta report", urls=[bsky_post_url]))
        self.assertEqual(second["cluster_id"], first["cluster_id"])
        self.assertIn("canonical_url", second["reason"])
        self.assertEqual(second["specific_urls"], (bsky_post_url,))
        second_record = next(record for record in c.active_records() if record["uri"] == second["uri"])
        self.assertEqual(second_record["urls"], (bsky_post_url,))

        article_url = "https://example.test/news/story/company-launches?utm_source=x&ref=desk"
        self.assertTrue(is_specific_url(article_url))
        article_first = c.apply(post(3, account="did:carol", text="third gamma report", urls=[article_url]))
        article_second = c.apply(
            post(
                4,
                account="did:dave",
                text="fourth delta report",
                urls=["https://example.test/news/story/company-launches?ref=desk"],
            )
        )
        self.assertEqual(article_second["cluster_id"], article_first["cluster_id"])
        self.assertEqual(article_second["urls"], ("https://example.test/news/story/company-launches?ref=desk",))
        self.assertEqual(article_second["specific_urls"], article_second["urls"])

    def test_short_exact_text_requires_information_before_strong_merge(self):
        self.assertFalse(informative_exact_text("breaking news"))
        self.assertTrue(informative_exact_text("AAPL earnings beat guidance"))
        c = Clusterer()
        first = c.apply(post(1, text="breaking news", account="did:alice"))
        second = c.apply(post(2, text="breaking news", account="did:bob"))
        self.assertNotEqual(first["cluster_id"], second["cluster_id"])
        self.assertEqual(second["reason"], "new_cluster_low_information_guard")
        self.assertIn("exact_text_insufficient_information", second["anchor_guards"])

    def test_local_receive_clock_controls_recency_while_provider_time_is_metadata(self):
        c = Clusterer()
        first = post(1, text="alpha beta", account="did:alice")
        first.update({"time_us": 10, "decision_clock": 0,
                      "decision_clock_domain": CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS})
        first_row = c.apply(first)
        second = post(2, text="alpha beta", account="did:bob")
        second.update({"time_us": 20, "decision_clock": 1_800_000_000_001,
                       "decision_clock_domain": CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS})
        second_row = c.apply(second)
        self.assertNotEqual(first_row["cluster_id"], second_row["cluster_id"])
        self.assertEqual(second_row["time_us"], 20)
        self.assertEqual(second_row["decision_clock"], 1_800_000_000_001)
        self.assertEqual(second_row["decision_clock_domain"], CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS)

    def test_native_repost_requires_observed_matching_cid_and_counts_activity(self):
        c = Clusterer()
        original = post(1, account="did:alice", cid="cid-original")
        first = c.apply(original)
        self.assertIsNotNone(first)
        attached = c.apply(repost(2, original["uri"], "cid-original", account="did:bob"))
        self.assertEqual(attached["cluster_id"], first["cluster_id"])
        self.assertEqual(attached["kind"], "repost")
        self.assertTrue(attached["eligible"])
        self.assertIsNone(c.apply(repost(3, original["uri"], "wrong-cid", account="did:carol")))
        self.assertEqual(c.audit_log()[-1]["reason"], "repost_target_cid_mismatch")
        self.assertEqual(c.cluster_summaries()[0]["activity_count"], 2)

    def test_quote_target_precedes_text_and_url_anchors(self):
        c = Clusterer()
        target = post(1, text="Target announcement", urls=["https://example.test/target"], cid="cid-target")
        target_row = c.apply(target)
        quote = post(
            2,
            account="did:bob",
            text="A different comment",
            urls=["https://example.test/other"],
            embed={"$type": "app.bsky.embed.record", "record": {"uri": target["uri"], "cid": "cid-target"}},
        )
        quote_row = c.apply(quote)
        self.assertEqual(quote_row["cluster_id"], target_row["cluster_id"])
        self.assertIn("observed_quote_target", quote_row["reason"])

    def test_quote_context_is_observed_version_and_does_not_hydrate_future_update(self):
        c = Clusterer()
        target = post(1, text="Observed target version", cid="cid-target")
        target.update({"decision_clock": 100, "decision_clock_domain": CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS})
        c.apply(target)
        quote = post(
            2,
            account="did:bob",
            text="Comment on target",
            embed={"$type": "app.bsky.embed.record", "record": {"uri": target["uri"], "cid": "cid-target"}},
        )
        quote.update({"decision_clock": 200, "decision_clock_domain": CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS})
        quote_row = c.apply(quote)
        context = quote_row["quote_context"]
        self.assertEqual(context["text"], "Observed target version")
        self.assertEqual(context["provenance"]["target_event_index"], 1)
        self.assertEqual(context["provenance"]["assignment_event_index"], 2)
        self.assertFalse(context["provenance"]["future_hydration"])
        updated = post(3, uri=target["uri"], cid="cid-target-2", text="Future updated target", operation="update")
        updated.update({"decision_clock": 300, "decision_clock_domain": CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS})
        c.apply(updated)
        self.assertEqual(quote_row["quote_context"]["text"], "Observed target version")

    def test_update_replaces_metadata_without_new_original_activity_and_removes_stale_url(self):
        c = Clusterer()
        original = post(1, urls=["https://example.test/old"])
        row = c.apply(original)
        updated = post(2, uri=original["uri"], cid="cid-updated", text="Revised event", urls=["https://example.test/new"], operation="update")
        updated_row = c.apply(updated)
        self.assertEqual(updated_row["cluster_id"], row["cluster_id"])
        self.assertEqual(updated_row["kind"], "update")
        self.assertEqual(len(c.original_observations()), 1)
        self.assertEqual(c.cluster_summaries()[0]["activity_count"], 1)
        other_old = post(3, account="did:bob", text="Unrelated wording", urls=["https://example.test/old"])
        self.assertNotEqual(c.apply(other_old)["cluster_id"], row["cluster_id"])

    def test_same_uri_create_replay_and_update_do_not_inflate_original_activity(self):
        c = Clusterer()
        original = post(1, cid="cid-1", text="first version")
        first = c.apply(original)
        replayed_create = dict(original, time_us=2_000_000, cid="cid-2", text="second version")
        replayed = c.apply(replayed_create)
        self.assertEqual(replayed["kind"], "update")
        self.assertEqual(replayed["cluster_id"], first["cluster_id"])
        self.assertEqual(c.cluster_summaries()[0]["original_post_count"], 1)
        self.assertEqual(c.active_records()[0]["cid"], "cid-2")

    def test_repost_update_same_uri_does_not_add_repost_activity(self):
        c = Clusterer()
        original = post(1, cid="cid-original")
        c.apply(original)
        first = c.apply(repost(2, original["uri"], "cid-original", account="did:bob"))
        changed = repost(3, original["uri"], "cid-original", account="did:bob")
        changed["uri"] = first["uri"]
        changed["cid"] = "cid-repost-2"
        changed["operation"] = "update"
        row = c.apply(changed)
        self.assertEqual(row["kind"], "update")
        self.assertEqual(c.cluster_summaries()[0]["repost_count"], 1)

    def test_malformed_time_is_rejected_without_truncation(self):
        for malformed in (1.5, True, "100"):
            c = Clusterer()
            with self.assertRaises(ValueError):
                c.apply(post(1, time_us=malformed))

    def test_cursor_bearing_event_requires_captured_receive_clock(self):
        event = post(1)
        event["cursor"] = 123
        with self.assertRaisesRegex(ValueError, "received_monotonic_ns"):
            Clusterer().apply(event)

    def test_explicit_decision_clock_requires_explicit_domain(self):
        event = post(1)
        event["decision_clock"] = 123
        with self.assertRaisesRegex(ValueError, "decision_clock_domain"):
            Clusterer().apply(event)

    def test_fingerprint_keeps_distinct_cursor_or_revision_operations(self):
        event = post(1, uri="at://did:alice/app.bsky.feed.post/stable")
        event.update({"cursor": 10, "received_monotonic_ns": 10})
        clusterer = Clusterer()
        first = clusterer.apply(event)
        self.assertIsNotNone(first)
        self.assertIsNone(clusterer.apply(dict(event)))
        changed = dict(event)
        changed.update({"cursor": 11, "received_monotonic_ns": 11})
        second = clusterer.apply(changed)
        self.assertIsNotNone(second)
        self.assertEqual(second["kind"], "update")
        revised = dict(event)
        revised.pop("cursor")
        revised.update({"rev": "rev-2", "received_monotonic_ns": 12})
        third = clusterer.apply(revised)
        self.assertIsNotNone(third)
        self.assertEqual(third["kind"], "update")

    def test_quote_with_unobserved_target_cid_does_not_expose_context(self):
        c = Clusterer()
        target = post(1, cid="cid-observed")
        c.apply(target)
        quote = post(
            2,
            account="did:bob",
            embed={"$type": "app.bsky.embed.record", "record": {"uri": target["uri"], "cid": "cid-future"}},
        )
        row = c.apply(quote)
        self.assertNotIn("quote_context", row)
        self.assertIn("quote_target_cid_mismatch", row["anchor_guards"])

    def test_delete_keeps_history_but_disables_later_repost(self):
        c = Clusterer()
        original = post(1, cid="cid-original")
        row = c.apply(original)
        deleted = post(2, uri=original["uri"], cid="cid-original", operation="delete")
        delete_row = c.apply(deleted)
        self.assertEqual(delete_row["cluster_id"], row["cluster_id"])
        self.assertEqual(len(c.original_observations()), 1)
        self.assertEqual(c.active_records(), ())
        self.assertIsNone(c.apply(repost(3, original["uri"], "cid-original", account="did:bob")))
        self.assertEqual(c.audit_log()[-1]["reason"], "repost_target_not_observed_or_active")

    def test_duplicate_event_has_no_second_activity(self):
        c = Clusterer()
        event = post(1)
        self.assertIsNotNone(c.apply(event))
        self.assertIsNone(c.apply(dict(event)))
        self.assertEqual(len(c.history), 1)
        self.assertEqual(c.cluster_summaries()[0]["activity_count"], 1)

    def test_anchor_conflict_isolated_without_false_merge(self):
        c = Clusterer()
        left = c.apply(post(1, urls=["https://example.test/left"], text="left report"))
        right = c.apply(post(2, account="did:bob", urls=["https://example.test/right"], text="right report"))
        conflict = post(3, account="did:carol", text="conflicting report", urls=["https://example.test/left", "https://example.test/right"])
        result = c.apply(conflict)
        self.assertNotEqual(result["cluster_id"], left["cluster_id"])
        self.assertNotEqual(result["cluster_id"], right["cluster_id"])
        self.assertTrue(result["reason"].startswith("anchor_conflict_isolated:"))

    def test_generic_hashtag_alone_does_not_merge(self):
        c = Clusterer()
        first = c.apply(post(1, text="#news alpha"))
        second = c.apply(post(2, account="did:bob", text="#news beta"))
        self.assertNotEqual(first["cluster_id"], second["cluster_id"])
        self.assertEqual(second["reason"], "new_cluster_low_information_guard")

    def test_record_with_media_and_facets_urls_are_anchors(self):
        c = Clusterer()
        first = post(1, text="media item", embed={"$type": "app.bsky.embed.recordWithMedia", "media": {"external": {"uri": "https://example.test/item?ref=keep&utm_medium=x"}}})
        row = c.apply(first)
        second = post(2, account="did:bob", text="other words", urls=["https://example.test/item?ref=keep"])
        self.assertEqual(c.apply(second)["cluster_id"], row["cluster_id"])

        target = post(3, account="did:carol", text="quoted target", cid="cid-quoted")
        target_row = c.apply(target)
        media_quote = post(
            4,
            account="did:dave",
            text="comment on quote",
            embed={
                "$type": "app.bsky.embed.recordWithMedia",
                "record": {"record": {"uri": target["uri"], "cid": "cid-quoted"}},
                "media": {"external": {"uri": "https://example.test/media"}},
            },
        )
        self.assertEqual(c.apply(media_quote)["cluster_id"], target_row["cluster_id"])

    def test_lexical_tie_is_deterministic_and_bounded(self):
        c = Clusterer(ClusterConfig(max_candidates=64, threshold=0.50))
        first = c.apply(post(1, text="alpha beta common"))
        second = c.apply(post(2, account="did:bob", text="gamma delta common"))
        candidate = post(3, account="did:carol", text="alpha gamma common")
        result = c.apply(candidate)
        # Both candidates have the same weighted score; most recent cluster wins.
        self.assertEqual(result["cluster_id"], second["cluster_id"])
        self.assertTrue(result["reason"].startswith("lexical_jaccard:"))

    def test_eligibility_uses_rolling_time_not_max_account_count(self):
        c = Clusterer()
        first = post(0, text="same exact story", account="did:alice")
        c.apply(first)
        late = post(1_801, text="same exact story", account="did:bob")
        row = c.apply(late)
        self.assertFalse(row["eligible"])
        self.assertEqual(c.cluster_summaries()[0]["accounts"], ("did:alice", "did:bob"))

    def test_time_regression_is_flagged_without_reordering_history(self):
        c = Clusterer()
        c.apply(post(100, text="first"))
        row = c.apply(post(90, account="did:bob", text="second"))
        self.assertTrue(row["time_regression"])
        self.assertEqual([item["event_index"] for item in c.history], [1, 2])

    def test_future_append_does_not_change_prefix_assignments(self):
        prefix = [post(1, text="alpha beta"), post(2, account="did:bob", text="alpha gamma"), post(3, account="did:carol", text="delta epsilon")]
        first = Clusterer()
        first_rows = [first.apply(item) for item in prefix]
        second = Clusterer()
        second_rows = [second.apply(item) for item in prefix]
        second.apply(post(4, account="did:dave", text="future alpha beta"))
        self.assertEqual(first_rows, second_rows)

    def test_nested_jetstream_commit_prefers_commit_operation_over_transport_kind(self):
        c = Clusterer()
        row = c.apply({
            "kind": "commit",
            "did": "did:alice",
            "time_us": 1_000_000,
            "commit": {
                "operation": "create",
                "collection": "app.bsky.feed.post",
                "rkey": "abc",
                "cid": "cid-abc",
                "record": {"langs": ["en"], "text": "Nested raw commit"},
            },
        })
        self.assertEqual(row["kind"], "create")
        self.assertEqual(row["uri"], "at://did:alice/app.bsky.feed.post/abc")


if __name__ == "__main__":
    unittest.main()
