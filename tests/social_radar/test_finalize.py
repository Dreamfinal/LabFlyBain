import unittest
from labflybain.social_radar.finalize import validate_pass, validate_hidden_map
import copy

class FinalizeTests(unittest.TestCase):
    def test_hidden_map_cannot_replace_or_duplicate_packet_sample(self):
        packet = {"pair_packets": [{"audit_id": "p"}, {"audit_id": "x"}],
                  "editorial_packets": [{"audit_id": "e"}]}
        hidden = {"within_pairs": [{"audit_id": "p", "stratum": "exact"}],
                  "cross_pairs": [{"audit_id": "x", "stratum": "cross_cluster_retrieval"}],
                  "pair_populations": {"exact": 1}, "cross_retrieval_population_pairs": 1,
                  "editorial": {"e": {"strata": ["single_account_random"]}},
                  "editorial_population_counts": {"single_account_random": 1}}
        validate_hidden_map(hidden, packet)
        for category in ["replaced_id", "overlap", "editorial_id", "population"]:
            changed = copy.deepcopy(hidden)
            if category == "replaced_id":
                changed["within_pairs"][0]["audit_id"] = "unrelated"
            elif category == "overlap":
                changed["cross_pairs"][0]["audit_id"] = "p"
            elif category == "editorial_id":
                changed["editorial"] = {"wrong": {"strata": ["single_account_random"]}}
            else:
                changed["pair_populations"]["exact"] = 0
            with self.assertRaises(ValueError):
                validate_hidden_map(changed, packet)

    def test_exact_ids_and_labels_required(self):
        packet = {"pair_packets": [{"audit_id": "p"}], "editorial_packets": [{"audit_id": "e"}]}
        valid = {"pairs": [{"audit_id": "p", "label": "SAME"}],
                 "editorial": [{"audit_id": "e", "label": "UNCERTAIN"}]}
        self.assertEqual(validate_pass(valid, packet), ({"p": "SAME"}, {"e": "UNCERTAIN"}))
        for invalid in [
                {"pairs": [], "editorial": valid["editorial"]},
                {"pairs": valid["pairs"]*2, "editorial": valid["editorial"]},
                {"pairs": [{"audit_id": "p", "label": "PASS"}], "editorial": valid["editorial"]}]:
            with self.assertRaises(ValueError):
                validate_pass(invalid, packet)

if __name__ == "__main__":
    unittest.main()
