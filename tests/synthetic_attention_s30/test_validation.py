import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts import lab002_s30_validation as s30  # noqa: E402


class IndependentS30ValidatorTests(unittest.TestCase):
    def test_protocol_boundary_and_fail_closed_vectors(self):
        results = s30.run_boundary_tests()
        self.assertEqual(20, len(results))
        self.assertTrue(all(item["status"] == "PASS" for item in results), results)

    def test_wire_rejects_additional_fields(self):
        row = {
            "schema": "lab002.synthetic.obs.v1", "tick": 0, "elapsed_ticks": 1,
            "missing_count": 0, "coverage_milli": 1000,
            "group_intensity_milli": [0] * 16, "group_count": [0] * 16,
            "family": "F1",
        }
        with self.assertRaisesRegex(s30.InvalidData, "WIRE_FIELDS"):
            s30.valid_row(row, 0, -1)

    def test_wire_rejects_boolean_as_integer(self):
        row = {
            "schema": "lab002.synthetic.obs.v1", "tick": False, "elapsed_ticks": 1,
            "missing_count": 0, "coverage_milli": 1000,
            "group_intensity_milli": [0] * 16, "group_count": [0] * 16,
        }
        with self.assertRaisesRegex(s30.InvalidData, "WIRE_INTEGER_TYPE"):
            s30.valid_row(row, 0, -1)

    def test_sorted_recipe_index_maps_back_to_original_schedule(self):
        master = 0xD118D001
        start = 32
        original, dropped = s30.expected_recipe_ticks(master, 0, 0, 0, start, [0])
        key_order = sorted(range(4), key=lambda i: f"{s30.raw(master, 0, 0, 3, i):016x}")
        self.assertEqual([original[key_order[0]]], dropped)

    def test_mask_positions_are_not_original_recipe_ordinals(self):
        keys = ["c", "a", "d", "b"]
        original_ticks = [10, 20, 30, 40]
        key_order = sorted(range(len(keys)), key=lambda i: keys[i])
        dropped_mask_positions = [0, 2]
        mapped_ticks = [original_ticks[key_order[position]] for position in dropped_mask_positions]
        self.assertEqual([20, 10], mapped_ticks)
        self.assertNotEqual([original_ticks[position] for position in dropped_mask_positions], mapped_ticks)

    def test_balanced_accuracy_uses_equal_paired_members(self):
        score, _ = s30.balanced_accuracy({"constant": [(7, 7)] * 112})
        self.assertEqual(0.5, score)


if __name__ == "__main__":
    unittest.main()
