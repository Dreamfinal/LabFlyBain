from __future__ import annotations

import contextlib
import io
import os
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.poc_cli_v2 import _sec_client, build_parser, cmd_status


class PocCliV2Tests(unittest.TestCase):
    def test_cli_exposes_dataset_commands_but_no_training_or_benchmark(self):
        parser = build_parser()
        choices = parser._subparsers._group_actions[0].choices
        self.assertEqual(
            set(choices),
            {
                "status",
                "acquire-sec",
                "build-episodes",
                "verify-selected-sec",
                "build-features",
                "check-dataset",
                "build-all",
            },
        )
        self.assertNotIn("train", choices)
        self.assertNotIn("benchmark", choices)

    def test_sec_client_fails_closed_without_real_contact(self):
        with patch.dict(os.environ, {"SEC_USER_AGENT": ""}, clear=False):
            with self.assertRaises(SystemExit) as ctx:
                _sec_client(60)
        self.assertIn("contact email", str(ctx.exception))

    def test_status_reports_sec_blocker_without_network(self):
        with patch.dict(os.environ, {"SEC_USER_AGENT": ""}, clear=False):
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                result = cmd_status(object())
        self.assertEqual(result, 0)
        output = buffer.getvalue()
        self.assertIn('"sec_user_agent_set": false', output)
        self.assertIn('"training_or_benchmark_command_available": false', output)


if __name__ == "__main__":
    unittest.main()
