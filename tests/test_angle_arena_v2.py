import importlib.util
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

PATH = Path(__file__).resolve().parents[1]/'experiments/LAB-001-market-loom/angle_arena_v2.py'
SPEC = importlib.util.spec_from_file_location('angle_arena_v2', PATH)
arena = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)

def fixture():
    stamp = '2024-01-01T00:00:00Z'
    records = [{'record_id':f'{i:064x}','title':title,'source':'news.example',
                'url':'https://news.example/story','text':None,'observed_at_utc':stamp}
               for i,title in enumerate(('Gold prices fall sharply','Housewives buy more gold'),1)]
    payload = {'tick_id':stamp,'observed_at_utc':stamp,'final_chunk':True,'records':records,'previous_private_state':'{}'}
    ids = [r['record_id'] for r in records]
    card = {'state':'WATCH','discovery_id':'gold-demand','label':'ทองกับการซื้อ',
            'entities':['gold','housewives'],'relation':'ราคาทองกับความสนใจซื้อควรตรวจว่ามีความสัมพันธ์หรือไม่',
            'evidence_record_ids':ids,'confidence':.7,'first_detected_at_utc':stamp,
            'angle':'ทองราคาลดกำลังกระตุ้นการซื้อของครัวเรือนหรือไม่',
            'relationship_kind':'POSSIBLE_LINK',
            'evidence_groups':[{'role':role,'summary':r['title'],'record_ids':[r['record_id']]}
                               for role,r in zip(('left','right'),records)],
            'writer_question':'ผู้ซื้อระบุว่าราคาลดเป็นเหตุจูงใจจริงหรือไม่',
            'why_newsworthy':'อาจมีผลกับต้นทุนการซื้อทองของครัวเรือน',
            'signal_basis':'พาดหัวหนึ่งระบุราคาลด อีกพาดหัวระบุการซื้อ แต่ยังไม่พิสูจน์สาเหตุ'}
    return payload,{'private_state':'{}','discoveries':[card]}

