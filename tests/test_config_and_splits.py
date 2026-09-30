from __future__ import annotations

import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.config import load_feature_schema, load_frozen_config
from labflybain.splits import split_name, validate_split_config


class ConfigAndSplitTests(unittest.TestCase):
    def test_feature_schema_matches_frozen_order(self):
        schema = load_feature_schema()
        names = [item["name"] for item in schema["features"]]
        self.assertEqual(
            names,
            [
                "mentions_5m", "mentions_15m", "mentions_60m", "rate_z_5m",
                "growth_5_vs_prev15", "acceleration", "unique_publishers_15m",
                "publisher_entropy_60m", "unique_clusters_15m", "duplicate_ratio_15m",
                "novelty_ratio_15m", "silence_fraction_24h",
            ],
        )
        self.assertEqual(len(names), 12)

    def test_split_boundaries_are_chronological_and_nonoverlapping(self):
        config = load_frozen_config()
        validate_split_config(config["splits"])
        self.assertEqual(
            split_name(datetime(2020, 12, 31, 23, 55, tzinfo=timezone.utc), config["splits"]),
            "development",
        )
        self.assertEqual(
            split_name(datetime(2021, 1, 1, 0, 0, tzinfo=timezone.utc), config["splits"]),
            "tuning",
        )
        self.assertEqual(
            split_name(datetime(2022, 1, 1, 0, 0, tzinfo=timezone.utc), config["splits"]),
            "holdout",
        )

    def test_fnspid_pin_is_exact(self):
        config = load_frozen_config()
        self.assertEqual(config["fnspid"]["commit"], "fcd1056")
        self.assertEqual(
            config["fnspid"]["expected_sha256"],
            "1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da",
        )


if __name__ == "__main__":
    unittest.main()
