from __future__ import annotations
from dataclasses import replace
from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest
from labflybain.atomic_facts_v4 import extract_atomic_facts

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('test_casebook_probe',ROOT/'experiments/LAB-001-market-loom/atomic_casebook_probe_v4.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

def case():
    return {'case_id':'evaluation-only-id','raw':{'title':'Acme revenue falls 5%',
            'record_id':'raw-independent-record','observed_at_utc':'2024-01-01T12:00:00Z'},
            'extractor_config':{'actors':['Acme'],'actor_aliases':{}},'families':['test'],
            'permitted_facts':[{'fact_class':'DISCLOSURE','subject':'Acme','predicate':'falls',
                               'metric':'revenue','direction':-1,'period':None,
                               'quantities':[{'text':'5%','normalized_magnitude':'5','unit':'PERCENT',
                                              'measured_variable':'revenue','role':'RELATIVE_CHANGE',
                                              'literal_span':{'start':19,'end':21,'text':'5%'},
                                              'normalization_rule':'decimal_grouping_and_literal_scale_v1',
                                              'unit_rule':'literal_percent','comparison_operator':'EQ',
                                              'qualifier_span':None,'denominator_span':None,
                                              'clause_span':{'start':0,'end':21,'text':'Acme revenue falls 5%'}}]}],
            'required_abstentions':[{'kind':'NO_UNLISTED_FACTS_OR_QUANTITIES'}]}

class AtomicCasebookProbeTests(unittest.TestCase):
    def test_evaluator_passes_only_raw_arguments_not_labels(self):
        seen=[]
        def spy(title,**kwargs):
            seen.append((title,kwargs));return extract_atomic_facts(title,**kwargs)
        result=probe.evaluate_case(case(),spy)
        self.assertEqual(result['closed_output_check'],'PASS')
        self.assertEqual(set(seen[0][1]),{'record_id','observed_at_utc','actors','actor_aliases'})
        self.assertNotIn('evaluation-only-id',str(seen))

    def test_blanket_abstention_fails_positive_control(self):
        result=probe.evaluate_case(case(),lambda *args,**kwargs:())
        self.assertIn('MISSING_PERMITTED_FACT',{f['category'] for f in result['failures']})

    def test_extra_fact_is_rejected_even_when_expected_fact_present(self):
        def extra(title,**kwargs):
            actual=extract_atomic_facts(title,**kwargs)
            return actual+(replace(actual[0],fact_id='extra',subject='Contoso'),)
        result=probe.evaluate_case(case(),extra)
        self.assertIn('EXTRA_FACT',{f['category'] for f in result['failures']})

    def test_missing_provenance_and_extra_quantity_fail_independently(self):
        def altered(title,**kwargs):
            actual=extract_atomic_facts(title,**kwargs)[0]
            return (replace(actual,quantities=actual.quantities+('7%',),quantity_evidence=()),)
        result=probe.evaluate_case(case(),altered)
        self.assertTrue({'EXTRA_OR_MISSING_QUANTITY','QUANTITY_PROVENANCE_COUNT_MISMATCH'}<={f['category'] for f in result['failures']})

    def test_quantity_cannot_point_to_a_different_fact(self):
        def altered(title,**kwargs):
            actual=extract_atomic_facts(title,**kwargs)[0]
            bad=replace(actual.quantity_evidence[0],fact_id='different')
            return (replace(actual,quantity_evidence=(bad,)),)
        result=probe.evaluate_case(case(),altered)
        self.assertIn('QUANTITY_SOURCE_BINDING_MISMATCH',{f['category'] for f in result['failures']})

    def test_wrong_bound_unit_rule_or_literal_clause_cannot_pass(self):
        for changes in [{'comparison_operator':'GT'},{'normalization_rule':'unreviewed'},
                        {'unit_rule':'invented'},{'clause_span':None},
                        {'qualifier_span':extract_atomic_facts('Acme revenue falls 5%',record_id='x',
                         observed_at_utc='2024-01-01',actors=['Acme'])[0].bindings['predicate']}]:
            def altered(title,**kwargs):
                actual=extract_atomic_facts(title,**kwargs)[0]
                return (replace(actual,quantity_evidence=(replace(actual.quantity_evidence[0],**changes),)),)
            with self.subTest(changes=changes):
                result=probe.evaluate_case(case(),altered)
                self.assertIn('QUANTITY_FIELD_MISMATCH',{f['category'] for f in result['failures']})

    def test_quantity_id_and_fact_direction_provenance_are_required(self):
        for missing_id in [True,False]:
            def altered(title,**kwargs):
                actual=extract_atomic_facts(title,**kwargs)[0]
                if missing_id:
                    return (replace(actual,quantity_evidence=(replace(actual.quantity_evidence[0],quantity_id=''),)),)
                bindings=dict(actual.bindings);bindings.pop('subject')
                return (replace(actual,bindings=bindings),)
            result=probe.evaluate_case(case(),altered)
            self.assertIn('QUANTITY_ID_MISSING_OR_DUPLICATE' if missing_id else 'FACT_DIRECTION_BINDING_MISSING',
                          {f['category'] for f in result['failures']})

    def test_levels_match_by_literal_span_even_when_evidence_order_changes(self):
        expected=deepcopy(case());title='Acme revenue falls from $10 bn to $8 bn'
        expected['raw']['title']=title
        expected['permitted_facts'][0]['quantities']=[]
        for text,value,role in [('$10 bn','10000000000','PRIOR_LEVEL'),('$8 bn','8000000000','RESULTING_LEVEL')]:
            start=title.index(text)
            expected['permitted_facts'][0]['quantities'].append({
                'text':text,'normalized_magnitude':value,'unit':'USD','measured_variable':'revenue',
                'role':role,'literal_span':{'start':start,'end':start+len(text),'text':text},
                'normalization_rule':'decimal_grouping_and_literal_scale_v1','unit_rule':'literal_currency',
                'comparison_operator':'EQ','qualifier_span':None,'denominator_span':None,
                'clause_span':{'start':0,'end':len(title),'text':title}})
        def reversed_order(title,**kwargs):
            actual=extract_atomic_facts(title,**kwargs)[0]
            return (replace(actual,quantity_evidence=tuple(reversed(actual.quantity_evidence))),)
        self.assertEqual(probe.evaluate_case(expected,reversed_order)['closed_output_check'],'PASS')
        def duplicate_id(title,**kwargs):
            actual=extract_atomic_facts(title,**kwargs)[0];a,b=actual.quantity_evidence
            return (replace(actual,quantity_evidence=(a,replace(b,quantity_id=a.quantity_id))),)
        self.assertIn('QUANTITY_ID_MISSING_OR_DUPLICATE',
                      {f['category'] for f in probe.evaluate_case(expected,duplicate_id)['failures']})

if __name__=='__main__':unittest.main()
