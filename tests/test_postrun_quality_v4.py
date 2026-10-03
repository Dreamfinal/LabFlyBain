from __future__ import annotations
import importlib.util
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

BASE = Path(__file__).parents[1] / "experiments/LAB-001-market-loom"
def module(name):
    spec=importlib.util.spec_from_file_location(name,BASE/f"{name}.py")
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result
quality=module("quality_probe_v4")
regression=module("postrun_regression_v4")
audited=module("audited_angle_probe_v4")

def card(ident, headlines):
    return {"discovery_id":ident,"entities":["Acme"],"confidence":.8,
        "angle":"question","writer_question":"specific question","why_newsworthy":"decision",
        "evidence_record_ids":[str(i) for i in range(len(headlines))],
        "evidence_groups":[{"summary":t} for t in headlines],
        "signal_basis":"family=decision;bridges=actor:Acme;edge_score=0.8;events=2;roles=product,availability;"}

class PostrunQualityV4Tests(unittest.TestCase):
    def test_audit_open_flags_support_windows_bytecode_writes(self):
        self.assertTrue(audited.is_read_open(None,os.O_RDONLY))
        self.assertTrue(audited.is_read_open(None,os.O_RDWR))
        self.assertFalse(audited.is_read_open(None,os.O_WRONLY|os.O_CREAT))
        self.assertTrue(audited.is_read_open("r",os.O_RDONLY))
        self.assertFalse(audited.is_read_open("w",os.O_WRONLY))

    def test_shared_signature_retains_each_players_actual_card(self):
        previous=quality.arena
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/"artifacts/code-fly-expansion-v4"
            for player in ["code","fly"]:
                trial=root/player
                trial.mkdir(parents=True)
                (trial/"summary.json").write_text(json.dumps({"player":player,"raw_records":686,
                    "full_feed_completed":True,"matrix_runtime_input":False,"feed_sha256":"same",
                    "candidate_angles_emitted_unique":1}))
                (trial/"discovery-index.json").write_text(json.dumps([card(player,[player+" fact","other fact"])]))
            quality.arena=SimpleNamespace(WORKSPACE=Path(directory),save=previous.save)
            try:
                summary=quality.replay("code","fly","sample",1)
                sample=json.loads((root/"sample/sample.json").read_text())
                self.assertEqual(summary["shared_representatives"],1)
                self.assertEqual(sample[0]["cards"]["code"]["discovery_id"],"code")
                self.assertEqual(sample[0]["cards"]["fly"]["discovery_id"],"fly")
                before=(root/"sample/sample.json").read_bytes()
                with self.assertRaisesRegex(ValueError,"exists_choose_fresh_name"):
                    quality.replay("code","fly","sample",1)
                self.assertEqual((root/"sample/sample.json").read_bytes(),before)
            finally:
                quality.arena=previous

    def test_sample_size_must_be_positive_integer(self):
        for size in [0,-1,True,1.5]:
            with self.assertRaisesRegex(ValueError,"sample_size_invalid"):
                quality.replay("unused","unused","new",size)

    def test_anchor_union_across_unrelated_cards_is_not_relation_recovery(self):
        cards=[card("a",["First fact","unrelated"]),card("b",["Second fact","other"])]
        reference=card("ref",["First fact","Second fact"])
        rounds=[{"input":{"records":[{"title":"First fact","record_id":"1"},{"title":"Second fact","record_id":"2"}]}}]
        result=regression.analyze(cards,[{"record_id":"1"},{"record_id":"2"}],[],[reference],rounds)
        self.assertEqual(result["same_card_anchor_sets_recovered"],0)
        self.assertEqual(result["all_anchors_cited_anywhere"],1)
        self.assertEqual(result["rows"][0]["category"],"relation_candidate_absent")

    def test_pending_candidate_is_not_attributed_to_diversity_suppression(self):
        reference=card("ref",["First fact","Second fact"])
        rounds=[{"input":{"records":[{"title":"First fact","record_id":"1"},{"title":"Second fact","record_id":"2"}]}}]
        candidate={"event_record_ids":["1","2"],"discovery_id":"pending","pending_at_end":True}
        result=regression.analyze([],[{"record_id":"1"},{"record_id":"2"}],[candidate],[reference],rounds)
        self.assertEqual(result["rows"][0]["category"],"ranking_threshold_or_delivery_pending")

if __name__=="__main__":
    unittest.main()
