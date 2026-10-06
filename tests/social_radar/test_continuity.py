import unittest
from labflybain.social_radar.continuity import compare_streams

def event(t, key):
    return {"time_us": t, "kind": "commit", "commit":
            {"collection": "app.bsky.feed.post", "operation": "create", "rkey": key}}

def cursor_event(cursor, key):
    value = event(cursor, key)
    value["cursor"] = cursor
    return value

class ContinuityTests(unittest.TestCase):
    def test_differential_loss_and_overlap_dedup(self):
        a = [event(0, "start"), event(10, "a"), event(10, "a"), event(30, "end")]
        b = [event(0, "start"), event(10, "a"), event(20, "b"), event(30, "end")]
        r = compare_streams(a, b, edge_margin_us=1)
        self.assertEqual(r["missing_from_primary"], 1)
        self.assertEqual(r["primary_capture_relative_to_shadow"], .5)
        self.assertEqual(r["upstream_completeness"], "UNKNOWN")

    def test_edges_not_falsely_counted_missing(self):
        a = [event(10, "a"), event(20, "b"), event(30, "c")]
        b = [event(0, "z")] + a + [event(40, "end")]
        r = compare_streams(a, b, edge_margin_us=1)
        self.assertEqual(r["missing_from_primary"], 0)

    def test_repaired_comparator_uses_cursor_and_requires_it(self):
        a = [cursor_event(100, "start"), cursor_event(101, "a"), cursor_event(104, "end")]
        b = [cursor_event(100, "start"), cursor_event(101, "a"), cursor_event(102, "b"), cursor_event(104, "end")]
        r = compare_streams(a, b, clock_domain="provider_cursor", edge_margin_cursor=0)
        self.assertEqual(r["clock_domain"], "provider_cursor")
        self.assertEqual(r["common_lower_cursor"], 100)
        self.assertEqual(r["missing_from_primary"], 1)
        self.assertEqual(compare_streams([event(1, "a")], [event(2, "a")], clock_domain="provider_cursor")["status"], "INSUFFICIENT_DATA")

    def test_local_decision_clock_domain_is_rejected_for_comparison(self):
        with self.assertRaises(ValueError):
            compare_streams([], [], clock_domain="received_monotonic_ns")

    def test_empty_has_no_fake_pass(self):
        self.assertEqual(compare_streams([], []) ["status"], "INSUFFICIENT_DATA")

if __name__ == "__main__":
    unittest.main()
