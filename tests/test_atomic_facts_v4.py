from __future__ import annotations
import hashlib
import unittest
from unittest.mock import patch
from labflybain.atomic_facts_v4 import extract_atomic_facts, AtomicFactIndex
from labflybain.code_angles_v4 import CodeAnglesV4
from labflybain.fly_angles_v4 import FlyAnglesV4

def facts(title,number=1,day='2024-01-01',actors=('Acme',)):
    return extract_atomic_facts(title,record_id=hashlib.sha256(str(number).encode()).hexdigest(),observed_at_utc=day+'T12:00:00Z',actors=actors)

class AtomicFactsV4Tests(unittest.TestCase):
    def test_forecast_and_reaction_are_separate_bound_facts(self):
        title='Acme cuts revenue outlook and shares fall 8% after weak demand'
        result=facts(title)
        self.assertEqual({f.fact_class for f in result},{'FORECAST_EXPECTATION','MARKET_REACTION'})
        self.assertEqual(len({f.event_identity for f in result}),2)
        for fact in result:
            self.assertEqual(fact.subject,'Acme')
            self.assertEqual(fact.direction,-1)
            self.assertEqual(fact.evidence_span,title[fact.span_start:fact.span_end])

    def test_reaction_percentage_updates_preserve_versions(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall 3% after weak outlook',1))
        index.ingest(facts('Acme stock plunges 7% after weak outlook',2))
        self.assertEqual(len(index.facts),2)
        self.assertEqual(len(index.clusters),1)
        self.assertEqual({f.quantities for f in index.facts.values()},{('3%',),('7%',)})
        self.assertIn('proxy',next(iter(index.facts.values())).identity_basis)

    def test_direction_reversal_and_new_day_remain_separate(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall 3%',1))
        index.ingest(facts('Acme shares rise 3%',2))
        index.ingest(facts('Acme shares fall 3%',3,day='2024-01-02'))
        self.assertEqual(len(index.clusters),3)

    def test_different_catalysts_survive_reaction_cluster(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall 3% after inflation surprises',1))
        index.ingest(facts('Acme shares fall 7% as outlook disappoints',2))
        self.assertEqual(len(index.clusters),1)
        self.assertEqual(len(index.cluster_rows()[0]['catalyst_annotations']),2)

    def test_lawsuit_drop_is_not_market_direction(self):
        result=facts('Acme drops $5 million lawsuit')
        self.assertEqual([f.fact_class for f in result],['LEGAL_ACTION'])
        self.assertEqual(result[0].direction,0)

    def test_financial_direction_bound_to_metric_not_loose_sentiment(self):
        self.assertEqual(facts('Acme strong AI race with a weak rival'),())
        result=facts('Acme revenue rises 10%')
        self.assertEqual(result[0].fact_class,'DISCLOSURE')
        self.assertEqual(result[0].metric,'revenue')
        self.assertEqual(result[0].direction,1)

    def test_actor_on_catalyst_side_is_not_market_subject(self):
        self.assertEqual(facts('Stocks fall as Acme outlook disappoints'),())

    def test_cross_clause_disclosure_does_not_inherit_other_actor_metric(self):
        result=facts('Acme reports a recall after Contoso revenue rises',actors=('Acme','Contoso'))
        self.assertEqual([(f.subject,f.metric) for f in result],[('Contoso','revenue')])
        result=facts('Acme reports a recall, Contoso revenue rises',actors=('Acme','Contoso'))
        self.assertEqual([(f.subject,f.metric) for f in result],[('Contoso','revenue')])

    def test_unnamed_regulator_after_catalyst_is_not_prior_company(self):
        result=facts('Acme shares fall after regulator restricts exports')
        self.assertEqual([f.fact_class for f in result],['MARKET_REACTION'])

    def test_different_market_instruments_do_not_merge(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall 3%',1))
        index.ingest(facts('Acme index falls 3%',2))
        self.assertEqual(len(index.clusters),2)

    def test_evidence_span_does_not_swallow_later_actor_events(self):
        for separator in [', ', ': ', ' — ', '; ', ' and ']:
            result=facts('Acme reports results'+separator+'Contoso revenue rises',actors=('Acme','Contoso'))
            self.assertEqual(result[0].subject,'Acme')
            self.assertEqual(result[0].evidence_span,'reports results')
            self.assertEqual(result[1].subject,'Contoso')
        result=facts('Acme shares fall 15,000% after weak outlook')
        self.assertEqual(result[0].quantities,('15,000%',))

    def test_period_is_local_to_each_bound_fact(self):
        result=facts('Acme Q1 revenue rises and cuts its outlook for Q2')
        self.assertEqual([(f.fact_class,f.period) for f in result],[('DISCLOSURE','Q1'),('FORECAST_EXPECTATION','Q2')])
        result=facts('Acme cuts its outlook for Q2 and Q1 revenue rises')
        self.assertEqual([(f.fact_class,f.period) for f in result],[('FORECAST_EXPECTATION','Q2'),('DISCLOSURE','Q1')])
        self.assertEqual(result[0].quantities,())

    def test_one_record_multiple_facts_cannot_emit_an_angle(self):
        tick='2024-01-01T12:00:00Z'
        raw={'record_id':hashlib.sha256(b'one-record').hexdigest(),'observed_at_utc':tick,
             'source':'news.example','title':'Intel cuts revenue outlook and shares fall 8%',
             'url':'https://news.example/one','text':None}
        for engine in [CodeAnglesV4(),FlyAnglesV4()]:
            result=engine.process_tick({'tick_id':tick,'observed_at_utc':tick,'final_chunk':True,'records':[raw]})
            self.assertGreaterEqual(len(engine.graph.atomic_index.facts),2)
            self.assertEqual(result['discoveries'],[])

    def test_nominal_release_and_foreign_subjects_do_not_create_facts(self):
        for title in [
            "Acme's upcoming browser release could be useful",
            "A performer returns with Acme's latest release Orion",
            'Acme rival launches a new browser',
            'Acme supplier revenue rises 10%',
            'Acme shares cut across investor opinions',
            'Acme strong outlook and weak rivals',
            'Acme will release a new browser',
            'Acme does not launch a new browser',
            'Will Acme launch a browser?',
            'Acme launches nothing for software users',
            'Acme releases no new browser',
            'If Acme releases a browser, rivals may suffer',
            'Analysts expect Acme releases a browser',
            'Rumors: Acme launches a new browser',
        ]:
            self.assertEqual(facts(title),(),title)

    def test_evidence_bindings_are_local_literal_spans(self):
        title='Acme (NYSE:ACME) releases Q1 2025 earnings guidance'
        result=facts(title)
        self.assertEqual(len(result),1)
        fact=result[0]
        self.assertEqual(fact.fact_class,'FORECAST_EXPECTATION')
        self.assertEqual(fact.period,'Q1 2025')
        self.assertEqual(fact.object_text,'guidance')
        self.assertEqual(fact.direction,0)
        for evidence in fact.bindings.values():
            self.assertEqual(title[evidence.start:evidence.end],evidence.text)
        self.assertEqual(fact.bindings['subject'].text,'Acme')
        self.assertEqual(fact.bindings['predicate'].text,'releases')

    def test_product_object_and_scope_are_separate(self):
        fact=facts('Acme rolls out a new browser for ARM devices')[0]
        self.assertEqual(fact.fact_class,'PRODUCT_CHANGE')
        self.assertIsNone(fact.metric)
        self.assertEqual(fact.object_text,'a new browser')
        self.assertEqual(fact.scope_text,'for ARM devices')
        self.assertNotIn('metric',fact.bindings)

    def test_positive_sentiment_cannot_reverse_bound_financial_direction(self):
        fact=facts('Acme revenue falls 5% despite strong demand')[0]
        self.assertEqual(fact.direction,-1)
        self.assertEqual(fact.metric,'revenue')
        self.assertIsNone(fact.object_text)

    def test_workforce_quantity_is_not_a_year(self):
        fact=facts('Acme cuts 2024 jobs')[0]
        self.assertEqual(fact.fact_class,'WORKFORCE')
        self.assertEqual(fact.direction,-1)
        self.assertIsNone(fact.period)
        self.assertEqual(fact.quantities,('2024',))
        self.assertEqual(fact.object_text,'jobs')

    def test_unverified_market_session_stays_unknown_and_phase_is_separate(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall 3% premarket',1))
        index.ingest(facts('Acme stocks decline 7% after-hours',2))
        self.assertEqual(len(index.clusters),2)
        self.assertEqual({f.temporal_phase for f in index.facts.values()},{'premarket','after-hours'})
        self.assertTrue(all(f.market_session is None for f in index.facts.values()))

    def test_catalyst_cannot_be_taken_from_a_later_unrelated_clause(self):
        result=facts('Acme shares fall and Contoso shares rise after sales surprise',actors=('Acme','Contoso'))
        self.assertEqual(result[0].catalyst_spans,())
        self.assertEqual(result[1].catalyst_spans,('after sales surprise',))
        result=facts('Acme shares fall after weak demand and Contoso releases a browser',actors=('Acme','Contoso'))
        self.assertEqual(result[0].catalyst_spans,('after weak demand',))

    def test_publisher_rewrites_keep_reaction_versions_and_forecast_distinct(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme cuts revenue outlook and shares fall 3% after weak demand',1))
        index.ingest(facts('Acme stock plunges 7% after weak demand',2))
        reactions=[f for f in index.facts.values() if f.fact_class=='MARKET_REACTION']
        self.assertEqual(len(reactions),2)
        self.assertEqual(len({f.event_identity for f in reactions}),1)
        self.assertEqual(sum(f.fact_class=='FORECAST_EXPECTATION' for f in index.facts.values()),1)
        self.assertEqual(len(index.cluster_rows()),2)

    def test_subject_cannot_be_inherited_across_unvalidated_coordination(self):
        self.assertEqual(facts('Acme discusses suppliers and revenue rises'),())

    def test_joint_subjects_cannot_be_reduced_to_last_company(self):
        for connector in [' and ',' or ',' & ', ', ', '/', ' versus ']:
            self.assertEqual(facts('Acme'+connector+'Contoso revenue rises',actors=('Acme','Contoso')),())
        result=facts('Acme revenue falls and Contoso revenue rises',actors=('Acme','Contoso'))
        self.assertEqual([(f.subject,f.direction) for f in result],[('Acme',-1),('Contoso',1)])

    def test_secondary_financial_values_use_validated_ellipsis_only(self):
        result=facts('Acme reports revenue of $3 bn in Q1, profit reaches $1 bn')
        self.assertEqual(len(result),2)
        self.assertEqual([(f.subject,f.metric) for f in result],[('Acme','revenue'),('Acme','profit')])
        self.assertEqual(result[1].quantities,('$1 bn',))
        self.assertIsNone(result[1].period)
        self.assertEqual(facts('Acme discusses costs, profit reaches $1 bn'),())
        self.assertEqual(len(facts('Acme reports revenue of $3 bn, suppliers profit reaches $1 bn')),1)

    def test_estimate_comparison_is_not_metric_direction(self):
        result=facts('Acme posts earnings results, misses estimates by $0.05 EPS')
        self.assertEqual(len(result),2)
        self.assertEqual(result[1].fact_class,'EXPECTATION_COMPARISON')
        self.assertEqual(result[1].comparison_status,'BELOW')
        self.assertEqual(result[1].direction,0)
        self.assertIsNone(result[1].metric)
        self.assertEqual(result[1].object_text,'estimates')
        self.assertEqual(result[1].quantities,('$0.05',))
        fact=facts('Acme sales fall short of estimates')[0]
        self.assertEqual(fact.fact_class,'EXPECTATION_COMPARISON')
        self.assertEqual(fact.metric,'sales')
        self.assertEqual(fact.direction,0)
        self.assertEqual(fact.comparison_status,'BELOW')

    def test_no_causal_subject_inheritance_from_a_market_reaction(self):
        result=facts('Acme shares plunge as sales fall short of estimates')
        self.assertEqual([f.fact_class for f in result],['MARKET_REACTION'])
        self.assertEqual(result[0].catalyst_spans,('as sales fall short of estimates',))

    def test_contrast_context_is_preserved_without_inventing_causality(self):
        index=AtomicFactIndex()
        index.ingest(facts('Acme shares fall despite a Contoso deal',1,actors=('Acme','Contoso')))
        index.ingest(facts('Acme stock drops although Contoso demand rises',2,actors=('Acme','Contoso')))
        reactions=[f for f in index.facts.values() if f.fact_class=='MARKET_REACTION']
        self.assertEqual(len(reactions),2)
        self.assertEqual(len({f.event_identity for f in reactions}),1)
        self.assertTrue(all(f.evidence_span in {'shares fall','stock drops'} for f in reactions))
        self.assertTrue(all(f.catalyst_spans==() for f in reactions))
        self.assertEqual(len(index.cluster_rows()[0]['context_annotations']),2)

    def test_shadow_facts_do_not_supply_candidate_features(self):
        tick='2024-01-01T12:00:00Z'
        titles=['Intel cuts revenue outlook and shares fall 8%','Intel reports earnings results']
        rows=[{'record_id':hashlib.sha256(str(i).encode()).hexdigest(),'observed_at_utc':tick,
               'source':'news.example','title':title,'url':'https://news.example/'+str(i),'text':None}
              for i,title in enumerate(titles)]
        payload={'tick_id':tick,'observed_at_utc':tick,'final_chunk':True,'records':rows}
        for engine_type in [CodeAnglesV4,FlyAnglesV4]:
            enabled=engine_type();normal=enabled.process_tick(payload)
            with patch('labflybain.angle_graph_v4.extract_atomic_facts',return_value=()):
                disabled=engine_type();shadow_off=disabled.process_tick(payload)
            self.assertEqual(normal['discoveries'],shadow_off['discoveries'])
            self.assertEqual(set(enabled.graph.candidates),set(disabled.graph.candidates))
            self.assertGreater(len(enabled.graph.atomic_index.facts),0)
            self.assertEqual(len(disabled.graph.atomic_index.facts),0)

    def test_quantities_bind_to_own_variable_clause_and_fact(self):
        title='Acme revenue rises 5% to $5 bn while Contoso profit falls 2% to $1 bn'
        result=facts(title,actors=('Acme','Contoso'))
        self.assertEqual(len(result),2)
        for fact in result:
            self.assertEqual([q.measured_variable.text for q in fact.quantity_evidence],[fact.metric]*2)
            self.assertEqual([q.role for q in fact.quantity_evidence],['RELATIVE_CHANGE','RESULTING_LEVEL'])
            for quantity in fact.quantity_evidence:
                self.assertEqual(quantity.fact_id,fact.fact_id)
                self.assertEqual(quantity.source_record_id,fact.record_id)
                span=quantity.literal_span;clause=quantity.clause_span
                self.assertEqual(title[span.start:span.end],span.text)
                self.assertLessEqual(clause.start,span.start)
                self.assertLessEqual(span.end,clause.end)
                self.assertEqual(fact.bindings[quantity.measured_variable_field],quantity.measured_variable)
            self.assertEqual(fact.quantity_evidence[0].direction_predicate,fact.bindings['predicate'])
            self.assertIsNone(fact.quantity_evidence[1].direction_predicate)

    def test_prior_and_resulting_amounts_remain_separate(self):
        fact=facts('Acme revenue falls 5% to $5 bn from $6 bn')[0]
        self.assertEqual([q.role for q in fact.quantity_evidence],['RELATIVE_CHANGE','RESULTING_LEVEL','PRIOR_LEVEL'])
        self.assertEqual([q.normalized_magnitude for q in fact.quantity_evidence],['5','5000000000','6000000000'])
        self.assertEqual([q.unit for q in fact.quantity_evidence],['PERCENT','USD','USD'])

    def test_eps_gap_is_literal_and_unknown_gap_does_not_inherit_eps(self):
        result=facts('Acme posts earnings results, misses estimates by $0.05 EPS')
        quantity=result[-1].quantity_evidence[0]
        self.assertEqual(quantity.measured_variable.text,'EPS')
        self.assertEqual(quantity.unit,'USD_PER_SHARE')
        self.assertEqual(quantity.role,'ESTIMATE_GAP')
        self.assertIsNone(quantity.direction_predicate)
        quantity=facts('Acme posts earnings results, misses estimates by $0.05')[-1].quantity_evidence[0]
        self.assertIsNone(quantity.measured_variable)
        self.assertIsNone(quantity.measured_variable_field)
        self.assertEqual(quantity.unit,'USD')

    def test_calendar_date_digits_not_quantities_or_invented_session(self):
        fact=facts('Acme shares fall 3% in session 2024-01-02 regular')[0]
        self.assertEqual(fact.quantities,('3%',))
        self.assertIsNone(fact.period)
        self.assertIsNone(fact.market_session)
        self.assertIn('proxy',fact.identity_basis)

    def test_decimal_normalization_is_exact_and_invalid_grouping_abstains(self):
        value='123456789012345678901234567890.50'
        quantity=facts('Acme EPS reaches $'+value)[0].quantity_evidence[0]
        self.assertEqual(quantity.normalized_magnitude,value)
        self.assertEqual(quantity.unit,'USD_PER_SHARE')
        quantity=facts('Acme revenue reaches $1,20')[0].quantity_evidence[0]
        self.assertIsNone(quantity.normalized_magnitude)
        self.assertIsNone(quantity.unit)
        self.assertEqual(quantity.normalization_rule,'unsupported_numeric_format_abstain')

    def test_amount_for_intervening_variable_not_assigned_to_revenue(self):
        fact=facts('Acme revenue rises 5% to $5 bn with profit of $1 bn')[0]
        self.assertEqual(fact.quantities,('5%','$5 bn'))
        self.assertTrue(all(q.measured_variable.text=='revenue' for q in fact.quantity_evidence))

    def test_quantity_bound_is_independent_of_decline_direction(self):
        for qualifier,operator in [('over','GT'),('more than','GT'),('less than','LT'),('about','APPROX')]:
            title=f'Acme shares fall {qualifier} 10%'
            fact=facts(title)[0];quantity=fact.quantity_evidence[0]
            self.assertEqual(fact.direction,-1)
            self.assertEqual(quantity.comparison_operator,operator)
            self.assertEqual(quantity.qualifier_span.text,qualifier)
            self.assertEqual(title[quantity.qualifier_span.start:quantity.qualifier_span.end],qualifier)
        self.assertEqual(facts('Acme shares fall 10%')[0].quantity_evidence[0].comparison_operator,'EQ')

    def test_monthly_denominator_retained_without_inventing_price_variable(self):
        quantity=facts('Acme launches a $2.66/Month presentation tool')[0].quantity_evidence[0]
        self.assertEqual(quantity.unit,'USD_PER_MONTH')
        self.assertEqual(quantity.denominator_span.text,'/Month')
        self.assertIsNone(quantity.measured_variable)
        self.assertEqual(quantity.role,'UNKNOWN_MEASUREMENT')
        plain=facts('Acme launches a $2.66 presentation tool')[0].quantity_evidence[0]
        self.assertEqual(plain.unit,'USD');self.assertIsNone(plain.denominator_span)

    def test_ticker_colon_and_forecast_year_do_not_corrupt_quantity_clause(self):
        title='Acme (NYSE:ACME) revenue rises 5%'
        self.assertEqual(facts(title)[0].quantity_evidence[0].clause_span.text,title)
        fact=facts('Acme cuts 2024 revenue outlook')[0]
        self.assertEqual(fact.period,'2024');self.assertEqual(fact.quantities,())
        self.assertEqual(facts('Acme cuts 2024 jobs')[0].quantity_evidence[0].normalized_magnitude,'2024')

    def test_stock_price_levels_and_revenue_levels_keep_different_units(self):
        for metric,unit in [('shares','USD_PER_SHARE'),('revenue','USD')]:
            result=facts(f'Acme {metric} fall from $10 to $8')[0]
            self.assertEqual([q.unit for q in result.quantity_evidence],[unit,unit])
            self.assertEqual([q.role for q in result.quantity_evidence],['PRIOR_LEVEL','RESULTING_LEVEL'])
            self.assertTrue(all(q.direction_predicate is None for q in result.quantity_evidence))

if __name__=='__main__':unittest.main()
