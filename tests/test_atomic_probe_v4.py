from __future__ import annotations
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

BASE=Path(__file__).parents[1]/'experiments/LAB-001-market-loom'
spec=importlib.util.spec_from_file_location('test_atomic_probe',BASE/'atomic_probe_v4.py')
probe=importlib.util.module_from_spec(spec);spec.loader.exec_module(probe)

def encoded(value):return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(value):return hashlib.sha256(encoded(value)).hexdigest()
def save(path,value):path.write_bytes(encoded(value))
def raw(number,title):
    return {'record_id':hashlib.sha256(str(number).encode()).hexdigest(),'observed_at_utc':'2024-01-01T00:00:00Z',
            'title':title,'source':'news.example','url':'https://news.example/'+str(number),'text':None}

class AtomicProbeV4Tests(unittest.TestCase):
    def test_sample_is_order_stable_except_exact_copy_provenance(self):
        records=[raw(i,t) for i,t in enumerate(['Acme shares fall','Acme launches a browser','Acme cuts its forecast','Other background'])]
        self.assertEqual(probe.select_sample(records),probe.select_sample(list(reversed(records))))
        copied=[*records,raw(99,records[0]['title'])]
        rows=probe.select_sample(copied)
        self.assertEqual(len(rows),len(records))
        self.assertEqual(next(r for r in rows if r['stratum']=='market')['exact_title_record_ids'],[records[0]['record_id'],copied[-1]['record_id']])

    def test_freeze_measure_refuse_overwrite_and_changed_sample(self):
        records=[raw(1,'Intel shares fall 3%'),raw(2,'Google rolls out a new browser')]
        with tempfile.TemporaryDirectory() as directory:
            arena=SimpleNamespace(WORKSPACE=Path(directory),load_feed=lambda:[{'records':records}],FEED_SHA='test',save=save,digest=digest)
            with patch.object(probe,'_arena',return_value=arena):
                frozen=probe.run('freeze-sample','sample',per_stratum=6)
                measured=probe.run('measure','measurement',sample_name='sample')
                self.assertEqual(frozen['sample_sha256'],measured['sample_sha256'])
                sample=Path(directory)/'artifacts/atomic-shadow-v4/sample/sample.json'
                before=sample.read_bytes()
                with self.assertRaisesRegex(ValueError,'artifact_exists'):
                    probe.run('freeze-sample','sample')
                self.assertEqual(sample.read_bytes(),before)
                sample.write_bytes(encoded(list(reversed(json.loads(before)))))
                with self.assertRaisesRegex(ValueError,'sample_selection_changed'):
                    probe.run('measure','changed',sample_name='sample')
                self.assertFalse((sample.parent.parent/'changed').exists())

    def test_invalid_sample_sizes_are_rejected(self):
        for size in [0,-1,True,1.5]:
            with self.assertRaisesRegex(ValueError,'positive_sample_size'):
                probe.select_sample([],size)

if __name__=='__main__':unittest.main()
