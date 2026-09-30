from __future__ import annotations

import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.config import load_frozen_config
from labflybain.splits import split_name


class IntegrityManifestTests(unittest.TestCase):
    def test_verified_fnspid_source_manifest_matches_frozen_pin(self):
        config = load_frozen_config()
        path = (
            ROOT
            / "experiments"
            / "LAB-001-market-loom"
            / "manifests"
            / "fnspid-source.json"
        )
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload["source_identity"]["commit"], config["fnspid"]["commit"])
        self.assertEqual(
            payload["source_identity"]["source_path"],
            config["fnspid"]["path"],
        )
        self.assertEqual(len(payload["artifacts"]), 1)
        artifact = payload["artifacts"][0]
        self.assertTrue(artifact["verified"])
        self.assertEqual(
            artifact["sha256"],
            config["fnspid"]["expected_sha256"],
        )
        self.assertEqual(
            artifact["expected_sha256"],
            config["fnspid"]["expected_sha256"],
        )
        self.assertFalse(Path(artifact["local_path"]).is_absolute())

    def test_holdout_is_disjoint_from_development_and_tuning(self):
        config = load_frozen_config()
        split_cfg = config["splits"]
        before = datetime(2021, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
        boundary = datetime(2022, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        last = datetime(2023, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
        after = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        self.assertEqual(split_name(before, split_cfg), "tuning")
        self.assertEqual(split_name(boundary, split_cfg), "holdout")
        self.assertEqual(split_name(last, split_cfg), "holdout")
        self.assertIsNone(split_name(after, split_cfg))


if __name__ == "__main__":
    unittest.main()
