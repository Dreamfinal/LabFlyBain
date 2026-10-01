from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.gdelt_qualification import (
    deterministic_development_days,
    rank_qualified,
    requested_stamps,
    second_tuesday,
    topicality_included,
)


class GdeltQualificationTests(unittest.TestCase):
    def test_second_tuesday_rule(self):
        self.assertEqual(second_tuesday(2018, 1).isoformat(), "2018-01-09")
        self.assertEqual(second_tuesday(2020, 10).isoformat(), "2020-10-13")

    def test_development_calendar_is_twelve_fixed_days(self):
        self.assertEqual(
            deterministic_development_days(),
            [
                "20180109",
                "20180410",
                "20180710",
                "20181009",
                "20190108",
                "20190409",
                "20190709",
                "20191008",
                "20200114",
                "20200414",
                "20200714",
                "20201013",
            ],
        )

    def test_development_grid_has_ninety_six_bins(self):
        stamps = requested_stamps(
            deterministic_development_days(),
            range(0, 24, 3),
            (0,),
        )
        self.assertEqual(len(stamps), 96)
        self.assertEqual(stamps[0], "20180109000000")
        self.assertEqual(stamps[-1], "20201013210000")

    def test_surface_required_contract_excludes_org_only(self):
        self.assertTrue(topicality_included(org_hit=True, surface_hit=True))
        self.assertTrue(topicality_included(org_hit=False, surface_hit=True))
        self.assertFalse(topicality_included(org_hit=True, surface_hit=False))
        self.assertFalse(topicality_included(org_hit=False, surface_hit=False))

    def test_rank_qualified_is_deterministic(self):
        metrics = {
            "B": {
                "qualified": True,
                "active_day_fraction": 0.9,
                "active_bin_fraction": 0.4,
                "total_distinct_sources": 10,
            },
            "A": {
                "qualified": True,
                "active_day_fraction": 0.9,
                "active_bin_fraction": 0.4,
                "total_distinct_sources": 10,
            },
            "C": {
                "qualified": False,
                "active_day_fraction": 1.0,
                "active_bin_fraction": 1.0,
                "total_distinct_sources": 999,
            },
        }
        self.assertEqual(rank_qualified(metrics), ["A", "B"])


if __name__ == "__main__":
    unittest.main()
