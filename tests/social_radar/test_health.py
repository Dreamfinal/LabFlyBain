import unittest
from labflybain.social_radar.health import summarize_envelopes

class HealthTests(unittest.TestCase):
    def test_clock_jumps_do_not_claim_source_loss_or_gaplessness(self):
        rows = [{"received_monotonic_ns": i*1_000_000_000,
                 "event": {"time_us": t, "kind": "identity"}} for i, t in
                enumerate([10_000_000, 30_000_000, 20_000_000])]
        value = summarize_envelopes(rows)
        self.assertEqual(value["provider_time_regressions_in_receive_order"], 1)
        self.assertEqual(value["maximum_provider_time_jump_seconds"], 20)
        self.assertEqual(value["global_upstream_coverage"], "UNKNOWN")

if __name__ == "__main__":
    unittest.main()
