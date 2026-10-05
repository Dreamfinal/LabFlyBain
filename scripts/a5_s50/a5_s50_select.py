"""Frozen §6 objective/selection, dev evaluator only; no controller import."""
import bisect
import hashlib
import json
from pathlib import Path
import sys

MATERIAL = ('F02', 'F03', 'F04', 'F06', 'F07', 'F10', 'F11')
STABLE = tuple(f'F{i:02d}' for i in range(1, 13))

def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()

def threshold_candidates(scores):
    ordered = sorted(scores)
    if not ordered:
        raise ValueError('no observed scores')
    m = len(ordered)
    positions = [j * (m - 1) // 127 for j in range(128)]
    return sorted({0.0, ordered[-1] + 1.0, *(ordered[i] for i in positions)}), positions

def prepare_run(scores, label):
    assert label['split'] == 'dev'
    stable = sorted(scores[k] for lo, hi in label['stable_repeat_ranges'] +
                    label['stable_nuisance_ranges'] for k in range(lo, hi + 1))
    onsets = []
    for onset in label['material_onsets']:
        k = onset['k'] if isinstance(onset, dict) else onset
        deadlines = []
        for tick in range(k, min(k + 4, 1024)):
            if scores[tick] is None:
                continue
            # Known score entries used here are OBS except the F09 SILENCE
            # runs, which have no material onsets and are never in this path.
            prefix = sorted(x for x in scores[(tick // 64) * 64:tick] if x is not None)
            deadlines.append((scores[tick], prefix))
        onsets.append(deadlines)
    return {'family': label['family'], 'stable': stable, 'onsets': onsets,
            'weight': label['quality_weight']}

def objective(runs, theta):
    counts = {family: {'onsets': 0, 'requests_hit': 0, 'deliveries_hit': 0,
                       'stable_ticks': 0, 'false_requests': 0}
              for family in STABLE}
    for run in runs:
        if not run['weight']:
            continue
        row = counts[run['family']]
        row['stable_ticks'] += len(run['stable'])
        row['false_requests'] += len(run['stable']) - bisect.bisect_right(run['stable'], theta)
        for deadlines in run['onsets']:
            row['onsets'] += 1
            row['requests_hit'] += any(score > theta for score, _ in deadlines)
            # First four requests per fixed window, no queue/carryover.
            row['deliveries_hit'] += any(score > theta and
                len(prefix) - bisect.bisect_right(prefix, theta) < 4
                for score, prefix in deadlines)
    r = sum(counts[f]['requests_hit'] / counts[f]['onsets'] for f in MATERIAL) / 7.0
    l = sum(counts[f]['deliveries_hit'] / counts[f]['onsets'] for f in MATERIAL) / 7.0
    q = sum(counts[f]['false_requests'] / counts[f]['stable_ticks'] for f in STABLE) / 12.0
    j = (r + l + 1.0 - q) / 3.0
    qualified = r >= 0.90 and l >= 0.80 and q <= 0.05
    return {'theta': theta, 'theta_hex': theta.hex(), 'R': r, 'L': l, 'Q': q, 'J': j,
            'qualified': qualified, 'families': counts}

def ranking(candidate):
    return (-candidate['J'], candidate['Q'], -candidate['L'], -candidate['R'],
            -candidate['theta'])

def select(candidates):
    qualified = [c for c in candidates if c['qualified']]
    return min(qualified or candidates, key=ranking), bool(qualified)

def main(root):
    sys.path.insert(0, str(root / 'code'))
    from a5_s50_probe import verify
    verify(root)  # same process, before labels/search
    out = root / 'out'
    marker = out / 'single-selection-started.json'
    with marker.open('xb') as stream:
        stream.write(canonical({'single_cycle': True, 'no_retry': True}))
    labels = [json.loads(x) for x in (root / 'inputs/labels.jsonl').read_bytes().splitlines()]
    mapping = json.loads((root / 'inputs/mapping.json').read_bytes())
    score_manifest = json.loads((root / 'inputs/scores/manifest.json').read_bytes())
    assert len(score_manifest['configs'])==1 and score_manifest['configs'][0]['parameters']==[.05,.01]
    all_candidates = []
    config_summary = []
    for config in score_manifest['configs']:
        score_file = root / 'inputs/scores' / config['file']
        data = score_file.read_bytes()
        assert hashlib.sha256(data).hexdigest() == config['sha256']
        rows = [json.loads(line) for line in data.splitlines()]
        assert len(rows) == 336
        runs, observations = [], []
        for row, entry in zip(rows, mapping):
            assert row['file'] == entry['file']
            label = labels[entry['label_index']]
            scores = [None if x is None else float.fromhex(x) for x in row['scores']]
            # SILENCE contributes to recurrence but not candidate/order stats or requests.
            obs = [x if kind == 'OBS' else None for x, kind in zip(scores, row['kinds'])]
            observations.extend(x for x in obs if x is not None)
            runs.append(prepare_run(obs, label))
        candidates, positions = threshold_candidates(observations)
        evidence = []
        for theta in candidates:
            item = objective(runs, theta)
            item['parameters'] = config['parameters']
            item['config_index'] = config['index']
            evidence.append(item)
        all_candidates.extend(evidence)
        best, qualified = select(evidence)
        name = f"objectives-{config['index']:02d}.json"
        content = canonical({'parameters': config['parameters'], 'M': len(observations),
                             'order_statistic_positions': positions, 'candidates': evidence})
        with (out / name).open('xb') as stream: stream.write(content)
        config_summary.append({'index': config['index'], 'parameters': config['parameters'],
                               'candidate_count': len(evidence), 'qualified_count': sum(c['qualified'] for c in evidence),
                               'best': best, 'evidence': name, 'evidence_sha256': hashlib.sha256(content).hexdigest()})
    chosen, qualified = select(all_candidates)
    result = {'contestant': 'A5-Fly-AL2020-PN24-V1', 'protocol': 'A5_PROTOCOL_V1',
              'status': 'CALIBRATION_QUALIFIED' if qualified else 'CALIBRATION_UNQUALIFIED',
              'selected': chosen, 'configs': config_summary, 'config_count': 1,
              'candidate_count': len(all_candidates), 'qualified_count': sum(c['qualified'] for c in all_candidates),
              'single_cycle': True, 'locked_access': False}
    with (out / 'selection.json').open('xb') as stream: stream.write(canonical(result))

if __name__ == '__main__':
    root = Path(sys.argv[1])
    try:
        main(root)
    except BaseException:
        import traceback
        (root / 'out/error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
