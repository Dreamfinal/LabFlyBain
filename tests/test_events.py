from __future__ import annotations

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.events import (
    FilingEvent,
    is_qualifying_8k,
    merge_filing_events,
    parse_acceptance_datetime_header,
    parse_items,
)


class EventTests(unittest.TestCase):
    def test_acceptance_datetime_header_converts_eastern_to_utc(self):
        summer = parse_acceptance_datetime_header("<ACCEPTANCE-DATETIME>20240701163000")
        winter = parse_acceptance_datetime_header("<ACCEPTANCE-DATETIME>20240101163000")
        self.assertEqual(summer, datetime(2024, 7, 1, 20, 30, tzinfo=timezone.utc))
        self.assertEqual(winter, datetime(2024, 1, 1, 21, 30, tzinfo=timezone.utc))

    def test_qualifying_items_and_amendment_exclusion(self):
        qualifying = {"2.02", "5.02"}
        items = parse_items("2.02, 9.01")
        self.assertTrue(is_qualifying_8k("8-K", items, qualifying))
        self.assertFalse(is_qualifying_8k("8-K/A", items, qualifying))
        self.assertFalse(is_qualifying_8k("8-K", parse_items("9.01"), qualifying))

    def test_event_merge_is_anchored_to_earliest_acceptance(self):
        t0 = datetime(2024, 1, 1, 12, 0, tzinfo=timezone.utc)
        events = [
            FilingEvent(t0, "0000000001", "a", ("2.02",)),
            FilingEvent(t0.replace(hour=17), "0000000001", "b", ("5.02",)),
            FilingEvent(t0.replace(hour=22), "0000000001", "c", ("2.02",)),
        ]
        merged = merge_filing_events(events, merge_hours=6)
        self.assertEqual(len(merged), 2)
        self.assertEqual(merged[0].accessions, ("a", "b"))
        self.assertEqual(merged[1].accessions, ("c",))


if __name__ == "__main__":
    unittest.main()
