"""Read-only post-freeze dev evidence verification; never chooses/tunes a config.

Independent full causal scheduler for the already selected baseline, and
deterministic replay/guard/jitter checks. No generator or locked file reads.
"""
import argparse
import gzip
import hashlib
import json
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
    repo=Path(__file__).resolve().parents[1]
    for relative,expected in seal['acceptance_sources'].items():
        assert pin(repo/relative)=={key:expected[key] for key in ('bytes','sha256')}
    for relative,expected in preflight['sources'].items():
        assert pin(root/relative)==expected
    for relative,expected in seal['metadata_pins'].items():
        assert pin(root/relative)==expected
    for name,expected in seal['transferred_pins'].items():
        assert pin(root/'evaluator/inputs/scores'/name)==expected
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
    assert len(configs) == 32 and [x['index'] for x in configs] == list(range(32))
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
    for suffix in ('a', 'b'):
        h = hashlib.sha256()
        with gzip.open(scored / f'diagnostics-{suffix}.jsonl.gz', 'rb') as f:
            for chunk in iter(lambda: f.read(1024*1024), b''): h.update(chunk)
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
        candidates.extend(objective['candidates'])
    qualified = [c for c in candidates if c['R'] >= .90 and c['L'] >= .80 and c['Q'] <= .05]
    best = sorted(qualified or candidates, key=lambda c: (-c['J'],c['Q'],-c['L'],-c['R'],-c['theta'],tuple(c['parameters'])))[0]
    assert best == chosen
    assert bool(qualified) == (selection['status'] == 'CALIBRATION_QUALIFIED')
    result = {'status': 'PASS', 'scope': 'dev-only post-freeze verification; no new tuning',
              'score_replays_byte_identical': True, 'intrinsic_state_hash': statehash,
              'full_quality_replay_sha256': qualityhash, 'source_change_after_calibration': False,
              'all32_numeric_violations': 0, 'selected_full_scheduler_objective_matches': True,
              'qualification_and_all_tie_breakers_match': True, 'jitter_twins_pass': jitter_checks,
              'all32_threshold_pools_rederived': True, 'resource_ceiling_acceptance_gate': 'PASS',
              'silence_requests': silence_requests, 'unknown_compliance_violations': unknown_violations,
              'primary_dev_requests': requests_total, 'primary_dev_grants': grants_total,
              'primary_dev_denied': denied_total, 'nonstable_requests': settling_requests,
              'initial_recall': {'hits': initial_hit, 'denominator': initial_total},
              'gap_reappearances': reappearances, 'families': counts,
              'runtime_numeric_preflight': replay_a['numeric_preflight'],
              'timing_scope': 'S40 diagnostics only; Windows CPU accounting quantized; no speed/locked resource claim'}
    return result

if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root', type=Path)
    p.add_argument('output', type=Path)
    args=p.parse_args()
    result=verify(args.root)
    with args.output.open('xb') as f: f.write(canonical(result))
    print(json.dumps({k:v for k,v in result.items() if k not in ('families','gap_reappearances')},sort_keys=True))
