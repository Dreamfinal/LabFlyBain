"""Audit permitted development tuning artifacts; no gold or holdout reads."""
import argparse
import importlib.util
import json
from collections import Counter
from pathlib import Path

BASE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('angle_arena_v2',BASE/'angle_arena_v2.py')
arena=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)

def audit(run,rollout=None):
    progress=arena.strict((run/'progress.json').read_bytes())
    seen={}
    dates={}
    latest={}
    emissions=0
    output_hashes=[]
    receipts=[]
    for directory in sorted((run/'rounds').iterdir()):
        payload=arena.strict((directory/'input.json').read_bytes())
        raw=(directory/'output.json').read_bytes()
        output=arena.strict(raw)
        receipt=arena.strict((directory/'receipt.json').read_bytes())
        if arena.hashlib.sha256(raw).hexdigest()!=receipt['output_sha256']:
            raise ValueError('saved_output_hash_mismatch')
        seen,dates=arena.validate(output,payload,seen,dates)
        for card in output['discoveries']:
            latest[card['discovery_id']]=card
        emissions+=len(output['discoveries'])
        output_hashes.append(receipt['output_sha256'])
        receipts.append(receipt)
    if len(receipts)!=progress['index'] or set(seen)!=set(progress['seen_records']):
        raise ValueError('progress_mismatch')
    result={'run':run.name,'mode':progress['mode'],'accepted_rounds':len(receipts),'raw_records':len(seen),
        'candidate_angles':len(latest),'emissions':emissions,
        'evidence_group_counts':dict(Counter(len(c['evidence_groups']) for c in latest.values())),
        'states':dict(Counter(c['state'] for c in latest.values())),
        'rejections':len(list((run/'rejections').glob('*.output.json'))),
        'consecutive_identical_answer_bytes':sum(a==b for a,b in zip(output_hashes,output_hashes[1:])),
        'current_schema_prefix_citation_dates_and_output_hashes':'PASS',
        'editor_accepted_angles':None,'formal_quality_score':None,'billed_usd':None,
        'initial_contract_hashes':progress['contract_hashes']}
    if rollout:
        lines=[arena.strict(line) for line in rollout.read_bytes().splitlines() if line.strip()]
        counts=[line for line in lines if line.get('type')=='event_msg' and line.get('payload',{}).get('type')=='token_count'
                and line['payload'].get('info')]
        totals=counts[-1]['payload']['info']['total_token_usage']
        unique={}
        for line in counts:
            unique[line.get('ordinal',line['timestamp'])]=line['payload']['info']['last_token_usage']
        sums={key:sum(item.get(key,0) for item in unique.values()) for key in totals}
        result['usage']={**totals,'uncached_input_tokens':totals['input_tokens']-totals['cached_input_tokens'],
                         'cumulative_equals_unique_last_usage_sum':sums==totals,'snapshots':len(unique),
                         'scope':'full interactive tuning chat, including tools/setup/contract changes/rejection; not news-only inference'}
        contexts=[line['payload'] for line in lines if line.get('type')=='turn_context']
        result['models']=sorted({c.get('model','unknown') for c in contexts})
        result['efforts']=sorted({c.get('effort',c.get('reasoning_effort','unknown')) for c in contexts})
        result['rollout_sha256']=arena.hashlib.sha256(rollout.read_bytes()).hexdigest()
        starts=[line for line in lines if line.get('type')=='event_msg' and line.get('payload',{}).get('type')=='task_started']
        ends=[line for line in lines if line.get('type')=='event_msg' and line.get('payload',{}).get('type')=='task_complete']
        result['task_events']={'starts':[x['timestamp'] for x in starts],'ends':[x['timestamp'] for x in ends]}
    arena.save(run/'discovery-index.json',list(latest.values()))
    arena.save(run/'integrity-audit.json',result)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',required=True)
    parser.add_argument('--rollout',type=Path)
    args=parser.parse_args()
    if any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in args.run):
        raise ValueError('invalid_run_name')
    print(json.dumps(audit(arena.ARTIFACTS/args.run,args.rollout),ensure_ascii=False,indent=2))

if __name__=='__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    main()
