from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.gdelt_probe import (
    association_hits,
    normalize,
    requested_stamps,
    safe_surface_hit,
)


class GdeltProbeTests(unittest.TestCase):
    def test_sampling_grid_has_eight_hourly_windows_per_day(self):
        stamps = requested_stamps()
        self.assertEqual(len(stamps), 96)
        self.assertEqual(stamps[0], "20180102000000")
        self.assertEqual(stamps[-1], "20230615214500")

    def test_intel_surface_guard_rejects_generic_lowercase_intel(self):
        self.assertFalse(safe_surface_hit("US intel report warns of risks", "https://x.test/story", "INTC"))
        self.assertTrue(safe_surface_hit("Intel unveils new chip", "https://x.test/story", "INTC"))

    def test_att_ambiguous_t_inc_is_not_org_alias(self):
        org_hits, surface_hits = association_hits(["T Inc"], "", "https://x.test/story")
        self.assertNotIn("T", org_hits)
        self.assertNotIn("T", surface_hits)
        org_hits, _ = association_hits(["AT&T Inc"], "", "https://x.test/story")
        self.assertIn("T", org_hits)

    def test_micron_ventures_is_not_parent_surface_fallback(self):
        self.assertFalse(safe_surface_hit("Micron Ventures backs startup", "https://x.test/story", "MU"))
        self.assertTrue(safe_surface_hit("Micron Technology expands fab", "https://x.test/story", "MU"))

    def test_normalize_preserves_att_semantics(self):
        self.assertEqual(normalize("AT&T Inc."), "at and t inc")


if __name__ == "__main__":
    unittest.main()
