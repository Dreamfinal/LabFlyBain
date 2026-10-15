import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from lab002_s60_shared import (
    FROZEN_A_CODE_INDEX,
    FROZEN_A_FLY_INDEX,
    FROZEN_B_DISPOSITION,
    frozen_sources,
    load_dev_tapes,
    load_frozen_pair,
    summarize_runs,
)


class S60SharedHarnessTests(unittest.TestCase):
    def test_frozen_pair_and_code_fly_artifacts(self):
        pair = load_frozen_pair(ROOT)
        self.assertEqual(9, pair.code_index)
        self.assertEqual(1, pair.fly_index)
        self.assertEqual(448, len(pair.code_action_hashes))
        self.assertEqual(448, len(pair.fly_action_hashes))
        self.assertEqual(FROZEN_A_CODE_INDEX, pair.code_index)
        self.assertEqual(FROZEN_A_FLY_INDEX, pair.fly_index)
        self.assertEqual("NOT_MATCHED", FROZEN_B_DISPOSITION)

    def test_dev_tapes_are_contestant_only_and_pinned(self):
        tapes = load_dev_tapes(ROOT)
        self.assertEqual(448, len(tapes))
        self.assertEqual(list(range(448)), [t.ordinal for t in tapes])
        self.assertTrue(all(len(t.tape.splitlines()) == 256 for t in tapes))
        contestant = ROOT / "data/processed/lab002_s20_dev/contestant"
        self.assertTrue((contestant / "observations.jsonl").exists())
        self.assertTrue((contestant / "manifest.json").exists())

    def test_frozen_sources_are_distinct_and_self_contained(self):
        code_source, fly_source = frozen_sources()
        self.assertNotEqual(code_source, fly_source)
        self.assertIn("def consume", code_source)
        self.assertIn("def consume", fly_source)
        for source in (code_source, fly_source):
            for forbidden in (
                "open(", "socket", "truth", "sidecar", "quota", "subprocess",
            ):
                self.assertNotIn(forbidden, source)

    def test_summary_marks_unqualified_cpu_without_losing_hard_gates(self):
        base = {
            "input_sha256": "a",
            "consumed_sha256": "a",
            "affinity_mask": 1,
            "identity": {"is_app_container": True},
            "process_cpu_seconds": 0.05,
            "peak_rss_bytes": 1024,
            "monotonic_wall_seconds": 0.2,
            "cpu_qualified": False,
        }
        runs = [{
            "code": {
                "resource": dict(base),
                "end_to_end_cpu_seconds": 0.051,
                "end_to_end_wall_seconds": 0.21,
            },
            "fly": {
                "resource": dict(base),
                "end_to_end_cpu_seconds": 0.051,
                "end_to_end_wall_seconds": 0.21,
            },
        }]
        summary = summarize_runs(runs)
        self.assertFalse(summary["cpu_comparison_qualified"])
        self.assertTrue(summary["parity"]["all_tape_sha_equal"])
        self.assertTrue(summary["parity"]["all_consumed_sha_equal"])
        self.assertEqual(0, summary["policies"]["code"]["cpu_qualified_episodes"])

    def test_no_hybrid_is_declared_in_s60_module(self):
        source = (ROOT / "src/lab002_s60_shared.py").read_text(encoding="utf-8")
        self.assertNotIn("hybrid_source", source)
        self.assertNotIn("HybridPolicy", source)


if __name__ == "__main__":
    unittest.main()
