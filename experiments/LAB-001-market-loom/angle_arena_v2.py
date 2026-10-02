"""Shared, raw-only development transport for angle tuning. No inference API."""
import argparse
import hashlib
import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import jsonschema
import psutil

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
WORKSPACE = Path(r'C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee')
FEED = WORKSPACE / 'artifacts/raw-news-v4/approved-field-v1/development/feed.jsonl'
FEED_SHA = '9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7'
ARTIFACTS = WORKSPACE / 'artifacts/angle-tuning-v2'

def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate_json_key')
            result[key] = value
        return result
    def bad(value):
        raise ValueError('nonfinite_json')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=bad)

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode('utf-8')

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_bytes(encoded(value))
    temporary.replace(path)

def now():
    return datetime.now(timezone.utc).isoformat()

def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()

def validate(output, payload, seen, first_dates):
    if len(encoded(output)) > 256000:
        raise ValueError('response_byte_limit')
    schema = strict((BASE/'angle_output_schema_v2.json').read_bytes())
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(output)
    strict(output['private_state'])
    if len(output['private_state'].encode('utf-8')) > 6000:
        raise ValueError('private_state_byte_limit')
    if not payload['final_chunk'] and output['discoveries']:
        raise ValueError('nonfinal_discoveries')
    records = dict(seen)
    for raw in payload['records']:
        if raw['record_id'] in records:
            raise ValueError('duplicate_input_id')
        records[raw['record_id']] = raw
    order = {ident:index for index, ident in enumerate(records)}
    dates = dict(first_dates)
    submitted = set()
    normalized = lambda title:' '.join(title.casefold().split())
    cards = output['discoveries']
    if cards != sorted(cards, key=lambda item:(-item['confidence'], item['discovery_id'])):
        raise ValueError('discovery_order')
    for item in cards:
        ident = item['discovery_id']
        if ident in submitted:
            raise ValueError('duplicate_discovery_id')
        submitted.add(ident)
        if item['first_detected_at_utc'] != dates.get(ident, payload['observed_at_utc']):
            raise ValueError('first_detection_time')
        dates[ident] = item['first_detected_at_utc']
        evidence = item['evidence_record_ids']
        if not set(evidence) <= records.keys():
            raise ValueError('future_or_unknown_evidence')
        if evidence != sorted(evidence, key=order.get):
            raise ValueError('evidence_order')
        groups = item['evidence_groups']
        if len({g['role'] for g in groups}) != len(groups):
            raise ValueError('evidence_roles')
        union = set()
        summaries = set()
        for group in groups:
            ids = set(group['record_ids'])
            if union & ids:
                raise ValueError('evidence_group_union')
            union.update(ids)
            if not any(records[rid]['title'] == group['summary'] for rid in group['record_ids']):
                raise ValueError('summary_not_raw_headline')
            summary = normalized(group['summary'])
            if summary in summaries:
                raise ValueError('duplicate_headline_sides')
            summaries.add(summary)
        if union != set(evidence):
            raise ValueError('evidence_group_union')
        if item['state'] == 'SIGNAL' and item['relationship_kind'] != 'DIRECT_LINK':
            raise ValueError('signal_without_direct_link')
    return records, dates

def load_feed():
    raw = FEED.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FEED_SHA:
        raise ValueError('development_feed_changed')
    return [strict(line) for line in raw.splitlines() if line.strip()]

