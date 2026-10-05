"""Read-only post-freeze dev evidence verification; never chooses/tunes a config.

Independent full causal scheduler for the already selected baseline, and
deterministic replay/guard/jitter checks. No generator or locked file reads.
"""
import argparse
import gzip
import hashlib
import json
import struct
from pathlib import Path

def canonical(x):
    return (json.dumps(x, sort_keys=True, separators=(',', ':')) + '\n').encode()

def pin(path):
    data = path.read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def rows(path):
    return [json.loads(x) for x in path.read_bytes().splitlines()]

def verify(root):
    preflight=json.loads((root/'preflight.json').read_bytes())
    seal=json.loads((root/'handoff-seal.json').read_bytes())
    assert seal['status']=='PASS' and seal['before_selection']
    assert pin(root/'acceptance-source-freeze.json')==seal['acceptance_source_freeze']
    repo=Path(__file__).resolve().parents[2]
    protocol=preflight['protocol']
    assert pin(repo/protocol['path'])=={'bytes':protocol['byte_count'],'sha256':protocol['sha256']}
    for relative,expected in seal['acceptance_sources'].items():
        assert pin(repo/relative)=={key:expected[key] for key in ('bytes','sha256')}
    for relative,expected in preflight['sources'].items():
        assert pin(root/relative)==expected
    for relative,expected in seal['metadata_pins'].items():
        assert pin(root/relative)==expected
    for name,expected in seal['transferred_pins'].items():
        assert pin(root/'evaluator/inputs/scores'/name)==expected
    for relative,expected in preflight['immutable_Code_source_pins'].items():
        assert pin(repo/relative)=={k:expected[k] for k in ('bytes','sha256')}
    scored = root / 'scorer/out'
    evaluated = root / 'evaluator/out'
    selection = json.loads((evaluated / 'selection.json').read_bytes())
    chosen = selection['selected']
    calibration = scored / f"scores-{chosen['config_index']:02d}.jsonl"
    expected = pin(calibration)
    assert pin(scored / 'replay-a.jsonl') == expected == pin(scored / 'replay-b.jsonl')
    replay_a = json.loads((scored / 'replay-summary-a.json').read_bytes())
    replay_b = json.loads((scored / 'replay-summary-b.json').read_bytes())
    configs = json.loads((scored / 'manifest.json').read_bytes())['configs']
    assert len(configs)==1 and configs[0]['index']==0 and configs[0]['parameters']==[.05,.01]
    for config in configs:
        assert pin(scored / config['file']) == {key: config[key] for key in ('bytes', 'sha256')}
        assert config['numeric_violations'] == 0
    statehash = configs[chosen['config_index']]['all_intrinsic_states_scores_sha256']
    for replay in (replay_a, replay_b):
        assert replay['configs'][0]['all_intrinsic_states_scores_sha256'] == statehash
        measurement=replay['configs'][0]
        assert measurement['numeric_violations']==0
        assert measurement['cpu_p99_ns']<=10000000 and measurement['cpu_max_ns']<=100000000
        assert measurement['incremental_peak_rss']<=128*1024*1024
    qualityhash = replay_a['configs'][0]['quality_trace_sha256']
    assert qualityhash == replay_b['configs'][0]['quality_trace_sha256']
    entries=preflight['dev_streams']
    assert len(entries)==336 and [e['file'] for e in entries]==[f'{i:03d}.jsonl' for i in range(336)]
    diagnostic_rows=0
    score_rows={r['file']:r for r in rows(calibration)}
    assert len(score_rows)==336
    for suffix in ('a', 'b'):
        h = hashlib.sha256()
        with gzip.open(scored / f'diagnostics-{suffix}.jsonl.gz', 'rb') as f:
            for entry in entries:
                payload=root/'scorer/inputs'/entry['file']
                assert pin(payload)=={k:entry[k] for k in ('bytes','sha256')}
                events=rows(payload)
                assert len(events)==1024
                weights=[0.0]*24;tainted=False;used=0;state_digest=hashlib.sha256()
                for tick,event in enumerate(events):
                    line=f.readline();assert line
                    h.update(line);row=json.loads(line);diagnostic_rows+=1
                    assert set(row)=={'file','k','kind','guard','score','w_before','w_after','x','request','grant','delivery'}
                    assert row['file']==entry['file'] and row['k']==tick and row['kind']==event['kind']
                    assert row['w_before']=={'w':[v.hex() for v in weights]}
                    tainted=tainted or event['kind']=='UNKNOWN'
                    assert row['guard']==tainted
                    if tainted:
                        assert row['x'] is None and row['score'] is None and row['request'] is None
                    else:
                        responses=[];total=0.0
                        for q,w in zip(event['q'],weights):
                            delta=q/1000000.0-w
                            x=delta if delta>0.0 else 0.0
                            responses.append(x);total=total+x
                        r=total/240.0
                        assert row['x']==[v.hex() for v in responses] and row['score']==r.hex()
                        assert row['request']==(event['kind']=='OBS' and r>float.fromhex(chosen['theta_hex']))
                        new=[]
                        for w,x in zip(weights,responses):
                            decayed=(1.0-.01)*w;increment=.05*x
                            new.append(decayed+increment)
                        weights=new
                    assert row['w_after']=={'w':[v.hex() for v in weights]}
                    assert row['score']==score_rows[entry['file']]['scores'][tick]
                    assert row['kind']==score_rows[entry['file']]['kinds'][tick]
                    state_digest.update(struct.pack('<24d',*weights))
                    state_digest.update(b'A' if row['score'] is None else struct.pack('<d',float.fromhex(row['score'])))
                    if tick%64==0:used=0
                    grant=bool(row['request']) and used<4
                    used+=grant
                    assert row['grant']==grant and row['delivery']==grant
                assert state_digest.hexdigest()==score_rows[entry['file']]['intrinsic_state_score_sha256']
            assert f.read(1)==b'', 'extra diagnostic rows'
        assert h.hexdigest() == qualityhash
    labels = rows(root / 'evaluator/inputs/labels.jsonl')
    mapping = json.loads((root / 'evaluator/inputs/mapping.json').read_bytes())
    records = rows(calibration)
    lookup = {}
    counts = {f'F{i:02d}': {'onsets': 0, 'requests_hit': 0, 'deliveries_hit': 0,
                           'stable_ticks': 0, 'false_requests': 0} for i in range(1,13)}
    requests_total = grants_total = denied_total = 0
    silence_requests = unknown_violations = initial_hit = initial_total = 0
    settling_requests = 0
    reappearances = {str(g): {'onsets': 0, 'requests_hit': 0, 'deliveries_hit': 0} for g in (1,16,64,256)}
    jitter_checks = 0
    theta = float.fromhex(chosen['theta_hex'])
    # An independent full scheduler audits every recorded objective, not only
    # the winner; this verifies frozen evidence and never starts a new cycle.
    primary=[]
    for record,mapped in zip(records,mapping):
        label=labels[mapped['label_index']]
        if not label['quality_weight']:continue
        values=[None if value is None or kind!='OBS' else float.fromhex(value)
                for value,kind in zip(record['scores'],record['kinds'])]
        stable=[k for lo,hi in label['stable_repeat_ranges']+label['stable_nuisance_ranges']
                for k in range(lo,hi+1)]
        primary.append((values,label,stable))
    def independent_objective(threshold):
        family_counts={f'F{i:02d}':dict(onsets=0,requests_hit=0,deliveries_hit=0,
                                      stable_ticks=0,false_requests=0) for i in range(1,13)}
        for values,label,stable in primary:
            requests=[v is not None and v>threshold for v in values]
            grants=[];used=0
            for tick,req in enumerate(requests):
                if tick%64==0:used=0
                granted=req and used<4
                used+=granted;grants.append(granted)
            row=family_counts[label['family']]
            row['stable_ticks']+=len(stable)
            row['false_requests']+=sum(requests[k] for k in stable)
            for onset in label['material_onsets']:
                k=onset['k'];row['onsets']+=1
                row['requests_hit']+=any(requests[k:k+4])
                row['deliveries_hit']+=any(grants[k:k+4])
        r=sum(family_counts[f]['requests_hit']/family_counts[f]['onsets']
              for f in ('F02','F03','F04','F06','F07','F10','F11'))/7.0
        l=sum(family_counts[f]['deliveries_hit']/family_counts[f]['onsets']
              for f in ('F02','F03','F04','F06','F07','F10','F11'))/7.0
        q=sum(family_counts[f]['false_requests']/family_counts[f]['stable_ticks']
              for f in family_counts)/12.0
        return (r,l,q,(r+l+1.0-q)/3.0),family_counts
    for record, mapped in zip(records, mapping):
        label = labels[mapped['label_index']]
        score = [None if x is None else float.fromhex(x) for x in record['scores']]
        request = [c is not None and kind == 'OBS' and c > theta for c, kind in zip(score, record['kinds'])]
        grants = []
        used = 0
        for tick, req in enumerate(request):
            if tick % 64 == 0: used = 0
            grant = req and used < 4
            used += grant
            grants.append(grant)
            silence_requests += record['kinds'][tick] == 'SILENCE' and req
            first_unknown = label['unknown_history_start']
            if first_unknown is not None and tick >= first_unknown:
                unknown_violations += score[tick] is not None or req
        signature = (record['scores'], record['kinds'], record['intrinsic_state_score_sha256'], request, grants)
        key = (label['family'], label['run'])
        if label['member'] == 'regular': lookup[key] = signature
        else:
            assert signature == lookup[key]
            jitter_checks += 1
        if not label['quality_weight']: continue
        requests_total += sum(request)
        grants_total += sum(grants)
        denied_total += sum(req and not grant for req, grant in zip(request, grants))
        initial_total += len(label['initial'])
        initial_hit += sum(any(request[k:k+4]) for k in label['initial'])
        family = counts[label['family']]
        stable_ticks = set(k for lo, hi in label['stable_repeat_ranges'] + label['stable_nuisance_ranges'] for k in range(lo,hi+1))
        family['stable_ticks'] += len(stable_ticks)
        family['false_requests'] += sum(request[k] for k in stable_ticks)
        settling_requests += sum(req and k not in stable_ticks for k, req in enumerate(request))
        for onset in label['material_onsets']:
            k = onset['k']
            family['onsets'] += 1
            family['requests_hit'] += any(request[k:k+4])
            family['deliveries_hit'] += any(grants[k:k+4])
        if label['family'] == 'F09':
            row = reappearances[str((1,16,64,256)[label['run'] % 4])]
            for onset in label['reappearances']:
                k = onset['k']
                row['onsets'] += 1
                row['requests_hit'] += any(request[k:k+4])
                row['deliveries_hit'] += any(grants[k:k+4])
    material = ('F02','F03','F04','F06','F07','F10','F11')
    r = sum(counts[f]['requests_hit']/counts[f]['onsets'] for f in material)/7.0
    l = sum(counts[f]['deliveries_hit']/counts[f]['onsets'] for f in material)/7.0
    q = sum(counts[f]['false_requests']/counts[f]['stable_ticks'] for f in counts)/12.0
    assert (r, l, q, (r+l+1.0-q)/3.0) == tuple(chosen[x] for x in ('R','L','Q','J'))
    assert counts == chosen['families']
    assert silence_requests == unknown_violations == 0 and jitter_checks == 24
    # Independently audit the recorded pool and exact declared total tie order.
    candidates = []
    for config in selection['configs']:
        path = evaluated / config['evidence']
        assert pin(path)['sha256'] == config['evidence_sha256']
        objective = json.loads(path.read_bytes())
        config_rows=rows(scored/f"scores-{config['index']:02d}.jsonl")
        observed=sorted(float.fromhex(score) for row in config_rows
                        for score,kind in zip(row['scores'],row['kinds'])
                        if kind=='OBS' and score is not None)
        assert objective['M']==len(observed)
        assert objective['order_statistic_positions'] == [j*(objective['M']-1)//127 for j in range(128)]
        exact_thresholds=sorted({0.0,observed[-1]+1.0,
                                *[observed[j*(len(observed)-1)//127] for j in range(128)]})
        assert [c['theta'] for c in objective['candidates']]==exact_thresholds
        for candidate in objective['candidates']:
            assert candidate['theta_hex']==candidate['theta'].hex()
            assert candidate['parameters']==config['parameters']
            assert candidate['J']==(candidate['R']+candidate['L']+1.0-candidate['Q'])/3.0
            assert candidate['qualified']==(candidate['R']>=.90 and candidate['L']>=.80 and candidate['Q']<=.05)
            metrics,family_counts=independent_objective(candidate['theta'])
            assert metrics==tuple(candidate[k] for k in ('R','L','Q','J'))
            assert family_counts==candidate['families']
        candidates.extend(objective['candidates'])
    qualified = [c for c in candidates if c['R'] >= .90 and c['L'] >= .80 and c['Q'] <= .05]
    best = sorted(qualified or candidates, key=lambda c: (-c['J'],c['Q'],-c['L'],-c['R'],-c['theta']))[0]
    assert best == chosen
    assert bool(qualified) == (selection['status'] == 'CALIBRATION_QUALIFIED')
    result = {'status': 'PASS', 'scope': 'dev-only post-freeze verification; no new tuning',
              'score_replays_byte_identical': True, 'intrinsic_state_hash': statehash,
              'full_quality_replay_sha256': qualityhash, 'source_change_after_calibration': False,
              'fixed_fly_numeric_violations': 0, 'selected_full_scheduler_objective_matches': True,
              'qualification_and_all_tie_breakers_match': True, 'jitter_twins_pass': jitter_checks,
              'fixed_fly_threshold_pools_rederived': True, 'resource_ceiling_acceptance_gate': 'PASS',
              'all_candidate_objectives_independent_full_scheduler':True,
              'full_quality_semantic_rows_checked':diagnostic_rows,
              'silence_requests': silence_requests, 'unknown_compliance_violations': unknown_violations,
              'primary_dev_requests': requests_total, 'primary_dev_grants': grants_total,
              'primary_dev_denied': denied_total, 'nonstable_requests': settling_requests,
              'initial_recall': {'hits': initial_hit, 'denominator': initial_total},
              'gap_reappearances': reappearances, 'families': counts,
              'runtime_numeric_preflight': replay_a['numeric_preflight'],
              'timing_scope': 'S50 diagnostics only; Windows CPU accounting quantized; no speed/locked resource claim'}
    return result

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('output', type=Path)
    args=p.parse_args()
    result=verify(args.root)
    with args.output.open('xb') as f: f.write(canonical(result))
    print(json.dumps({k:v for k,v in result.items() if k not in ('families','gap_reappearances')},sort_keys=True))
