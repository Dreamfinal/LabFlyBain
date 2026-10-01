from __future__ import annotations

import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from labflybain.hn_v3 import HNFirstObservedStoreV3, sanitize_hn_item


UTC = timezone.utc


class FakeHNClient:
    def __init__(self, maxitem: int, items: dict[int, dict | None]):
        self._maxitem = maxitem
        self._items = items

    def maxitem(self) -> int:
        return self._maxitem

    def item(self, item_id: int):
        return self._items.get(item_id)


class HackerNewsV3Tests(unittest.TestCase):
    def test_sanitizer_drops_score_and_descendants(self):
        payload = sanitize_hn_item(
            {
                "id": 101,
                "time": 1_700_000_000,
                "type": "story",
                "by": "alice",
                "title": "Google news",
                "url": "https://example.com",
                "score": 999,
                "descendants": 500,
            },
            first_observed_at_utc=datetime(2026, 10, 2, tzinfo=UTC),
        )
        self.assertNotIn("score", payload)
        self.assertNotIn("descendants", payload)
        self.assertIn("payload_sha256", payload)

    def test_initialize_sets_cursor_without_backfill(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hn.sqlite3"
            with HNFirstObservedStoreV3(path) as store:
                result = store.initialize_cursor(
                    100,
                    initialized_at_utc=datetime(2026, 10, 2, tzinfo=UTC),
                )
                self.assertEqual(result["backfilled_ids"], 0)
                self.assertEqual(store.cursor(), 100)
                self.assertEqual(store.item_count(), 0)

    def test_poll_captures_new_items_and_retries_transient_hole(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hn.sqlite3"
            with HNFirstObservedStoreV3(path) as store:
                store.initialize_cursor(100)
                first = FakeHNClient(
                    102,
                    {
                        101: None,
                        102: {
                            "id": 102,
                            "time": 1_700_000_000,
                            "type": "story",
                            "by": "bob",
                            "title": "Google",
                        },
                    },
                )
                result = store.poll_once(first)
                self.assertEqual(result.observed_maxitem, 102)
                self.assertEqual(store.cursor(), 102)
                self.assertEqual(store.item_count(), 1)
                self.assertEqual(store.hole_counts()["pending"], 1)

                second = FakeHNClient(
                    102,
                    {
                        101: {
                            "id": 101,
                            "time": 1_700_000_001,
                            "type": "comment",
                            "by": "alice",
                            "text": "Google comment",
                        }
                    },
                )
                store.poll_once(second)
                self.assertEqual(store.item_count(), 2)
                self.assertEqual(store.hole_counts()["pending"], 0)
                self.assertEqual(store.hole_counts()["resolved"], 1)
                self.assertTrue(store.validate_items()["valid"])

    def test_first_observed_row_is_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "hn.sqlite3"
            with HNFirstObservedStoreV3(path) as store:
                at = datetime(2026, 10, 2, tzinfo=UTC)
                inserted = store._insert_first_observed(
                    {
                        "id": 1,
                        "time": 1_700_000_000,
                        "type": "story",
                        "title": "first title",
                    },
                    observed_at_utc=at,
                )
                self.assertTrue(inserted)
                changed = store._insert_first_observed(
                    {
                        "id": 1,
                        "time": 1_700_000_000,
                        "type": "story",
                        "title": "later edited title",
                    },
                    observed_at_utc=at,
                )
                self.assertFalse(changed)
                item = next(iter(store.iter_items()))
                self.assertEqual(item["title_first_seen"], "first title")


if __name__ == "__main__":
    unittest.main()