def init(run, count, contestant, phase='tuning'):
    chunks = load_feed()
    if not 1 <= count <= len(chunks):
        raise ValueError('invalid_round_count')
    if run.exists():
        raise ValueError('run_already_exists_choose_fresh_name')
    run.mkdir(parents=True)
    brief = 'LUNA_ROUND2_BRIEF_V2.md' if phase == 'round2' else 'LUNA_ANGLE_BRIEF_V2.md'
    hashes = {name:hashlib.sha256((BASE/name).read_bytes()).hexdigest() for name in
              ('ANGLE_CONTRACT_V2.md','angle_output_schema_v2.json','angle_arena_v2.py',brief)}
    sources = [BASE/name for name in hashes]
    if contestant in ('code','fly'):
        sources.extend((ROOT/'src/labflybain'/f'{contestant}_angles_v2.py',ROOT/'src/labflybain/gdelt_probe.py'))
    if contestant == 'fly':
        sources.append(BASE/'manifests/flywire-v783-lplc2-gf.json')
    snapshot = run/'source-snapshot'
    snapshot.mkdir()
    source_hashes = {}
    for path in sources:
        raw = path.read_bytes()
        (snapshot/path.name).write_bytes(raw)
        source_hashes[str(path.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
    mode = 'round2_development_comparison_not_holdout' if phase == 'round2' else 'development_tuning_not_official_round2'
    save(run/'progress.json', {'mode':mode, 'contestant':contestant,
        'feed_sha256':FEED_SHA, 'rounds':count,'index':0,'private_state':'{}','first_dates':{},
        'seen_records':{}, 'seen_record_ids':[], 'instance_id':uuid.uuid4().hex, 'started_at_utc':now(),'usage':None,'billed_usd':None,'contract_hashes':hashes,'source_hashes':source_hashes})
    return chunks[:count], strict((run/'progress.json').read_bytes())

def load(run):
    state = strict((run/'progress.json').read_bytes())
    if state.get('mode') == 'round2_development_comparison_not_holdout':
        for relative, expected in state['source_hashes'].items():
            if hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() != expected:
                raise ValueError('frozen_source_changed')
    commit_path = run/'rounds'/f'{state["index"]+1:03d}'/'commit.json'
    if commit_path.exists():
        commit = strict(commit_path.read_bytes())
        finish_commit(run,commit)
        state = strict((run/'progress.json').read_bytes())
    chunks = load_feed()[:state['rounds']]
    # JSON canonical sorting changes object key order. Restore actual delivery
    # order from the frozen prefix rather than trusting persisted dict order.
    delivered = [r['record_id'] for chunk in chunks[:state['index']] for r in chunk['records']]
    if set(delivered) != set(state['seen_records']):
        raise ValueError('seen_prefix_mismatch')
    state['seen_records'] = {rid:state['seen_records'][rid] for rid in delivered}
    pending = run/'pending.json'
    if pending.exists() and strict(pending.read_bytes())['index'] < state['index']:
        pending.unlink()
    return chunks, state

def finish_commit(run,commit):
    round_dir = run/'rounds'/f'{commit["next_state"]["index"]:03d}'
    save(round_dir/'input.json',commit['input'])
    (round_dir/'output.json').write_bytes(encoded(commit['output']))
    save(round_dir/'receipt.json',commit['receipt'])
    save(run/'progress.json',commit['next_state'])

def acquire(run):
    path = run/'submission.lock'
    try:
        descriptor = os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        owner = strict(path.read_bytes())
        if psutil.pid_exists(owner['pid']):
            raise ValueError('submission_in_progress')
        path.unlink()
        descriptor = os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    os.write(descriptor,encoded({'pid':os.getpid()}))
    os.close(descriptor)
    return path

def next_input(run, chunks, state):
    if state['index'] == len(chunks):
        return {'status':'COMPLETE','accepted_rounds':state['index']}
    payload = dict(chunks[state['index']], previous_private_state=state['private_state'])
    binding = {'run_instance':state.get('instance_id',state.get('started_at_utc')),'index':state['index'],'payload':payload}
    pending = {'index':state['index'], 'released_at_utc':now(), 'input_sha256':digest(binding), 'payload':payload}
    path = run/'pending.json'
    if path.exists():
        pending = strict(path.read_bytes())
        if pending['index'] != state['index'] or pending['payload'] != payload:
            raise ValueError('pending_conflict')
    else:
        save(path, pending)
    return {'round':state['index']+1, 'input_sha256':pending['input_sha256'], 'payload':payload}

def accept(run, state, output, raw_bytes, input_sha):
    lock = acquire(run)
    try:
        return accept_locked(run,state,output,raw_bytes,input_sha)
    finally:
        lock.unlink(missing_ok=True)

def accept_locked(run, state, output, raw_bytes, input_sha):
    pending = strict((run/'pending.json').read_bytes())
    if pending['index'] != state['index'] or pending['input_sha256'] != input_sha:
        raise ValueError('answer_not_bound_to_current_input')
    records, dates = validate(output, pending['payload'], state['seen_records'], state['first_dates'])
    round_dir = run/'rounds'/f'{state["index"]+1:03d}'
    if (round_dir/'receipt.json').exists():
        raise ValueError('round_already_accepted')
    receipt = {'round':state['index']+1, 'input_sha256':input_sha,
         'output_sha256':hashlib.sha256(encoded(output)).hexdigest(),'submitted_at_utc':now(),'valid':True,
         'usage':None,'billed_usd':None,
         'contract_sha256':hashlib.sha256((BASE/'ANGLE_CONTRACT_V2.md').read_bytes()).hexdigest(),
         'schema_sha256':hashlib.sha256((BASE/'angle_output_schema_v2.json').read_bytes()).hexdigest()}
    next_state = dict(state,index=state['index']+1,private_state=output['private_state'],seen_records=records,seen_record_ids=list(records),first_dates=dates)
    commit = {'input':pending['payload'],'output':output,'receipt':receipt,'next_state':next_state}
    # This one atomic file is authoritative; load() can finish materialization
    # if a process stops between the round receipt and progress update.
    save(round_dir/'commit.json',commit)
    finish_commit(run,commit)
    state.update(next_state)
    (run/'pending.json').unlink()
    return {'status':'ACCEPTED','round':state['index'],'total_rounds':state['rounds']}

def submit(run, state, path, input_sha):
    raw = path.read_bytes()
    try:
        pending = strict((run/'pending.json').read_bytes())
        if path.stat().st_mtime < datetime.fromisoformat(pending['released_at_utc']).timestamp():
            raise ValueError('answer_file_predates_input')
        if len(raw) > 256000:
            raise ValueError('response_byte_limit')
        envelope = strict(raw)
        if set(envelope) != {'input_sha256','answer'} or envelope['input_sha256'] != input_sha:
            raise ValueError('submitted_content_not_bound_to_input')
        return accept(run,state,envelope['answer'],encoded(envelope['answer']),input_sha)
    except (ValueError,jsonschema.ValidationError) as exc:
        stamp = now().replace(':','-')
        save(run/'rejections'/f'{stamp}.json', {'round':state['index']+1,'reason':str(exc),'answer_sha256':hashlib.sha256(raw).hexdigest()})
        (run/'rejections'/f'{stamp}.output.json').write_bytes(raw)
        raise

def replay(run, count, contestant, phase='tuning'):
    chunks, state = init(run,count,contestant,phase)
    sys.path.insert(0,str(ROOT/'src'))
    if contestant == 'code':
        from labflybain.code_angles_v2 import CodeAnglesV2
        engine = CodeAnglesV2()
    else:
        from labflybain.fly_angles_v2 import FlyAnglesV2
        engine = FlyAnglesV2()
    process = psutil.Process()
    samples=[]
    start=time.perf_counter()
    cpu_start=time.process_time()
    for chunk in chunks:
        for relative,expected in state['source_hashes'].items():
            if hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() != expected:
                raise ValueError('frozen_source_changed')
        released=next_input(run,chunks,state)
        tick_start=time.perf_counter()
        output=engine.process_tick(chunk)
        accept(run,state,output,encoded(output),released['input_sha256'])
        samples.append({'round':state['index'],'tick_wall_s':time.perf_counter()-tick_start,
                        'rss_bytes':process.memory_info().rss,'emissions':len(output['discoveries']),
                        'omitted_candidate_versions':getattr(engine,'last_omitted_count',None)})
    latest={}
    for path in sorted((run/'rounds').glob('*/output.json')):
        for item in strict(path.read_bytes())['discoveries']:
            latest[item['discovery_id']]=item
    summary={'mode':state['mode'],'contestant':contestant,'accepted_rounds':state['index'],
        'raw_records':len(state['seen_records']),'candidate_angles':len(latest),
        'emissions':sum(s['emissions'] for s in samples), 'wall_seconds':time.perf_counter()-start,
        'cpu_seconds':time.process_time()-cpu_start,'peak_sampled_rss_bytes':max(s['rss_bytes'] for s in samples),
        'resource_scope':'replay plus validation/file I/O; imports/startup and between-tick RSS peaks excluded',
        'inference_tokens':0,'billed_usd':None,'editor_accepted_angles':None,
        'state_counts':{name:sum(c['state']==name for c in latest.values()) for name in ('WATCH','SIGNAL')},
        'feed_sha256':FEED_SHA,'completed_at_utc':now()}
    save(run/'resource-samples.json',samples)
    save(run/'discovery-index.json',list(latest.values()))
    save(run/'summary.json',summary)
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['init','next','submit','status','replay'])
    parser.add_argument('--run',required=True)
    parser.add_argument('--rounds',type=int,default=8)
    parser.add_argument('--contestant',choices=['code','fly','luna'],default='luna')
    parser.add_argument('--phase',choices=['tuning','round2'],default='tuning')
    parser.add_argument('--answer',type=Path)
    parser.add_argument('--input-sha256')
    args=parser.parse_args()
    if not args.run or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in args.run):
        raise ValueError('invalid_run_name')
    run=(WORKSPACE/'artifacts/round2-v2' if args.phase == 'round2' else ARTIFACTS)/args.run
    if args.action=='init':
        _,state=init(run,args.rounds,args.contestant,args.phase)
        result={'status':'READY','run_directory':str(run),'rounds':state['rounds']}
    elif args.action=='replay':
        if args.contestant=='luna':
            raise ValueError('luna_requires_clean_normal_session')
        result=replay(run,args.rounds,args.contestant,args.phase)
    else:
        chunks,state=load(run)
        if args.action=='next':
            result=next_input(run,chunks,state)
        elif args.action=='submit':
            if not args.answer or not args.input_sha256:
                parser.error('submit requires --answer and --input-sha256')
            result=submit(run,state,args.answer,args.input_sha256)
        else:
            result={'status':'COMPLETE' if state['index']==state['rounds'] else 'READY',
                    'accepted_rounds':state['index'],'total_rounds':state['rounds'],'run_directory':str(run)}
    print(encoded(result).decode('utf-8'),end='')

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    main()
