from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from labflybain.hn_v3 import HNFirstObservedStoreV3
from labflybain.shakedown_supervisor_v3 import (
    initialize_or_resume_state_v3,
    shakedown_status_v3,
)


UTC = timezone.utc


class ShakedownSupervisorV3Tests(unittest.TestCase):
    def test_requires_initialized_hn_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(RuntimeError):
                initialize_or_resume_state_v3(
                    state_path=root / "state.json",
                    hn_store_path=root / "hn.sqlite3",
                )

    def test_initial_state_is_anchored_to_hn_initialization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hn = root / "hn.sqlite3"
            state_path = root / "state.json"
            started = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
            with HNFirstObservedStoreV3(hn) as store:
                store.initialize_cursor(123, initialized_at_utc=started)

            state, mode = initialize_or_resume_state_v3(
                state_path=state_path,
                hn_store_path=hn,
                now_utc=started + timedelta(minutes=1),
            )
            self.assertEqual(mode, "initialized")
            self.assertEqual(state.started_at_utc, started)
            self.assertEqual(state.target_end_utc, started + timedelta(hours=24))
            self.assertTrue(state_path.exists())

    def test_resume_preserves_original_start_and_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hn = root / "hn.sqlite3"
            state_path = root / "state.json"
            started = datetime(2026, 10, 2, 0, 0, tzinfo=UTC)
            with HNFirstObservedStoreV3(hn) as store:
                store.initialize_cursor(123, initialized_at_utc=started)

            state, _ = initialize_or_resume_state_v3(
                state_path=state_path,
                hn_store_path=hn,
                now_utc=started,
            )
            payload = state.as_dict()
            payload["hn_poll_attempts"] = 7
            state_path.write_text(json.dumps(payload), encoding="utf-8")

            resumed, mode = initialize_or_resume_state_v3(
                state_path=state_path,
                hn_store_path=hn,
                now_utc=started + timedelta(hours=2),
            )
            self.assertEqual(mode, "resumed")
            self.assertEqual(resumed.started_at_utc, started)
            self.assertEqual(resumed.hn_poll_attempts, 7)

    def test_status_reports_not_started_without_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            result = shakedown_status_v3(
                state_path=root / "state.json",
                hn_store_path=root / "hn.sqlite3",
                now_utc=datetime(2026, 10, 2, tzinfo=UTC),
            )
            self.assertEqual(result["status"], "not_started")
            self.assertFalse(result["hn_initialized"])


if __name__ == "__main__":
    unittest.main()
