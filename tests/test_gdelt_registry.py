from __future__ import annotations

import json
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.gdelt_registry import (
    RegistryMatcher,
    _automatic_alias_family,
    _clean_anchor_prefix,
    _safe_alias_candidate,
)


POLICY_PATH = (
    ROOT
    / "experiments"
    / "LAB-001-market-loom"
    / "gdelt_broad_pool_policy.json"
)


class GdeltRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))[
            "identity_alias_policy"
        ]

    def test_anchor_cleanup_removes_question_lead(self):
        self.assertEqual(
            _clean_anchor_prefix("Why Is Intel"),
            "Intel",
        )
        self.assertEqual(
            _clean_anchor_prefix("Options Now Available For General Electric"),
            "General Electric",
        )

    def test_entity_vehicle_alias_is_fail_closed(self):
        okay, reason = _safe_alias_candidate("iShares Silver Trust", self.policy)
        self.assertFalse(okay)
        self.assertEqual(reason, "blocked_token")

    def test_disjoint_supported_name_family_is_rejected(self):
        counts = Counter(
            {
                "acme": 24,
                "acme corporation": 8,
                "beta holdings": 5,
            }
        )
        forms = defaultdict(Counter)
        forms["acme"]["Acme"] = 24
        forms["acme corporation"]["Acme Corporation"] = 8
        forms["beta holdings"]["Beta Holdings"] = 5
        aliases, reasons = _automatic_alias_family(counts, forms, self.policy)
        self.assertEqual(aliases, [])
        self.assertIn("possible_identity_shift", reasons)

    def test_generic_single_token_needs_multiword_family(self):
        counts = Counter({"quasar": 12})
        forms = defaultdict(Counter)
        forms["quasar"]["Quasar"] = 12
        aliases, reasons = _automatic_alias_family(counts, forms, self.policy)
        self.assertEqual(aliases, [])
        self.assertIn("no_multiword_same_root_family", reasons)

    def test_automatic_single_token_surface_is_disabled(self):
        counts = Counter({"starbucks": 20, "starbucks corporation": 5})
        forms = defaultdict(Counter)
        forms["starbucks"]["Starbucks"] = 20
        forms["starbucks corporation"]["Starbucks Corporation"] = 5
        aliases, reasons = _automatic_alias_family(counts, forms, self.policy)
        self.assertEqual(reasons, [])
        by_name = {alias["normalized"]: alias for alias in aliases}
        self.assertEqual(by_name["starbucks"]["title_surface"], "disabled")
        self.assertEqual(
            by_name["starbucks corporation"]["title_surface"],
            "normalized_token_boundary",
        )

    def test_numeric_name_token_is_not_silently_mutilated(self):
        candidate = _clean_anchor_prefix("21st Century Fox")
        self.assertEqual(candidate, "21st Century Fox")
        okay, reason = _safe_alias_candidate(candidate, self.policy)
        self.assertFalse(okay)
        self.assertEqual(reason, "contains_digit")

    def test_substantive_root_extension_is_not_auto_promoted(self):
        counts = Counter({"newmont": 20, "newmont mining": 6})
        forms = defaultdict(Counter)
        forms["newmont"]["Newmont"] = 20
        forms["newmont mining"]["Newmont Mining"] = 6
        aliases, reasons = _automatic_alias_family(counts, forms, self.policy)
        self.assertEqual(aliases, [])
        self.assertIn("no_multiword_same_root_family", reasons)

    def test_dynamic_single_token_is_title_case_sensitive_and_not_url(self):
        registry = {
            "schema_version": 1,
            "entries": {
                "ACME": {
                    "registry_eligible": True,
                    "aliases": [
                        {
                            "text": "Acme",
                            "normalized": "acme",
                            "token_count": 1,
                            "organization_exact": False,
                            "title_surface": "case_sensitive_token_boundary",
                            "url_path_surface": False,
                        },
                        {
                            "text": "Acme Corporation",
                            "normalized": "acme corporation",
                            "token_count": 2,
                            "organization_exact": True,
                            "title_surface": "normalized_token_boundary",
                            "url_path_surface": True,
                        },
                    ],
                }
            },
        }
        matcher = RegistryMatcher(registry, ["ACME"])
        org, surface = matcher.association_hits([], "Acme launches product", "https://x.test/story")
        self.assertNotIn("ACME", org)
        self.assertIn("ACME", surface)
        _, surface = matcher.association_hits([], "acme launches product", "https://x.test/story")
        self.assertNotIn("ACME", surface)
        _, surface = matcher.association_hits([], "", "https://x.test/acme")
        self.assertNotIn("ACME", surface)
        _, surface = matcher.association_hits([], "", "https://x.test/acme-corporation-update")
        self.assertIn("ACME", surface)

    def test_dynamic_org_requires_exact_multiword_alias(self):
        registry = {
            "schema_version": 1,
            "entries": {
                "ACME": {
                    "registry_eligible": True,
                    "aliases": [
                        {
                            "text": "Acme Corporation",
                            "normalized": "acme corporation",
                            "token_count": 2,
                            "organization_exact": True,
                            "title_surface": "normalized_token_boundary",
                            "url_path_surface": True,
                        }
                    ],
                }
            },
        }
        matcher = RegistryMatcher(registry, ["ACME"])
        org, _ = matcher.association_hits(["Acme Corporation"], "", "https://x.test/")
        self.assertIn("ACME", org)
        org, _ = matcher.association_hits(["Acme"], "", "https://x.test/")
        self.assertNotIn("ACME", org)

    def test_legacy_guards_remain_active(self):
        registry = {
            "schema_version": 1,
            "entries": {
                ticker: {"registry_eligible": True, "aliases": []}
                for ticker in ("INTC", "T", "MU")
            },
        }
        matcher = RegistryMatcher(registry, ["INTC", "T", "MU"])
        _, surface = matcher.association_hits([], "US intel report warns of risks", "https://x.test/story")
        self.assertNotIn("INTC", surface)
        _, surface = matcher.association_hits([], "Intel unveils new chip", "https://x.test/story")
        self.assertIn("INTC", surface)
        org, _ = matcher.association_hits(["T Inc"], "", "https://x.test/story")
        self.assertNotIn("T", org)
        _, surface = matcher.association_hits([], "Micron Ventures backs startup", "https://x.test/story")
        self.assertNotIn("MU", surface)


if __name__ == "__main__":
    unittest.main()
