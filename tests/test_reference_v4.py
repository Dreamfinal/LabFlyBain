import copy
import json
import unittest

from labflybain.reference_v4 import numbered_proposals, reference_pages, validate_reference, validate_match


class ReferenceV4Tests(unittest.TestCase):
    def setUp(self):
        self.records = [{"record_id": "a"*64, "observed_at_utc": "2024-01-26T16:15:00Z"}]
        self.story = {"description": "Synthetic development", "entities": ["Synthetic"],
                      "relation": "Synthetic relation", "earliest_observable_utc": "2024-01-26T16:15:00Z",
                      "supporting_record_ids": ["a"*64], "last_support_utc": "2024-01-26T16:15:00Z",
                      "importance": "INVESTIGATE", "evidence_rationale": "Observed synthetic title"}
        self.review = {"stories": [self.story], "review_notes": "", "private_state": "{}"}

    def validate(self, value, **kw):
        return validate_reference(json.dumps(value), self.records, "2024-01-26T16:00:00Z", "2024-01-27T00:00:00Z", **kw)

    def test_real_prefix_and_empty_review(self):
        self.validate(self.review)
        self.validate({**self.review, "stories": []})

    def test_unknown_support_and_impossible_date_fail(self):
        for key, value in [("supporting_record_ids", ["b"*64]), ("earliest_observable_utc", "2024-02-30T16:15:00Z"),
                           ("last_support_utc", "2024-01-26T16:30:00Z")]:
            broken = copy.deepcopy(self.review)
            broken["stories"][0][key] = value
            with self.assertRaises(ValueError):
                self.validate(broken)

    def test_backdated_or_unscored_story_fails(self):
        broken = copy.deepcopy(self.review)
        broken["stories"][0]["earliest_observable_utc"] = "2024-01-26T16:00:00Z"
        with self.assertRaises(ValueError):
            self.validate(broken)

    def test_duplicate_ids_and_multibyte_state_fail(self):
        broken = copy.deepcopy(self.review)
        broken["stories"][0]["supporting_record_ids"] *= 2
        with self.assertRaises(ValueError):
            self.validate(broken)
        with self.assertRaises(ValueError):
            self.validate({**self.review, "private_state": json.dumps("ก"*2100, ensure_ascii=False)})

    def test_adjudication_must_cover_every_proposal_and_final_story(self):
        proposals = numbered_proposals(self.review, "A")+numbered_proposals(self.review, "B")
        output = {"stories": [{**self.story, "gold_id": "g1"}], "review_notes": "", "private_state": "{}",
                  "adjudication_log": [{"proposal_id": p["proposal_id"], "decision": "merge",
                                        "final_gold_ids": ["g1"], "reason": "Same supported development"} for p in proposals]}
        self.validate(output, adjudication=True, proposals=proposals)
        output["adjudication_log"].pop()
        with self.assertRaises(ValueError):
            self.validate(output, adjudication=True, proposals=proposals)

    def test_page_boundaries_are_causal_and_include_empty_ticks(self):
        ticks = [{"tick_id": i, "records": ([] if i % 2 else [{"title": "x"*1000}])} for i in range(10)]
        pages = reference_pages(ticks, "2024-01-26T16:00:00Z", "2024-01-27T00:00:00Z", limit=14000)
        self.assertGreater(len(pages), 1)
        self.assertEqual([tick for page in pages for tick in page], ticks)

    def test_future_reference_record_fails_even_when_uncited(self):
        self.records.append({"record_id": "b"*64, "observed_at_utc": "2024-01-28T00:00:00Z"})
        with self.assertRaises(ValueError):
            self.validate(self.review)

    def test_matching_requires_exact_pair_coverage_and_causal_alias_support(self):
        pair = {"candidate_pair_id": "p1", "prediction_at_utc": "2024-01-26T16:15:00Z", "raw_records": self.records}
        item = {"candidate_pair_id": "p1", "R": .5, "alias_map": [],
                "rationale": "Cited relation", "supporting_record_ids": ["a"*64]}
        output = {"pairs": [item]}
        validate_match(json.dumps(output), [pair])
        for broken in [{"pairs": []}, {"pairs": [item, item]},
                       {"pairs": [{**item, "alias_map": [{"from": "A", "to": "B", "supporting_record_ids": ["b"*64]}]}]}]:
            with self.assertRaises(ValueError):
                validate_match(json.dumps(broken), [pair])
        future = {**pair, "raw_records": self.records+[{"record_id": "b"*64, "observed_at_utc": "2024-01-26T16:30:00Z"}]}
        with self.assertRaises(ValueError):
            validate_match(json.dumps(output), [future])


if __name__ == "__main__":
    unittest.main()
