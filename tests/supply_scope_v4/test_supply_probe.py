from copy import deepcopy
import importlib.util
from pathlib import Path
import tempfile
import unittest

PATH=Path(__file__).resolve().parents[2]/"experiments/LAB-001-market-loom/supply_scope_v4/qualify.py"
spec=importlib.util.spec_from_file_location("supply_qualification_probe",PATH)
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

class SupplyProbeTests(unittest.TestCase):
    def test_frozen_casebook_closes_all_fields_and_detects_false_extra_output(self):
        book=probe.load(probe.BASE/"d070-supply-casebook-v1/casebook.json")
        positive=next(c for c in book["cases"] if c["permitted_facts"])
        self.assertEqual(probe.evaluate_case(positive)[0]["status"],"PASS")
        forged=deepcopy(positive);forged["permitted_facts"][0]["subject"]="North"
        self.assertEqual(probe.evaluate_case(forged)[0]["status"],"FAIL")
        negative=next(c for c in book["cases"] if not c["permitted_facts"])
        rows=probe.evaluate_case(positive)[1]
        self.assertEqual(probe.evaluate_case(negative,lambda *args,**kwargs:rows)[0]["status"],"FAIL")
    def test_extractor_adapter_receives_only_raw_title_id_observation(self):
        case=probe.load(probe.BASE/"d070-supply-casebook-v1/casebook.json")["cases"][0]
        calls=[]
        def capture(title,**kwargs):calls.append((title,kwargs));return ()
        probe.evaluate_case(case,capture)
        self.assertEqual(calls,[(case["raw"]["title"],{"record_id":case["raw"]["record_id"],"observed_at_utc":case["raw"]["observed_at_utc"]})])
    def test_artifact_name_and_exclusive_save_prevent_overwrite(self):
        with self.assertRaises(ValueError):probe.run("../old")
        with self.assertRaises(FileExistsError):probe.run("d070-supply-diagnostic1")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"result.json";probe.save(p,{"old":True})
            with self.assertRaises(FileExistsError):probe.save(p,{"new":True})
            self.assertEqual(probe.load(p),{"old":True})
    def test_matrix_read_attempt_is_blocked(self):
        with self.assertRaises(RuntimeError):probe.audit("open",("X:/news-matrix-v11/runtime-prior.json","r",0))
        probe.BLOCKED.clear()
