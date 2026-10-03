from __future__ import annotations
from copy import deepcopy
from dataclasses import replace
import importlib.util
from pathlib import Path
import unittest
from labflybain import workforce_scope_v4 as scope

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("test_workforce_probe",ROOT/"experiments/LAB-001-market-loom/workforce_scope_probe_v4.py")
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

def case():
    return {"case_id":"evaluation-only-label","raw":{"title":"Acme lays off 300 workers",
            "record_id":"raw-independent-id","observed_at_utc":"2024-12-01T12:00:00Z"},
            "extractor_config":{"actors":[],"actor_aliases":{}},"families":["unit-evaluation"],
            "permitted_facts":[{"fact_class":"WORKFORCE","subject":"Acme","predicate":"lays off",
            "metric":"workers","object_text":"workers","direction":-1,"period":None,
            "instrument":None,"market_session":None,"quantities":[{"text":"300","normalized_magnitude":"300",
            "unit":"COUNT","measured_variable":"workers","role":"ABSOLUTE_CHANGE",
            "literal_span":{"start":14,"end":17,"text":"300"},
            "normalization_rule":"decimal_grouping_and_literal_scale_v1","unit_rule":"bound_workforce_count",
            "comparison_operator":"EQ","qualifier_span":None,"denominator_span":None,
            "clause_span":{"start":0,"end":25,"text":"Acme lays off 300 workers"}}]}],
            "permitted_scope_fields":[{"scope_id":scope.SCOPE_ID,"action_phase":"HEADLINE_ASSERTED_REDUCTION",
                                      "identity_status":"UNKNOWN_OCCURRENCE","occurrence_span":None}],
            "required_abstentions":[{"kind":"NO_UNLISTED_FACTS_OR_QUANTITIES"}]}

class WorkforceProbeTests(unittest.TestCase):
    def test_adapter_passes_raw_fields_only_never_case_ids_or_labels(self):
        seen=[]
        def spy(title,**kwargs):
            seen.append((title,kwargs));return scope.extract_workforce_direct(title,**kwargs)
        result,actual=probe.evaluate_case(case(),spy)
        self.assertEqual(result["closed_output_check"],"PASS")
        self.assertEqual(len(actual),1)
        self.assertEqual(set(seen[0][1]),{"record_id","observed_at_utc"})
        self.assertNotIn("evaluation-only-label",str(seen))
        self.assertNotIn("permitted_facts",str(seen))

    def test_blanket_abstention_cannot_pass_positive_control(self):
        result,_=probe.evaluate_case(case(),lambda *args,**kwargs:())
        self.assertEqual(result["closed_output_check"],"FAIL")
        self.assertIn("MISSING_PERMITTED_FACT",{f["category"] for f in result["failures"]})

    def test_extra_fact_and_scope_field_errors_are_detected(self):
        def extra(title,**kwargs):
            row,=scope.extract_workforce_direct(title,**kwargs)
            return row,replace(row,fact=replace(row.fact,fact_id="extra",subject="Contoso"))
        result,_=probe.evaluate_case(case(),extra)
        self.assertIn("EXTRA_FACT",{f["category"] for f in result["failures"]})
        def bad_scope(title,**kwargs):
            row,=scope.extract_workforce_direct(title,**kwargs)
            return (replace(row,identity_status="SUPPORTED_EVENT_SIGNATURE"),)
        result,_=probe.evaluate_case(case(),bad_scope)
        self.assertIn("SCOPE_FIELD_MISMATCH",{f["category"] for f in result["failures"]})

    def test_wrong_identity_attribute_not_hidden_by_matching_text(self):
        def bad(title,**kwargs):
            row,=scope.extract_workforce_direct(title,**kwargs)
            return (replace(row,identity_attributes={**row.identity_attributes,"quantity":"999"}),)
        result,_=probe.evaluate_case(case(),bad)
        self.assertIn("IDENTITY_ATTRIBUTE_MISMATCH",{f["category"] for f in result["failures"]})

    def test_actor_alias_configuration_is_not_an_extractor_input(self):
        changed=deepcopy(case());changed["extractor_config"]["actors"]=["Acme"]
        with self.assertRaisesRegex(ValueError,"no_actor_alias_config"):
            probe.evaluate_case(changed)

    def test_positive_merge_cannot_pass_with_absent_fact_or_link(self):
        group={"group_id":"test","case_ids":["a","b"],"expected":"MERGE_VERSIONS"}
        self.assertEqual(probe.evaluate_identity(group,{"a":(),"b":()})["status"],"FAIL")
        a=scope.extract_workforce_direct("Acme cuts 300 jobs",record_id="a",observed_at_utc="2024-12-01T00:00:00Z")
        b=scope.extract_workforce_direct("Acme cuts 300 jobs",record_id="b",observed_at_utc="2024-12-01T00:00:00Z")
        self.assertEqual(probe.evaluate_identity(group,{"a":a,"b":b})["status"],"FAIL")

if __name__=="__main__":unittest.main()
