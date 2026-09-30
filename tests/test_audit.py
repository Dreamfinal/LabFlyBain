from __future__ import annotations

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.audit import audit_news_db
from labflybain.config import load_frozen_config
from labflybain.news import create_news_db


class AuditTests(unittest.TestCase):
    def test_news_audit_reports_time_and_publisher_quality(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "news.sqlite3"
            conn = create_news_db(db)
            try:
                conn.executemany(
                    "INSERT INTO articles VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [
                        (
                            1,
                            "a",
                            "2021-01-01T00:00:00+00:00",
                            "AAA",
                            "one",
                            "u1",
                            "",
                        ),
                        (
                            2,
                            "b",
                            "2021-01-01T12:34:56+00:00",
                            "AAA",
                            "two",
                            "u2",
                            "Wire",
                        ),
                    ],
                )
                conn.commit()
            finally:
                conn.close()

            payload = audit_news_db(db, load_frozen_config())
            tuning = payload["split_time_quality"]["tuning"]
            self.assertEqual(tuning["rows"], 2)
            self.assertEqual(tuning["midnight_exact_rows"], 1)
            self.assertEqual(tuning["blank_publisher_rows"], 1)
            self.assertEqual(tuning["distinct_hhmmss_values"], 2)
            self.assertNotIn("Article", payload["columns"])


if __name__ == "__main__":
    unittest.main()
