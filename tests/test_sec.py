from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.sec import SecClient, _flatten_submission_payload, is_operating_submission


class SecTests(unittest.TestCase):
    def test_sec_client_requires_contact_email(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                SecClient(user_agent="LabFlyBain/0.1 https://github.com/Dreamfinal/LabFlyBain")

    def test_sec_client_accepts_declared_contact(self):
        client = SecClient(user_agent="Example Research contact@example.com")
        self.assertIn("contact@example.com", client.user_agent)

    def test_operating_company_filter_uses_sec_entity_type(self):
        self.assertTrue(is_operating_submission({"entityType": "operating"}))
        self.assertTrue(is_operating_submission({"entityType": " Operating "}))
        self.assertFalse(is_operating_submission({"entityType": "investment"}))
        self.assertFalse(is_operating_submission({}))

    def test_submission_payload_flattens_parallel_arrays(self):
        payload = {
            "filings": {
                "recent": {
                    "accessionNumber": ["0001-24-000001", "0001-24-000002"],
                    "form": ["8-K", "10-Q"],
                    "items": ["2.02,9.01", ""],
                    "acceptanceDateTime": [
                        "2024-01-02T20:00:00.000Z",
                        "2024-01-03T20:00:00.000Z",
                    ],
                }
            }
        }
        rows = _flatten_submission_payload(payload)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["form"], "8-K")
        self.assertEqual(rows[0]["items"], "2.02,9.01")


if __name__ == "__main__":
    unittest.main()
