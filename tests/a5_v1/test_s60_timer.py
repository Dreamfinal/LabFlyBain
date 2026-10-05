"""Timer-readiness rejection tests; no data or controller execution."""
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[2] / 'scripts/a5_s60/a5_s60_timer_worker.py'
SPEC = importlib.util.spec_from_file_location('s60_timer', PATH)
timer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(timer)


class TimerGateTests(unittest.TestCase):
    def test_quantized_zero_p99_does_not_pass(self):
        rows = [[0, 0, 0, 10000]] * 1023 + [[0, 15625000, 0, 20000]]
        d = timer.describe(rows)
        self.assertEqual(d['raw_p99_ns'], 0)
        self.assertEqual(d['min_positive_delta_ns'], 15625000)
        self.assertEqual(timer.readiness([d])['timer_prerequisite'], 'BLOCKED')
        self.assertIsNone(timer.readiness([d])['qualified_cpu_p99_ns'])

    def test_all_zero_is_unresolved_not_free(self):
        result = timer.readiness([timer.describe([[0, 0, 0, 10000]])])
        self.assertEqual(result['reasons'], ['NO_POSITIVE_CPU_READING'])
        self.assertFalse(result['zero_means_zero_cpu_work'])

    def test_finer_timer_does_not_certify_entire_harness(self):
        result = timer.readiness([timer.describe([[0, 100, 0, 1000]])])
        self.assertEqual(result['timer_prerequisite'], 'REQUIRES_FURTHER_VALIDATION')
        self.assertFalse(result['S60_exit_PASS'])

    def test_reported_cpu_exceeding_wall_blocks_attribution(self):
        result = timer.readiness([timer.describe([[0, 1000000, 0, 1000]])])
        self.assertIn('CPU_DELTA_CANNOT_BE_ATTRIBUTED_TO_ENCLOSED_CALL', result['reasons'])

    def test_rare_fine_group_does_not_hide_coarse_group(self):
        fine = timer.describe([[0, 100, 0, 1000]])
        coarse = timer.describe([[0, 15625000, 0, 20000000]])
        self.assertEqual(timer.readiness([fine, coarse])['timer_prerequisite'], 'BLOCKED')

    def test_rare_fine_in_same_group_does_not_hide_coarse_distribution(self):
        rows = [[0, 15625000, 0, 20000000]] * 100 + [[0, 100, 0, 1000]]
        d = timer.describe(rows)
        self.assertEqual(d['positive_delta_gcd_ns'], 100)
        self.assertEqual(d['positive_delta_p99_ns'], 15625000)
        self.assertEqual(timer.readiness([d])['timer_prerequisite'], 'BLOCKED')

    def test_invalid_evidence_fails(self):
        for rows in ([], [[100, 0, 0, 1000]], [[0, 100, 1000, 0]]):
            with self.assertRaises(ValueError): timer.describe(rows)
        with self.assertRaises(ValueError): timer.readiness([])


if __name__ == '__main__':
    unittest.main()
