from __future__ import annotations
import hashlib
import unittest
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

if __name__=='__main__':unittest.main()
