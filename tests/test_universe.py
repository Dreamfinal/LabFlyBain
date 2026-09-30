from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.universe import (
    TickerMapping,
    build_mapping_index,
    entity_id_for_cik,
    resolve_ticker,
    select_universe,
)


class UniverseTests(unittest.TestCase):
    def test_dot_hyphen_alias_only_when_unambiguous(self):
        rows = [
            TickerMapping("BRK-B", "0001067983", "Berkshire Hathaway", "NYSE"),
            TickerMapping("ABC", "0000000001", "ABC", "Nasdaq"),
        ]
        index, ambiguous = build_mapping_index(rows)
        mapped = resolve_ticker("BRK.B", index, ambiguous)
        self.assertIsNotNone(mapped)
        self.assertEqual(mapped.cik, "0001067983")

    def test_ambiguous_exact_ticker_is_rejected(self):
        rows = [
            TickerMapping("ABC", "0000000001", "One", "NYSE"),
            TickerMapping("ABC", "0000000002", "Two", "NYSE"),
        ]
        index, ambiguous = build_mapping_index(rows)
        self.assertIsNone(resolve_ticker("ABC", index, ambiguous))

    def test_universe_ranking_uses_article_count_then_ticker(self):
        mappings = {
            "BBB": TickerMapping("BBB", "1", "B", "NYSE"),
            "AAA": TickerMapping("AAA", "2", "A", "Nasdaq"),
        }
        selected = select_universe(
            {"BBB": 600, "AAA": 600},
            mappings,
            {"0000000001": 12, "0000000002": 12},
            issuer_count=2,
        )
        self.assertEqual([row.ticker for row in selected], ["AAA", "BBB"])
        self.assertNotEqual(entity_id_for_cik("1"), entity_id_for_cik("2"))


if __name__ == "__main__":
    unittest.main()
