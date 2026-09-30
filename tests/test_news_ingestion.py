from __future__ import annotations

import csv
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.news import (
    headline_id,
    ingest_fnspid_csv,
    normalize_headline,
    parse_fnspid_timestamp,
)


class NewsIngestionTests(unittest.TestCase):
    def test_fnspid_timestamp_is_utc(self):
        parsed = parse_fnspid_timestamp("2023-12-16 23:00:00 UTC")
        self.assertEqual(parsed, datetime(2023, 12, 16, 23, 0, tzinfo=timezone.utc))

    def test_normalization_preserves_ticker_letters_and_only_intra_token_apostrophes(self):
        self.assertEqual(
            normalize_headline("$BRK.B beats O'Reilly's U.S._market -- 'today'"),
            "brk b beats o'reilly's u s market today",
        )

    def test_generated_headline_ids_sort_by_time_then_source_row(self):
        earlier = headline_id(
            10,
            datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc),
            "ABC",
            "a",
            "u",
        )
        later = headline_id(
            1,
            datetime(2020, 1, 1, 0, 1, tzinfo=timezone.utc),
            "ABC",
            "b",
            "v",
        )
        self.assertLess(earlier, later)

    def test_large_multiline_article_body_is_not_copied_to_normalized_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.csv"
            db = root / "news.sqlite3"
            with source.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=[
                        "Date", "Article_title", "Stock_symbol", "Url",
                        "Publisher", "Article",
                    ],
                )
                writer.writeheader()
                writer.writerow(
                    {
                        "Date": "2020-01-01 00:01:00 UTC",
                        "Article_title": "Alpha beta gamma",
                        "Stock_symbol": "ABC",
                        "Url": "https://example.test/a",
                        "Publisher": "Wire",
                        "Article": ("x" * 200_000) + "\nsecond line",
                    }
                )
            stats = ingest_fnspid_csv(
                source,
                db,
                start_utc=datetime(2020, 1, 1, tzinfo=timezone.utc),
                end_utc=datetime(2020, 1, 2, tzinfo=timezone.utc),
            )
            self.assertEqual(stats["rows_kept"], 1)
            conn = sqlite3.connect(db)
            try:
                columns = [row[1] for row in conn.execute("PRAGMA table_info(articles)")]
                title, publisher = conn.execute(
                    "SELECT title, publisher FROM articles"
                ).fetchone()
            finally:
                conn.close()
            self.assertNotIn("Article", columns)
            self.assertEqual(title, "Alpha beta gamma")
            self.assertEqual(publisher, "Wire")


if __name__ == "__main__":
    unittest.main()
