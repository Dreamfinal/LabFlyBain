from __future__ import annotations

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.features import build_feature_stream
from labflybain.news import NewsArticle, normalize_headline


def article(
    minute: int, title: str, publisher: str = "P1", suffix: str = ""
) -> NewsArticle:
    base = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
    ts = base + timedelta(minutes=minute)
    return NewsArticle(
        headline_id=f"h{minute:03d}-{title}-{suffix}",
        timestamp_utc=ts,
        ticker="ABC",
        title=title,
        url=f"https://example.test/{minute}/{suffix}",
        publisher=publisher,
    )


class FeatureTests(unittest.TestCase):
    def test_schema_shape_and_basic_counts(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        rows = list(
            build_feature_stream(
                [
                    article(1, "alpha beta gamma"),
                    article(4, "delta echo foxtrot", "P2"),
                ],
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=start + timedelta(minutes=10),
            )
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0].values), 12)
        self.assertEqual(rows[0].values[0], 2.0)
        self.assertEqual(rows[0].values[1], 2.0)
        self.assertEqual(rows[0].values[6], 2.0)

    def test_future_article_cannot_change_past_tick(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        end = start + timedelta(minutes=15)
        base_articles = [article(1, "alpha beta gamma")]
        with_future = base_articles + [article(11, "future event headline")]
        base_ticks = list(
            build_feature_stream(
                base_articles,
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=end,
            )
        )
        future_ticks = list(
            build_feature_stream(
                with_future,
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=end,
            )
        )
        self.assertEqual(base_ticks[0], future_ticks[0])
        self.assertEqual(base_ticks[1], future_ticks[1])

    def test_duplicate_headlines_reduce_unique_clusters(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        rows = list(
            build_feature_stream(
                [
                    article(1, "company reports strong quarterly earnings"),
                    article(2, "company reports strong quarterly earnings", "P2"),
                ],
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=start + timedelta(minutes=10),
            )
        )
        self.assertEqual(rows[0].values[8], 1.0)
        self.assertEqual(rows[0].values[9], 0.5)

    def test_distinct_short_headlines_do_not_collapse_into_one_empty_trigram_cluster(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        rows = list(
            build_feature_stream(
                [
                    article(1, "alpha beta", suffix="a"),
                    article(2, "gamma delta", suffix="b"),
                ],
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=start + timedelta(minutes=10),
            )
        )
        self.assertEqual(rows[0].values[8], 2.0)
        self.assertEqual(rows[0].values[9], 0.0)

    def test_missing_publishers_do_not_create_fake_independent_source(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        rows = list(
            build_feature_stream(
                [
                    article(1, "alpha beta gamma", publisher=""),
                    article(2, "delta echo foxtrot", publisher=""),
                ],
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=5),
                end_utc=start + timedelta(minutes=10),
            )
        )
        self.assertEqual(rows[0].values[6], 0.0)
        self.assertEqual(rows[0].values[7], 0.0)

    def test_zero_mad_robust_z_uses_one_count_denominator_floor(self):
        start = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)
        rows = list(
            build_feature_stream(
                [article(6, "alpha beta gamma")],
                entity_id="E1",
                start_utc=start,
                emit_start_utc=start + timedelta(minutes=10),
                end_utc=start + timedelta(minutes=15),
            )
        )
        self.assertEqual(rows[0].values[3], 1.0)

    def test_headline_normalization_is_deterministic(self):
        self.assertEqual(
            normalize_headline("Hello,   WORLD! https://example.com/x"),
            "hello world",
        )


if __name__ == "__main__":
    unittest.main()
