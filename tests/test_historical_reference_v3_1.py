from __future__ import annotations

import json
import unittest
from pathlib import Path

from labflybain.reference_labels_v3_1 import (
    OUTPUT_PATH,
    validate_reference_labels,
)


ROOT = Path(__file__).resolve().parents[1]


class HistoricalReferenceV31Tests(unittest.TestCase):
    def test_frozen_reference_labels_are_complete_and_sufficient(self):
        payload = json.loads(OUTPUT_PATH.read_text(encoding="utf-8"))
        report = validate_reference_labels(payload)
        self.assertTrue(report["valid"], report["errors"])
        self.assertEqual(report["units"], 30)
        self.assertEqual(report["by_split"]["development"]["stories"], 12)
        self.assertEqual(report["by_split"]["tuning"]["stories"], 17)
        self.assertEqual(report["by_split"]["holdout"]["stories"], 13)
        self.assertEqual(report["by_split"]["holdout"]["issuers"], 7)
        self.assertTrue(report["holdout_sufficient"])
        self.assertFalse(payload["detector_outputs_inspected"])
        self.assertFalse(payload["sec_anchors_inspected"])
        self.assertFalse(payload["market_outcomes_inspected"])


if __name__ == "__main__":
    unittest.main()
