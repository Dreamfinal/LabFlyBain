import unittest
from labflybain.social_radar.audit import sample_pairs, pair_estimate, adjudicate, fragmentation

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

if __name__ == "__main__":
    unittest.main()
