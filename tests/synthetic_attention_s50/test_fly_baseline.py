import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from lab002_fly_s50 import (
    FlyConfig,
    FlyPolicy,
    consumer_source,
    fly_configs,
    freeze_comparators,
    select_winner,
)


def row(tick=0, intensities=None, counts=None):
    return {
        "coverage_milli": 1000,
        "elapsed_ticks": min(256, tick + 1),
        "group_count": counts or [0] * 16,
        "group_intensity_milli": intensities or [0] * 16,
        "missing_count": 0,
        "schema": "lab002.synthetic.obs.v1",
        "tick": tick,
    }


def row_bytes(item):
    return json.dumps(item, sort_keys=True, separators=(",", ":")).encode("utf-8")


class Fly32S50Tests(unittest.TestCase):
    def test_grid_order_and_count(self):
        configs = fly_configs()
        self.assertEqual(32, len(configs))
        self.assertEqual((125, 875, 750, 1, 1200), configs[0].values)
        self.assertEqual((125, 875, 750, 1, 2400), configs[1].values)
        self.assertEqual((125, 875, 750, 2, 1200), configs[2].values)
        self.assertEqual((250, 937, 875, 2, 2400), configs[-1].values)

    def test_frozen_equation_first_two_ticks(self):
        policy = FlyPolicy(fly_configs()[0])
        intensities = [0] * 16
        counts = [0] * 16
        intensities[0] = 1000
        counts[0] = 1
        self.assertEqual(0, policy.consume(row(0, intensities, counts)))
        self.assertEqual(125, policy.h[0])
        self.assertEqual(2000, policy.z[0])
        self.assertEqual(0, policy.age[0])
        self.assertEqual(0, policy.consume(row(1, intensities, counts)))
        self.assertEqual(234, policy.h[0])
        self.assertEqual(2641, policy.z[0])
        self.assertEqual(0, policy.age[0])

    def test_empty_ticks_age_and_decay_all_groups(self):
        config = FlyConfig(99, 125, 875, 750, 1, 0)
        policy = FlyPolicy(config)
        hot = [0] * 16
        counts = [0] * 16
        hot[3] = 800
        counts[3] = 2
        policy.consume(row(0, hot, counts))
        self.assertEqual(0, policy.age[3])
        old_h, old_z = policy.h[3], policy.z[3]
        policy.consume(row(1))
        self.assertEqual(1, policy.age[3])
        self.assertEqual((875 * old_h) // 1000, policy.h[3])
        self.assertEqual((750 * old_z) // 1000, policy.z[3])
        self.assertEqual(256, policy.age[2])

    def test_lowest_group_wins_exact_tie(self):
        config = FlyConfig(99, 125, 875, 750, 1, 0)
        self.assertEqual(0, FlyPolicy(config).consume(row()))
    def test_child_source_matches_reference_all_configs(self):
        sequence = []
        for tick in range(12):
            counts = [0] * 16
            intensities = [0] * 16
            g = (3 * tick) % 16
            counts[g] = 1 + (tick % 4)
            intensities[g] = 180 + 151 * tick
            if tick in (4, 9):
                counts[7] = 2
                intensities[7] = 1500 - 37 * tick
            sequence.append(row(tick, intensities, counts))
        for config in fly_configs():
            reference = FlyPolicy(config)
            ns = {}
            exec(compile(consumer_source(config), "<consumer>", "exec"), ns, ns)
            consume = ns["consume"]
            for item in sequence:
                self.assertEqual(
                    reference.consume(item),
                    consume(row_bytes(item)),
                    (config.index, item["tick"]),
                )
                self.assertEqual(reference.h, ns["_h"])
                self.assertEqual(reference.z, ns["_z"])
                self.assertEqual(reference.age, ns["_age"])

    def test_optimized_child_full_tape_all_configs(self):
        sequence = []
        for tick in range(256):
            counts = [0] * 16
            intensities = [0] * 16
            for group in range(16):
                count = (tick + 5 * group) % 5
                counts[group] = count
                if count:
                    intensities[group] = (tick * 193 + group * 317) % 4001
            if tick in (0, 47, 95, 143, 191, 255):
                counts[(tick // 16) % 16] = 4
                intensities[(tick // 16) % 16] = 4000
            sequence.append(row(tick, intensities, counts))
        for config in fly_configs():
            reference = FlyPolicy(config)
            ns = {}
            exec(compile(consumer_source(config), "<consumer>", "exec"), ns, ns)
            consume = ns["consume"]
            for item in sequence:
                expected = reference.consume(item)
                actual = consume(row_bytes(item))
                self.assertEqual(expected, actual, (config.index, item["tick"]))
                self.assertEqual(reference.h, ns["_h"], (config.index, item["tick"], "h"))
                self.assertEqual(reference.z, ns["_z"], (config.index, item["tick"], "z"))
                self.assertEqual(reference.age, ns["_age"], (config.index, item["tick"], "age"))

    def test_child_source_has_no_file_network_truth_or_quota_access(self):
        source = consumer_source(fly_configs()[0])
        self.assertIn("_CM=b'\"group_count\":[", source)
        self.assertIn("_IM=b'\"group_intensity_milli\":[", source)
        for forbidden in (
            "import json", "open(", "import os", "import sys", "subprocess",
            "pathlib", "socket", "truth", "sidecar", "quota",
        ):
            self.assertNotIn(forbidden, source)

    def test_winner_tie_keeps_lower_index(self):
        rows = []
        for i in range(32):
            rows.append({
                "development_objective_exact": [1 if i in (7, 8) else 0, 1],
            })
        self.assertEqual(7, select_winner(rows))
    def test_comparator_global_veto(self):
        code = []
        fly = []
        for i in range(32):
            code.append({
                "macro_recall_fraction": [3, 4] if i == 1 else [0, 1],
                "route_fraction_exact": [1, 4] if i == 1 else [1, 1],
            })
            fly.append({
                "macro_recall_fraction": [1, 2],
                "route_fraction_exact": [1, 2],
            })
        frozen = freeze_comparators(code, [1], fly)
        self.assertEqual("NOT_COMPETITIVE", frozen["A"]["disposition"])
        self.assertEqual("NOT_COMPETITIVE", frozen["B"]["disposition"])
        self.assertEqual([], frozen["surviving_fly_indices"])

    def test_comparator_a_and_b_selection(self):
        code = []
        fly = []
        for i in range(32):
            code.append({
                "macro_recall_fraction": [0, 1],
                "route_fraction_exact": [1, 1],
            })
            fly.append({
                "macro_recall_fraction": [1, 10],
                "route_fraction_exact": [9, 10],
            })
        # Code frontier 0: high recall, close route for A.
        code[0] = {
            "macro_recall_fraction": [3, 5],
            "route_fraction_exact": [1, 5],
        }
        # Code frontier 1: recall-matched, lower route for B.
        code[1] = {
            "macro_recall_fraction": [1, 2],
            "route_fraction_exact": [1, 10],
        }
        # Competitive Fly candidates.
        fly[3] = {
            "macro_recall_fraction": [7, 10],
            "route_fraction_exact": [1, 5],
        }
        fly[4] = {
            "macro_recall_fraction": [1, 2],
            "route_fraction_exact": [1, 20],
        }
        frozen = freeze_comparators(code, [0, 1], fly)
        self.assertEqual("MATCHED", frozen["A"]["disposition"])
        self.assertEqual(3, frozen["A"]["fly_index"])
        self.assertEqual(0, frozen["A"]["code_index"])
        self.assertEqual([1, 10], frozen["A"]["fly_minus_code_recall_exact"])
        self.assertEqual("MATCHED", frozen["B"]["disposition"])
        self.assertEqual(4, frozen["B"]["fly_index"])
        self.assertEqual(1, frozen["B"]["code_index"])
        self.assertEqual([1, 20], frozen["B"]["code_minus_fly_route_exact"])


if __name__ == "__main__":
    unittest.main()