class AngleArenaTests(unittest.TestCase):
    def test_valid_and_first_emission_binding(self):
        payload,output=fixture()
        records,dates=arena.validate(output,payload,{}, {})
        self.assertEqual(len(records),2)
        self.assertEqual(dates['gold-demand'],payload['observed_at_utc'])
        output['discoveries'][0]['first_detected_at_utc']='2023-12-31T00:00:00Z'
        with self.assertRaisesRegex(ValueError,'first_detection_time'):
            arena.validate(output,payload,{}, {})

    def test_citation_title_and_two_disjoint_groups(self):
        for mutation,reason in (
            (lambda c:c['evidence_groups'][1].update(summary='Invented reaction'),'summary_not_raw_headline'),
            (lambda c:c['evidence_groups'][1].update(record_ids=c['evidence_groups'][0]['record_ids']),'evidence_group_union'),
            (lambda c:c.update(evidence_record_ids=[f'{99:064x}',c['evidence_record_ids'][0]]),'future_or_unknown_evidence'),
            (lambda c:c.update(evidence_record_ids=list(reversed(c['evidence_record_ids']))),'evidence_order'),
            (lambda c:c.update(state='SIGNAL'),'signal_without_direct_link')):
            with self.subTest(reason=reason):
                payload,output=fixture()
                mutation(output['discoveries'][0])
                with self.assertRaisesRegex(ValueError,reason):
                    arena.validate(output,payload,{}, {})

    def test_duplicate_headline_and_nonfinal(self):
        payload,output=fixture()
        payload['records'][1]['title']=payload['records'][0]['title']
        output['discoveries'][0]['evidence_groups'][1]['summary']=payload['records'][0]['title']
        with self.assertRaisesRegex(ValueError,'duplicate_headline_sides'):
            arena.validate(output,payload,{}, {})
        payload,output=fixture()
        payload['final_chunk']=False
        with self.assertRaisesRegex(ValueError,'nonfinal_discoveries'):
            arena.validate(output,payload,{}, {})

    def test_old_input_binding_rejected_without_advancing(self):
        payload,output=fixture()
        with TemporaryDirectory() as directory:
            run=Path(directory)
            state={'index':0,'rounds':1,'seen_records':{},'first_dates':{},'private_state':'{}'}
            arena.save(run/'pending.json',{'index':0,'input_sha256':arena.digest(payload),'payload':payload,'released_at_utc':arena.now()})
            with self.assertRaisesRegex(ValueError,'answer_not_bound_to_current_input'):
                arena.accept(run,state,output,arena.encoded(output),'old-input-digest')
            self.assertEqual(state['index'],0)
            self.assertFalse((run/'rounds').exists())

    def test_three_or_more_groups_are_supported(self):
        payload,output=fixture()
        for i in range(3,8):
            raw=dict(payload['records'][0],record_id=f'{i:064x}',title=f'Gold retailer event {i}')
            payload['records'].append(raw)
            output['discoveries'][0]['evidence_record_ids'].append(raw['record_id'])
            output['discoveries'][0]['evidence_groups'].append(
                {'role':f'context_{i}','summary':raw['title'],'record_ids':[raw['record_id']]})
        arena.validate(output,payload,{}, {})
        self.assertEqual(len(output['discoveries'][0]['evidence_groups']),7)

    def test_reload_restores_delivery_order_after_sorted_serialization(self):
        from unittest.mock import patch
        payload,output=fixture()
        # Deliberately use descending IDs to expose sorted-object-key order.
        payload['records'].reverse()
        seen={r['record_id']:r for r in payload['records']}
        with TemporaryDirectory() as directory:
            run=Path(directory)
            arena.save(run/'progress.json',{'index':1,'rounds':1,'seen_records':seen})
            with patch.object(arena,'load_feed',return_value=[payload]):
                _,state=arena.load(run)
            self.assertEqual(list(state['seen_records']),list(seen))

    def test_strict_json_and_bytes(self):
        for raw in ('{"x":1,"x":2}','{"x":NaN}'):
            with self.assertRaises(ValueError):
                arena.strict(raw)
        payload,output=fixture()
        output['private_state']=json.dumps({'memory':'ก'*2200},ensure_ascii=False)
        with self.assertRaisesRegex(ValueError,'private_state_byte_limit'):
            arena.validate(output,payload,{}, {})

    def test_touching_old_answer_does_not_change_content_binding(self):
        payload,output=fixture()
        with TemporaryDirectory() as directory:
            run=Path(directory)
            state={'index':0,'rounds':1,'seen_records':{},'first_dates':{},'private_state':'{}'}
            arena.save(run/'pending.json',{'index':0,'input_sha256':'new-run-round','payload':payload,'released_at_utc':arena.now()})
            path=run/'old-answer.json'
            arena.save(path,{'input_sha256':'old-run-round','answer':output})
            with self.assertRaisesRegex(ValueError,'submitted_content_not_bound_to_input'):
                arena.submit(run,state,path,'new-run-round')
            self.assertEqual(state['index'],0)
            self.assertEqual(len(list((run/'rejections').glob('*.output.json'))),1)

    def test_crash_after_atomic_commit_is_reconciled(self):
        from unittest.mock import patch
        payload,output=fixture()
        with TemporaryDirectory() as directory:
            run=Path(directory)
            state={'index':0,'rounds':1,'seen_records':{},'first_dates':{},'private_state':'{}'}
            arena.save(run/'progress.json',state)
            arena.save(run/'pending.json',{'index':0,'input_sha256':'current','payload':payload,'released_at_utc':arena.now()})
            with patch.object(arena,'finish_commit',side_effect=OSError('simulated_stop')):
                with self.assertRaises(OSError):
                    arena.accept(run,state,output,arena.encoded(output),'current')
            self.assertFalse((run/'submission.lock').exists())
            with patch.object(arena,'load_feed',return_value=[payload]):
                _,recovered=arena.load(run)
            self.assertEqual(recovered['index'],1)
            self.assertFalse((run/'pending.json').exists())
            receipt=arena.strict((run/'rounds/001/receipt.json').read_bytes())
            self.assertEqual(receipt['output_sha256'],arena.digest(output))

    def test_run_instance_changes_input_binding(self):
        payload,_=fixture()
        chunk={k:v for k,v in payload.items() if k!='previous_private_state'}
        with TemporaryDirectory() as directory:
            first=Path(directory)/'a'
            second=Path(directory)/'b'
            state={'index':0,'private_state':'{}','instance_id':'run-a'}
            a=arena.next_input(first,[chunk],state)
            b=arena.next_input(second,[chunk],dict(state,instance_id='run-b'))
            self.assertNotEqual(a['input_sha256'],b['input_sha256'])

if __name__=='__main__':
    unittest.main()
