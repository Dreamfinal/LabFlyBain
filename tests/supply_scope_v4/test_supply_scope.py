from copy import deepcopy
from dataclasses import replace
import hashlib
from pathlib import Path
import unittest
from unittest.mock import patch
from labflybain import supply_scope_v4 as scope

def extract(title="Acme restricts Contoso M7 aircraft production",rid="raw1",time="2024-01-26T23:00:00Z"):
    return scope.extract_supply_direct(title,record_id=rid,observed_at_utc=time)
def known(action="restricts"):
    return f"Acme {action} Contoso M7 aircraft production in region Europe on 2024-01-25 constraint episode 1"
def policy():
    return {"policy_version":"supply-scope-policy-v1","semantic_consumer_enabled":False,
            "allowed_scopes":[{"scope_id":scope.SCOPE_ID,"class":"SUPPLY_CAPACITY","extractor_version":scope.EXTRACTOR_VERSION,"status":"SUPPORTED"}],
            "source_sha256":{n:hashlib.sha256((scope.ROOT/n).read_bytes()).hexdigest() for n in [scope.SELF_PATH,scope.FOUNDATION_PATH]}}

class SupplyScopeTests(unittest.TestCase):
    def test_restriction_does_not_assert_quantitative_decline_but_halt_binds_production(self):
        for verb in ["restricts","limits","freezes","halts","suspends"]:
            with self.subTest(verb=verb):
                row,=extract(f"Acme {verb} Contoso M7 aircraft production")
                self.assertEqual(row.fact.direction,-1 if verb in ["halts","suspends"] else 0)
                self.assertEqual(row.fact.bindings["metric"].text,"production")
                self.assertEqual(row.fact.quantities,())
                self.assertEqual(row.fact.quantity_evidence,())
                self.assertIsNone(row.fact.temporal_phase)
                self.assertIsNone(row.fact.market_session)
    def test_navigation_is_opaque_and_spans_do_not_swallow_context_or_punctuation(self):
        for apostrophe in ["'","’","â€™"]:
            title=f"Acme restricts Contoso M7 aircraft production, Here{apostrophe}s How it Impacts Customers"
            row,=extract(title)
            self.assertEqual(row.fact.span_end,title.index(","))
            self.assertEqual(row.fact.object_text,"Contoso M7 aircraft production")
            self.assertFalse(row.fact.context_annotations)
            self.assertFalse(row.fact.catalyst_spans)
            for binding in row.fact.bindings.values():
                self.assertEqual(title[binding.start:binding.end],binding.text)
                self.assertLessEqual(binding.end,title.index(","))
        self.assertFalse(extract("Acme restricts Contoso M7 aircraft production, Here's How North restricts capacity"))
    def test_typed_identity_preserves_versions_and_separates_discriminators(self):
        left,=extract(known())
        right,=extract(known("limits"),"raw2")
        link=scope.supply_event_link(left,right)
        self.assertIsNotNone(link)
        self.assertEqual(link.literal_evidence,(left.fact.bindings,right.fact.bindings))
        for before,after in [("Acme","North"),("Contoso","Fabrikam"),("M7","M8"),("aircraft","vehicle"),
                             ("Europe","Asia"),("2024-01-25","2024-01-24"),("episode 1","episode 2"),("restricts","halts")]:
            with self.subTest(after=after):
                other,=extract(known().replace(before,after),"raw3")
                self.assertIsNone(scope.supply_event_link(left,other))
                self.assertNotEqual(left.fact.event_identity,other.fact.event_identity)
    def test_unknown_occurrence_never_merges_by_observation_day(self):
        left,=extract();right,=extract(rid="raw2")
        self.assertEqual(left.identity_status,"UNKNOWN_EPISODE")
        self.assertIsNone(left.fact.period)
        self.assertIsNone(scope.supply_event_link(left,right))
        self.assertNotEqual(left.fact.event_identity,right.fact.event_identity)
    def test_corrupted_provenance_or_scope_does_not_create_identity_link(self):
        left,=extract(known());right,=extract(known("limits"),"raw2")
        for corrupt in [replace(right,scope_id="UNKNOWN"),replace(right,fact=replace(right.fact,subject="North")),
                        replace(right,identity_attributes={**right.identity_attributes,"geography":"asia"})]:
            self.assertIsNone(scope.supply_event_link(left,corrupt))
        self.assertIsNone(scope.supply_event_link(left,left))
    def test_negative_predicates_and_other_clause_amounts_cannot_be_borrowed(self):
        for title in ["Acme might restrict Contoso M7 aircraft production","Acme cuts 2,000 jobs",
                      "After Acme restricts Contoso M7 aircraft production","Acme restricts Contoso M7 aircraft production by 5%",
                      "Acme restricts Contoso 2024 aircraft production","Acme restricts Contoso M7 aircraft production; demand rises",
                      "Acme restricts Contoso M7 aircraft production in Europe","Acme restricts Contoso M7 aircraft production, if demand falls"]:
            with self.subTest(title=title):self.assertFalse(extract(title))
    def test_invalid_naive_future_dates_fail_closed_and_offset_date_is_utc(self):
        self.assertFalse(extract(time="invalid"))
        self.assertFalse(extract(time="2024-01-26T23:00:00"))
        self.assertFalse(extract(known().replace("2024-01-25","2025-01-25")))
        self.assertFalse(extract(known().replace("2024-01-25","2024-02-30")))
        row,=extract(known(),time="2024-01-26T00:00:00+14:00")
        self.assertEqual(row.fact.availability_day,"2024-01-25")
        self.assertFalse(extract(known().replace("2024-01-25","2024-01-26"),time="2024-01-26T00:00:00+14:00"))
    def test_only_exact_supported_policy_and_actual_byte_hashes_can_allow(self):
        base=policy()
        self.assertTrue(scope._policy_supported(base))
        with patch.object(scope,"_load_policy",return_value=base):
            self.assertEqual(scope.extract_qualified_supply("Acme restricts Contoso M7 aircraft production",record_id="raw1",observed_at_utc="2024-01-26T23:00:00Z"),extract())
        changes=[]
        for key,value in [("status","PARTIAL"),("status","UNSUPPORTED"),("scope_id","UNKNOWN"),("extractor_version","future")]:
            p=deepcopy(base);p["allowed_scopes"][0][key]=value;changes.append(p)
        for field in [scope.SELF_PATH,scope.FOUNDATION_PATH]:
            p=deepcopy(base);p["source_sha256"][field]="0"*64;changes.append(p)
        p=deepcopy(base);p["semantic_consumer_enabled"]=True;changes.append(p)
        p=deepcopy(base);p["allowed_scopes"].append(dict(p["allowed_scopes"][0]));changes.append(p)
        for p in [None,{},[],*changes]:
            with self.subTest(policy=p),patch.object(scope,"_load_policy",return_value=p),patch.object(scope,"extract_supply_direct") as fallback:
                self.assertFalse(scope.extract_qualified_supply("Acme restricts Contoso M7 aircraft production",record_id="raw1",observed_at_utc="2024-01-26T23:00:00Z"))
                fallback.assert_not_called()
    def test_policy_load_missing_or_invalid_json_abstains(self):
        for error in [OSError("missing"),ValueError("bad JSON")]:
            with patch.object(Path,"read_text",side_effect=error):self.assertEqual(scope._load_policy(),{})
