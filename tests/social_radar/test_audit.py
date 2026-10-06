import unittest
from labflybain.social_radar.audit import (
    adjudicate,
    blind_document_view,
    causal_quote_context,
    fragmentation,
    pair_estimate,
    sample_pairs,
)

class AuditTests(unittest.TestCase):
    def test_stratified_sampling_and_weights(self):
        docs = [dict(id=str(i), cluster_id="c", text_hash="x" if i < 3 else "y",
                     urls=[]) for i in range(4)]
        sample, population = sample_pairs(docs, per_stratum=1)
        self.assertEqual(population, {"exact": 3, "other": 3})
        self.assertEqual(sample, sample_pairs(list(reversed(docs)), per_stratum=1)[0])
        labels = {p["audit_id"]: ("SAME" if p["stratum"] == "exact" else "DIFFERENT")
                  for p in sample}
        self.assertEqual(pair_estimate(sample, population, labels)["weighted_conservative_precision"], .5)

    def test_unknown_not_dropped_and_no_fake_consensus(self):
        sample = [dict(audit_id="a", stratum="url"), dict(audit_id="b", stratum="url")]
        result = pair_estimate(sample, {"url": 2}, {"a": "SAME", "b": "UNCERTAIN"})
        self.assertEqual(result["weighted_conservative_precision"], .5)
        agreed, disagreements = adjudicate({"a": "SAME"}, {"a": "DIFFERENT"})
        self.assertEqual(agreed, {})
        self.assertIn("a", disagreements)

    def test_fragmentation_denominator_is_reference_stories(self):
        result = fragmentation({"a": "s1", "b": "s1", "c": "s2"},
                               {"a": "c1", "b": "c2", "c": "c3"})
        self.assertEqual(result["sample_fragmentation_rate"], .5)

    def test_blind_quote_view_requires_causal_provenance_and_hides_target_identity(self):
        doc = {
            "text": "Commentary",
            "urls": [],
            "time_us": 200,
            "decision_clock": 2_000,
            "decision_clock_domain": "received_monotonic_ns",
            "quote_context": {
                "text": "Observed target",
                "urls": ["https://example.test/story"],
                "time_us": 100,
                "decision_clock": 1_000,
                "decision_clock_domain": "received_monotonic_ns",
                "provenance": {
                    "source": "causal_active_record",
                    "target_event_index": 1,
                    "assignment_event_index": 2,
                    "target_uri": "at://secret/target",
                    "target_cid": "cid-secret",
                    "target_observed_before_assignment": True,
                    "assignment_decision_clock": 2_000,
                    "assignment_decision_clock_domain": "received_monotonic_ns",
                    "future_hydration": False,
                },
            },
        }
        quote = causal_quote_context(doc)
        self.assertIsNotNone(quote)
        self.assertNotIn("target_uri", quote["provenance"])
        self.assertEqual(blind_document_view(doc)["quote_context"]["text"], "Observed target")
        future = {**doc, "quote_context": {**doc["quote_context"],
            "provenance": {**doc["quote_context"]["provenance"], "future_hydration": True}}}
        self.assertIsNone(causal_quote_context(future))
        self.assertNotIn("quote_context", blind_document_view(future))
        future_clock = {**doc, "quote_context": {**doc["quote_context"],
            "decision_clock": 3_000}}
        self.assertIsNone(causal_quote_context(future_clock))

if __name__ == "__main__":
    unittest.main()
