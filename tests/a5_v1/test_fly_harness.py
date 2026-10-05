"""Synthetic independent scheduler and frozen Fly threshold-order conformance."""
import importlib.util
from pathlib import Path
import random
import unittest

REPO=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('fly_selection',REPO/'scripts/a5_s50/a5_s50_select.py')
SELECT=importlib.util.module_from_spec(spec)
spec.loader.exec_module(SELECT)

class FlyThresholdConformance(unittest.TestCase):
    def test_pool_qualification_and_every_tie(self):
        candidates,positions=SELECT.threshold_candidates([0.0,.2,.2,.7,1.0])
        self.assertEqual(candidates,[0.0,.2,.7,1.0,2.0])
        self.assertEqual(positions,[j*4//127 for j in range(128)])
        base=dict(J=.8,Q=.03,L=.9,R=.95,theta=.4,qualified=True)
        for field,better in [('J',.81),('Q',.02),('L',.91),('R',.96),('theta',.5)]:
            new=dict(base,**{field:better})
            self.assertEqual(SELECT.select([base,new])[0],new)
        unsafe=dict(base,J=1.,qualified=False)
        self.assertEqual(SELECT.select([unsafe,base])[0],base)
        self.assertEqual(SELECT.select([unsafe]),(unsafe,False))

    def test_all_objectives_against_full_causal_scheduler(self):
        rng=random.Random(7901)
        raw=[]
        for family in SELECT.STABLE:
            score=[rng.choice([0.,.1,.4,.9,None]) for _ in range(1024)]
            stable=[[128,255],[450,511]]
            for lo,hi in stable:
                for k in range(lo,hi+1):score[k]=rng.choice([0.,.1,.4,.9])
            label=dict(split='dev',family=family,quality_weight=1,
                       stable_repeat_ranges=stable,stable_nuisance_ranges=[],
                       material_onsets=[62,63,64,126,127] if family in SELECT.MATERIAL else [])
            raw.append((score,label))
        runs=[SELECT.prepare_run(score,label) for score,label in raw]
        for theta in (0.,.1,.4,.9,1.9):
            actual=SELECT.objective(runs,theta)
            for scores,label in raw:
                request=[s is not None and s>theta for s in scores]
                grants=[]; used=0
                for tick,req in enumerate(request):
                    if tick%64==0:used=0
                    granted=req and used<4
                    used+=granted;grants.append(granted)
                row=actual['families'][label['family']]
                self.assertEqual(row['requests_hit'],sum(any(request[k:k+4]) for k in label['material_onsets']))
                self.assertEqual(row['deliveries_hit'],sum(any(grants[k:k+4]) for k in label['material_onsets']))
                self.assertEqual(row['false_requests'],sum(request[k] for lo,hi in stable for k in range(lo,hi+1)))

if __name__=='__main__':unittest.main()
