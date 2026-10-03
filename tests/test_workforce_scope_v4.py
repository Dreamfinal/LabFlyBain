from __future__ import annotations
from copy import deepcopy
from dataclasses import replace
import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch
from labflybain import workforce_scope_v4 as scope

ROOT = Path(__file__).resolve().parents[1]
TIME = "2024-12-01T12:00:00Z"

def rows(title, record="raw-a", time=TIME):
    return scope.extract_workforce_direct(title, record_id=record, observed_at_utc=time)

def policy():
    return {"policy_version":"workforce-scope-policy-v1",
            "allowed_scopes":[{"scope_id":scope.SCOPE_ID,"class":"WORKFORCE","status":"SUPPORTED",
                               "extractor_version":scope.EXTRACTOR_VERSION}],
            "source_sha256":{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in
                             ["src/labflybain/atomic_facts_v4.py","src/labflybain/workforce_scope_v4.py"]}}

def qualified(title):
    return scope.extract_qualified_workforce(title, record_id="raw-a", observed_at_utc=TIME)

class WorkforceScopeTests(unittest.TestCase):
    def test_finite_action_families_keep_local_quantity_and_literal_fields(self):
        for title, action, obj, unit, amount in [
            ("Acme lays off 300 workers","lays off","workers","COUNT","300"),
            ("Acme laid off 300 employees","laid off","employees","COUNT","300"),
            ("Acme cuts 2,024 jobs","cuts","jobs","COUNT","2024"),
            ("Acme eliminates 300 positions","eliminates","positions","COUNT","300"),
            ("Acme reduces workforce by 5.5%","reduces","workforce","PERCENT","5.5"),
        ]:
            row, = rows(title); fact = row.fact; q, = fact.quantity_evidence
            self.assertEqual((fact.subject,fact.predicate,fact.object_text),("Acme",action,obj))
            self.assertEqual((q.unit,q.normalized_magnitude),(unit,amount))
            self.assertEqual(q.source_record_id,fact.record_id)
            self.assertEqual(q.fact_id,fact.fact_id)
            self.assertEqual(q.measured_variable,fact.bindings["object"])
            self.assertEqual(q.direction_predicate,fact.bindings["predicate"])
            for span in [*fact.bindings.values(),q.literal_span,q.clause_span]:
                self.assertEqual(title[span.start:span.end],span.text)
            self.assertEqual(row.action_phase,"HEADLINE_ASSERTED_REDUCTION")
            self.assertIsNone(fact.market_session)

    def test_period_round_digits_cannot_become_workforce_amount(self):
        title = "Acme cuts 2,000 jobs in Q1 2024 restructuring round 7"
        row, = rows(title); q, = row.fact.quantity_evidence
        self.assertEqual(row.fact.quantities,("2,000",))
        self.assertEqual(q.normalized_magnitude,"2000")
        self.assertEqual(row.fact.period,"Q1 2024")
        self.assertEqual(row.occurrence_span.text,"restructuring round 7")
        self.assertEqual(row.identity_status,"SUPPORTED_EVENT_SIGNATURE")

    def test_initial_clause_only_no_cross_actor_quantity_or_period(self):
        title = "Daily AM: Acme cuts 300 jobs, Contoso cuts 500 jobs in Q3 2024"
        row, = rows(title)
        self.assertEqual(row.fact.evidence_span,"cuts 300 jobs")
        self.assertEqual(row.fact.quantities,("300",))
        self.assertIsNone(row.fact.period)
        self.assertEqual(row.fact.quantity_evidence[0].clause_span.text,"Acme cuts 300 jobs")
        self.assertEqual(rows("Acme cuts jobs, Contoso cuts 500 jobs"),())

    def test_invalid_header_is_not_discarded_or_truncated(self):
        for title in ["Acme cuts 300 jobs: Contoso cuts 500 jobs",
                      "Acme says: Contoso cuts 300 jobs",
                      "Rumor brief: Acme cuts 300 jobs",
                      "Forecast AM: Acme cuts 300 jobs",
                      "Acme 2024 AM: Contoso cuts 300 jobs"]:
            self.assertEqual(rows(title),(),title)

    def test_modifying_tails_are_not_swallowed_as_independent_news(self):
        for tail in ["if costs rise","as a rumor","reportedly","according to analysts","in 2030",
                     "but only if demand falls","No actual layoffs occurred","The layoffs are a forecast",
                     "This is hypothetical","Acme only plans these layoffs"]:
            self.assertEqual(rows("Acme cuts 300 jobs, "+tail),(),tail)
        row,=rows("Acme cuts 300 jobs, Contoso plans to cut 500 jobs")
        self.assertEqual(row.fact.subject,"Acme")
        self.assertEqual(row.fact.quantities,("300",))

    def test_unlisted_dash_and_epistemic_editorial_headers_abstain(self):
        for dash in [" — "," – "]:
            self.assertEqual(rows("Acme cuts 300 jobs"+dash+"Contoso cuts 500 jobs"),())
        for header in ["Forecast AM","Expected AM","Projected brief","Anticipated roundup",
                       "Prediction digest","Future edition","Estimated update"]:
            self.assertEqual(rows(header+": Acme cuts 300 jobs"),())
        self.assertEqual(len(rows("Daily AM: Acme cuts 300 jobs")),1)
        self.assertEqual(rows("Daily AM: Acme cuts300jobs"),())

    def test_future_question_conditional_negation_and_sentiment_abstain(self):
        for title in ["Acme to eliminate 2,000 positions","Acme plans to cut 300 jobs",
                      "If Acme cuts 300 jobs, revenue may rise","Will Acme cut 300 jobs?",
                      "Acme never cuts 300 jobs","Acme good news for workforce",
                      "Acme cuts 300 jobs tomorrow","Acme cuts 300 jobs in Q1 2030"]:
            self.assertEqual(rows(title),(),title)

    def test_ambiguous_or_unqualified_subject_cannot_be_last_company(self):
        for title in ["Acme and Contoso cuts 300 jobs","Acme & Contoso cuts 300 jobs",
                      "Acme/Contoso cuts 300 jobs","Acme subsidiary cuts 300 jobs",
                      "Acme supplier cuts 300 jobs","Acme cuts 300 jobs and Contoso cuts 400 jobs",
                      "Jobs Fund workforce index rises 5%","Acme's rival cuts 300 jobs"]:
            self.assertEqual(rows(title),(),title)

    def test_literal_proper_actor_requires_no_company_whitelist(self):
        for title in ["Zeta Labs cuts 300 jobs","Jobs Fund cuts 300 jobs","REI lays off over 300 people"]:
            self.assertEqual(len(rows(title)),1,title)

    def test_quantity_ambiguity_bounds_and_unsupported_formats_fail_closed(self):
        for title in ["Acme cuts 2024 jobs","Acme cuts 2,00 jobs",
                      "Acme cuts $300 jobs","Acme cuts 300 and 400 jobs",
                      "Acme reduces workforce by 0%","Acme reduces workforce by 101%",
                      "Acme cuts about 300 jobs"]:
            self.assertEqual(rows(title),(),title)
        q = rows("Acme lays off more than 300 workers")[0].fact.quantity_evidence[0]
        self.assertEqual((q.comparison_operator,q.qualifier_span.text),("GT","more than"))

    def test_future_period_checks_require_valid_timezone_evidence(self):
        for time in ["2024-01-01T12:00:00","invalid"]:
            self.assertEqual(rows("Acme cuts 300 jobs in Q1 2024",time=time),())
        self.assertEqual(rows("Acme cuts 300 jobs in Q3 2024",time="2024-01-01T12:00:00Z"),())

    def test_unknown_occurrence_is_record_local_without_definitive_link(self):
        for title in ["Acme cuts 300 jobs","Acme cuts 300 jobs in Q1 2024"]:
            a, = rows(title,"a"); b, = rows(title,"b")
            self.assertNotEqual(a.fact.event_identity,b.fact.event_identity)
            self.assertIsNone(scope.workforce_event_link(a,b))
            self.assertEqual(a.identity_status,"UNKNOWN_OCCURRENCE")

    def test_evidenced_rewrite_retains_both_literal_fact_versions(self):
        a, = rows("Acme cuts 2,000 jobs in Q1 2024 restructuring round 1","a")
        b, = rows("Acme eliminates 2,000 positions in Q1 2024 restructuring round 1","b")
        link = scope.workforce_event_link(a,b)
        self.assertEqual(a.fact.event_identity,b.fact.event_identity)
        self.assertEqual(set(link.source_record_ids),{"a","b"})
        self.assertEqual(set(link.source_fact_ids),{a.fact.fact_id,b.fact.fact_id})
        self.assertEqual(link.link_kind,"SUPPORTED_EVENT_SIGNATURE")
        self.assertEqual(link.evidence_by_fact[a.fact.fact_id]["workforce_object"].text,"jobs")
        self.assertEqual(link.evidence_by_fact[b.fact.fact_id]["workforce_object"].text,"positions")
        self.assertIn("period",link.evidence_by_fact[a.fact.fact_id])
        self.assertIsNone(scope.workforce_event_link(a,a))

    def test_near_miss_identity_separations(self):
        a, = rows("Acme cuts 2,000 jobs in Q1 2024 restructuring round 1","a")
        for title in ["Acme cuts 3,000 jobs in Q1 2024 restructuring round 1",
                      "Acme cuts 2,000 jobs in Q3 2024 restructuring round 1",
                      "Acme North cuts 2,000 jobs in Q1 2024 restructuring round 1",
                      "Acme cuts 2,000 jobs in Q1 2024 restructuring round 2",
                      "Acme cuts over 2,000 jobs in Q1 2024 restructuring round 1"]:
            b, = rows(title,"b")
            self.assertNotEqual(a.fact.event_identity,b.fact.event_identity)
            self.assertIsNone(scope.workforce_event_link(a,b),title)

    def test_identity_link_rejects_unknown_scope_and_version(self):
        a, = rows("Acme cuts 300 jobs in Q1 2024 restructuring round 1","a")
        b, = rows("Acme eliminates 300 positions in Q1 2024 restructuring round 1","b")
        for bad in [replace(b,scope_id="UNKNOWN"),replace(b,extractor_version="future"),
                    replace(b,identity_status="PARTIAL")]:
            self.assertIsNone(scope.workforce_event_link(a,bad))

    def test_allowlist_pins_exact_scope_version_and_all_dependencies(self):
        approved = policy()
        self.assertTrue(scope._policy_supported(approved))
        with patch.object(scope,"_load_policy",return_value=approved):
            self.assertEqual(len(qualified("Acme cuts 300 jobs")),1)
            self.assertEqual(qualified("Acme revenue rises 5%"),())
            self.assertEqual(qualified("Acme plans to cut 300 jobs"),())

    def test_partial_unknown_and_extra_scope_cannot_enter_qualified_api(self):
        variants = [{},None,{"allowed_scopes":[]}]
        for key,value in [("status","PARTIAL"),("status","UNSUPPORTED"),("class","MARKET_REACTION"),
                          ("scope_id","UNKNOWN"),("extractor_version","next-version")]:
            bad = policy();bad["allowed_scopes"][0][key]=value;variants.append(bad)
        extra = policy();extra["allowed_scopes"].append(deepcopy(extra["allowed_scopes"][0]));variants.append(extra)
        for bad in variants:
            with patch.object(scope,"_load_policy",return_value=bad):
                self.assertEqual(qualified("Acme cuts 300 jobs"),(),bad)

    def test_missing_changed_or_extra_dependency_hash_fails_closed(self):
        for mutation in ["missing","changed","extra"]:
            bad=policy()
            if mutation=="missing":bad["source_sha256"].pop("src/labflybain/atomic_facts_v4.py")
            if mutation=="changed":bad["source_sha256"]["src/labflybain/workforce_scope_v4.py"]="0"*64
            if mutation=="extra":bad["source_sha256"]["elsewhere.py"]="0"*64
            with patch.object(scope,"_load_policy",return_value=bad):
                self.assertEqual(qualified("Acme cuts 300 jobs"),())
        with patch.object(scope,"_load_policy",return_value=policy()),patch.object(Path,"read_bytes",side_effect=OSError):
            self.assertEqual(qualified("Acme cuts 300 jobs"),())

    def test_missing_or_malformed_policy_fails_closed(self):
        with patch.object(Path,"read_text",side_effect=OSError):
            self.assertEqual(scope._load_policy(),{})
            self.assertEqual(qualified("Acme cuts 300 jobs"),())
        with patch.object(Path,"read_text",return_value="{broken"):
            self.assertEqual(qualified("Acme cuts 300 jobs"),())

if __name__ == "__main__":unittest.main()
