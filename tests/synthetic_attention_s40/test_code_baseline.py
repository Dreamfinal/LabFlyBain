import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from lab002_code_s40 import (  # noqa: E402
    CodeConfig,
    CodePolicy,
    LoadedEpisode,
    _decode_s40_action,
    _s40_bootstrap,
    aggregate_config,
    code_configs,
    code_pareto_frontier,
    consumer_source,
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


class Code32S40Tests(unittest.TestCase):
    def test_grid_order_and_count(self):
        configs = code_configs()
        self.assertEqual(32, len(configs))
        self.assertEqual((125, 64, 750, 16, 1024), configs[0].values)
        self.assertEqual((125, 64, 750, 16, 2048), configs[1].values)
        self.assertEqual((125, 64, 750, 32, 1024), configs[2].values)
        self.assertEqual((250, 128, 875, 32, 2048), configs[-1].values)

    def test_frozen_equation_first_two_ticks_and_repeat(self):
        config = code_configs()[0]
        policy = CodePolicy(config)
        intensities = [0] * 16
        counts = [0] * 16
        intensities[0] = 1000
        counts[0] = 1
        self.assertEqual(0, policy.consume(row(0, intensities, counts)))
        self.assertEqual(125, policy.m[0])
        self.assertEqual(872, policy.c[0])
        self.assertEqual(1808, policy.a[0])
        self.assertEqual(0, policy.d[0])
        self.assertEqual(0, policy.consume(row(1, intensities, counts)))
        self.assertEqual(234, policy.m[0])
        self.assertEqual(1619, policy.c[0])
        self.assertEqual(3786, policy.a[0])
        self.assertEqual(1, policy.d[0])

    def test_negative_floor_is_mathematical_floor(self):
        config = CodeConfig(99, 125, 64, 750, 16, 0)
        policy = CodePolicy(config)
        hot = [0] * 16
        hot[0] = 1000
        policy.consume(row(0, hot, [0] * 16))
        policy.consume(row(1, [0] * 16, [0] * 16))
        # floor(125*(0-125)/1000) == -16, not truncation toward zero (-15)
        self.assertEqual(109, policy.m[0])

    def test_lowest_group_wins_exact_tie(self):
        config = CodeConfig(99, 125, 64, 750, 16, 0)
        self.assertEqual(0, CodePolicy(config).consume(row()))

    def test_child_source_matches_reference_all_configs(self):
        sequence = []
        for tick in range(8):
            counts = [0] * 16
            intensities = [0] * 16
            g = tick % 4
            counts[g] = 1 + (tick % 2)
            intensities[g] = 200 + 137 * tick
            if tick in (3, 6):
                counts[7] = 2
                intensities[7] = 1200 - 50 * tick
            sequence.append(row(tick, intensities, counts))
        for config in code_configs():
            reference = CodePolicy(config)
            ns = {}
            exec(compile(consumer_source(config), "<consumer>", "exec"), ns, ns)
            consume = ns["consume"]
            for item in sequence:
                self.assertEqual(reference.consume(item), consume(row_bytes(item)),
                                 (config.index, item["tick"]))

    def test_optimized_child_matches_reference_full_synthetic_tape_all_configs(self):
        sequence = []
        for tick in range(256):
            counts = [0] * 16
            intensities = [0] * 16
            for group in range(16):
                count = (tick + 3 * group) % 5
                counts[group] = count
                if count:
                    intensities[group] = (tick * 137 + group * 251) % 4001
            if tick in (0, 31, 63, 127, 191, 255):
                counts[tick % 16] = 4
                intensities[tick % 16] = 4000
            sequence.append(row(tick, intensities, counts))
        for config in code_configs():
            reference = CodePolicy(config)
            ns = {}
            exec(compile(consumer_source(config), "<consumer>", "exec"), ns, ns)
            consume = ns["consume"]
            for item in sequence:
                expected = reference.consume(item)
                actual = consume(row_bytes(item))
                self.assertEqual(expected, actual, (config.index, item["tick"]))
                self.assertEqual(reference.m, ns["_m"], (config.index, item["tick"], "m"))
                self.assertEqual(reference.c, ns["_c"], (config.index, item["tick"], "c"))
                self.assertEqual(reference.a, ns["_a"], (config.index, item["tick"], "a"))
                self.assertEqual(reference.d, ns["_d"], (config.index, item["tick"], "d"))
                self.assertEqual(reference.prior_nonzero, ns["_prior_nonzero"],
                                 (config.index, item["tick"], "prior"))

    def test_child_source_has_no_file_network_or_truth_access(self):
        source = consumer_source(code_configs()[0])
        self.assertIn("_CM=b'\"group_count\":[", source)
        self.assertIn("_IM=b'\"group_intensity_milli\":[", source)
        for forbidden in ("import json", "open(", "import os", "import sys", "subprocess",
                          "pathlib", "socket", "truth", "sidecar", "quota"):
            self.assertNotIn(forbidden, source)

    def test_s40_action_ascii_framing_all_groups(self):
        self.assertEqual("SKIP", _decode_s40_action(b"S"))
        for group in range(16):
            payload = f"R{group:02d}".encode("ascii")
            self.assertEqual(group, _decode_s40_action(payload))
            self.assertNotIn(b"\n", payload)
            self.assertNotIn(b"\t", payload)
        for invalid in (b"R", b"R0", b"R16", b"R99", b"RX0", b"R\n", b"X"):
            self.assertEqual("INVALID_ACTION", _decode_s40_action(invalid))

    def test_s40_bootstrap_uses_ascii_route_payload(self):
        wrapper = _s40_bootstrap("def consume(row):\n return 10\n")
        self.assertIn("_routes=(b'R00'", wrapper)
        self.assertIn("_encoded=_routes[_action]", wrapper)
        self.assertIn("_nonce=_line[:32]", wrapper)
        self.assertIn("_tick=_line[33:36]", wrapper)
        self.assertIn("_row=_line[37:-1]", wrapper)
        self.assertNotIn("split(b'\\t',2)", wrapper)
        self.assertNotIn("b'R'+bytes((_action,))", wrapper)

    def test_exact_objective_aggregation(self):
        episodes = []
        actions = []
        ordinal = 0
        for family in range(7):
            for episode_index in range(64):
                positive = episode_index < 16
                target = ({
                    "target_id": f"t-{family}-{episode_index}",
                    "target_group": 0,
                    "first_sufficient_tick": 0,
                    "deadline_tick": 0,
                } if positive else None)
                episodes.append(LoadedEpisode(
                    ordinal, b"", "",
                    {"family_index": family,
                     "role": "positive" if positive else "background_negative",
                     "target": target},
                ))
                tape_actions = ["SKIP"] * 256
                if positive:
                    tape_actions[0] = 0
                actions.append(tape_actions)
                ordinal += 1
        result = aggregate_config(episodes, actions)
        self.assertEqual([1, 1], result["macro_recall_fraction"])
        self.assertEqual([1, 1024], result["route_fraction_exact"])
        self.assertEqual([4095, 4096], result["development_objective_exact"])
        self.assertEqual(112, result["on_time_delivered_targets"])
        self.assertEqual(0, result["false_requests"])

    def test_winner_tie_keeps_lower_index(self):
        rows = []
        for i in range(32):
            rows.append({
                "development_objective_exact": [1 if i in (3, 4) else 0, 1],
                "macro_recall_fraction": [0, 1],
                "route_fraction_exact": [0, 1],
            })
        self.assertEqual(3, select_winner(rows))

    def test_pareto_dominance_and_metric_tie(self):
        rows = []
        metrics = [
            (1, 2, 1, 4),   # recall .5 route .25
            (3, 4, 1, 4),   # dominates 0
            (3, 4, 1, 4),   # exact duplicate, lower index 1 retained
            (1, 1, 1, 2),   # recall 1 route .5, nondominated
        ]
        for i in range(32):
            r, rd, q, qd = metrics[i] if i < 4 else (0, 1, 1, 1)
            rows.append({
                "development_objective_exact": [0, 1],
                "macro_recall_fraction": [r, rd],
                "route_fraction_exact": [q, qd],
            })
        self.assertEqual((1, 3), code_pareto_frontier(rows))


if __name__ == "__main__":
    unittest.main()
