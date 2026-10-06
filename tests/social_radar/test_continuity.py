import unittest
from labflybain.social_radar.continuity import compare_streams

def event(t, key):
    return {"time_us": t, "kind": "commit", "commit":
            {"collection": "app.bsky.feed.post", "operation": "create", "rkey": key}}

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

    def test_empty_has_no_fake_pass(self):
        self.assertEqual(compare_streams([], [])["status"], "INSUFFICIENT_DATA")

if __name__ == "__main__":
    unittest.main()
