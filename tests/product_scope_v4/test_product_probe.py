from copy import deepcopy
from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from labflybain import product_scope_v4 as scope

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("product_qualification_probe", ROOT/"experiments/LAB-001-market-loom/product_scope_v4/qualify.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
BOOK = probe.load(probe.BASE/"d069-product-casebook-v2/casebook.json")

class ProductProbeTests(unittest.TestCase):
    def test_entire_frozen_closed_book_and_identity_controls(self):
        self.assertEqual(probe.sha(probe.BASE/"d069-product-casebook-v2/casebook.json"), probe.BOOK_SHA)
        rows = {}
        for case in BOOK["cases"]:
            result, rows[case["case_id"]] = probe.evaluate_case(case)
            with self.subTest(case=case["case_id"]):
                self.assertEqual(result["closed_output_check"], "PASS", result)
        for group in BOOK["identity_groups"]:
            with self.subTest(group=group["group_id"]):
                self.assertEqual(probe.evaluate_identity(group, rows)["status"], "PASS")

    def test_blanket_abstention_and_extra_fact_both_fail(self):
        case = BOOK["cases"][0]
        self.assertEqual(probe.evaluate_case(case, lambda *a, **k: ())[0]["closed_output_check"], "FAIL")
        def extra(title, **kwargs):
            row, = scope.extract_product_direct(title, **kwargs)
            return row, replace(row, fact=replace(row.fact, fact_id="extra"))
        self.assertIn("EXTRA_FACT", {f["category"] for f in probe.evaluate_case(case, extra)[0]["failures"]})

    def test_adapter_only_passes_raw_fields_never_expected_or_ids(self):
        case = deepcopy(BOOK["cases"][0])
        case["case_id"] = "evaluation-only-secret"
        seen = []
        def spy(title, **kwargs):
            seen.append((title, kwargs))
            return scope.extract_product_direct(title, **kwargs)
        self.assertEqual(probe.evaluate_case(case, spy)[0]["closed_output_check"], "PASS")
        self.assertEqual(set(seen[0][1]), {"record_id", "observed_at_utc"})
        self.assertNotIn("evaluation-only-secret", str(seen))
        self.assertNotIn("permitted_facts", str(seen))

    def test_evaluator_catches_extra_fields_span_direction_and_phase(self):
        case = BOOK["cases"][0]
        def bad(title, **kwargs):
            row, = scope.extract_product_direct(title, **kwargs)
            return (replace(row, fact=replace(row.fact, instrument="guessed", direction=1)),)
        self.assertEqual(probe.evaluate_case(case, bad)[0]["closed_output_check"], "FAIL")
        def context(title, **kwargs):
            row, = scope.extract_product_direct(title, **kwargs)
            return (replace(row, fact=replace(row.fact, catalyst_spans=("invented",))),)
        self.assertIn("UNLISTED_ASSERTED_FIELD", {f["category"] for f in probe.evaluate_case(case, context)[0]["failures"]})
        def malformed(title, **kwargs):
            row, = scope.extract_product_direct(title, **kwargs)
            binding = dict(row.fact.bindings)
            binding["object"] = replace(binding["object"], start=0)
            return (replace(row, fact=replace(row.fact, bindings=binding)),)
        self.assertIn("NONLITERAL_BINDING", {f["category"] for f in probe.evaluate_case(case, malformed)[0]["failures"]})
        def invented(title, **kwargs):
            row, = scope.extract_product_direct(title, **kwargs)
            return (replace(row, phase="GENERAL_AVAILABILITY", identity_status="SUPPORTED_EVENT_SIGNATURE"),)
        self.assertEqual(probe.evaluate_case(case, invented)[0]["closed_output_check"], "FAIL")

    def test_merge_positive_needs_typed_link_and_both_versions(self):
        group = BOOK["identity_groups"][0]
        cases = {case["case_id"]: case for case in BOOK["cases"]}
        rows = {key: probe.evaluate_case(cases[key])[1] for key in group["case_ids"]}
        self.assertEqual(probe.evaluate_identity(group, rows)["status"], "PASS")
        with patch.object(scope, "product_event_link", return_value=None):
            self.assertEqual(probe.evaluate_identity(group, rows)["status"], "FAIL")
        rows[group["case_ids"][1]] = ()
        self.assertEqual(probe.evaluate_identity(group, rows)["status"], "FAIL")

    def test_immutable_workforce_guard_is_enforced_without_source_mutation(self):
        before = probe.protected_workforce()
        self.assertEqual(len(before), 10)
        with patch.object(probe, "sha", return_value="changed"):
            with self.assertRaisesRegex(ValueError, "workforce_bundle_changed"):
                probe.protected_workforce()
        self.assertEqual(probe.protected_workforce(), before)

    def test_artifact_collision_aborts_before_extracting_or_writing(self):
        with patch.object(scope, "extract_product_direct") as extractor:
            with self.assertRaises(FileExistsError):
                probe.run("d069-product-diagnostic3")
            extractor.assert_not_called()
