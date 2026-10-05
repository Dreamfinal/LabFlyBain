"""Independent offline reconstruction of synthetic clock/isolation evidence.

Reads only a timer-probe stage, never original contestant/label/locked files.
Does not import the timer worker, its statistics helper or any contestant.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path


def verify(stage):
    aggregate = json.loads((stage / 'timer-resolution.json').read_bytes())
    assert aggregate['scope'] == 'five fresh synthetic clock probes, NOT S70 controller repetitions'
    assert aggregate['timer_prerequisite'] == 'BLOCKED'
    for key in ('S60_exit_PASS', 'S70_execution', 'controller_execution',
                'locked_contents_opened', 'cost_advantage_claim'):
        assert aggregate[key] is False
    assert len(aggregate['reports']) == len(aggregate['processes']) == 5
    all_pids, records, total_rows, denied = set(), [], 0, 0
    for i, (report, launch) in enumerate(zip(aggregate['reports'], aggregate['processes'])):
        actual = json.loads((stage / f'launch-{i}.json').read_bytes())
        assert actual == launch and launch['repetition'] == i and launch['exit_code'] == 0
        assert launch['capabilities'] == [] and launch['inherited_handles'] is False
        assert launch['job_active_process_limit'] == 1
        mask = launch['affinity_mask']
        assert mask > 0 and mask & (mask - 1) == 0
        assert report['pid'] == launch['pid'] and report['affinity_mask'] == mask
        assert report['pid'] not in all_pids
        all_pids.add(report['pid'])
        assert report['version'] == '3.14.4'
        assert report['clock']['implementation'] == 'GetProcessTimes()'
        folder = stage / f'probe-{i}/out'
        assert json.loads((folder / 'timer-report.json').read_bytes()) == report
        raw = gzip.decompress((folder / 'raw-clock.json.gz').read_bytes())
        assert hashlib.sha256(raw).hexdigest() == report['raw_decompressed_sha256']
        data = json.loads(raw)
        assert data['schema'] == ['cpu_before', 'cpu_after', 'wall_before', 'wall_after']
        assert set(data['groups']) == set(report['descriptions']) == {
            'adjacent_reads', 'synthetic_24_operations', 'synthetic_240_operations',
            'synthetic_2400_operations', 'narrow_intervals_with_excluded_work'}
        positive, over_wall, rows_this_process = [], 0, 0
        for name, rows in data['groups'].items():
            assert rows and all(len(row) == 4 for row in rows)
            assert all(all(type(x) is int and x >= 0 for x in row) for row in rows)
            assert all(row[0] <= row[1] and row[2] <= row[3] for row in rows)
            assert all(rows[j-1][1] <= rows[j][0] and rows[j-1][3] <= rows[j][2]
                       for j in range(1, len(rows)))
            if name.startswith('synthetic_'): assert len(rows) == 4096
            if name == 'narrow_intervals_with_excluded_work': assert len(rows) == 1024
            values = [after - before for before, after, _, _ in rows]
            nonzero = [v for v in values if v]
            ordered_positive = sorted(nonzero)
            ordered = sorted(values)
            outside = sum((row[1] - row[0]) > (row[3] - row[2]) for row in rows)
            expected = {
                'samples': len(rows), 'zero_readings': values.count(0),
                'raw_sum_ns': sum(values),
                'raw_p99_ns': ordered[(len(ordered) - 1) * 99 // 100],
                'raw_max_ns': max(values),
                'positive_delta_gcd_ns': math.gcd(*nonzero) if nonzero else None,
                'min_positive_delta_ns': min(nonzero) if nonzero else None,
                'positive_delta_p99_ns': ordered_positive[(len(ordered_positive) - 1) * 99 // 100]
                if nonzero else None,
                'histogram_ns': {str(k): v for k, v in sorted(Counter(values).items())},
                'cpu_delta_exceeds_enclosing_wall_count': outside,
                'interpretation': 'raw timer diagnostics, not qualified per-tick CPU costs',
            }
            assert expected == report['descriptions'][name], (i, name)
            positive.extend(nonzero)
            over_wall += outside
            rows_this_process += len(rows)
        assert positive and min(positive) > 10_000_000 and over_wall > 0
        guard = report['readiness']
        assert guard['timer_prerequisite'] == 'BLOCKED'
        assert guard['S60_exit_PASS'] is False and guard['zero_means_zero_cpu_work'] is False
        for field in ('qualified_cpu_p99_ns', 'qualified_cpu_max_ns',
                      'qualified_numeric_cpu_per_tick_ns'):
            assert guard[field] is None
        proof = json.loads((stage / f'isolation-{launch["pid"]}.json').read_bytes())
        isolation = json.loads((folder / 'isolation.json').read_bytes())
        config = json.loads((stage / f'probe-{i}/probe-config.json').read_bytes())
        expected_denials = [{'path': str(Path(item['path'])), 'operation': op, 'winerror': 5}
                           for item in config['forbidden']
                           for op in (('open', 'list') if item['directory'] else ('open',))]
        assert proof['denied'] == expected_denials
        assert proof['token_is_appcontainer'] and isolation['token_is_appcontainer']
        assert len(isolation['denied']) == len(proof['denied'])
        for j, row in enumerate(isolation['denied']):
            assert row == {'probe_index': j, 'operation': proof['denied'][j]['operation'], 'winerror': 5}
        for key in ('probe_metadata_native_denied_after_bootstrap',
                    'host_proof_native_denied', 'host_release_channel_native_write_denied'):
            assert isolation[key] is True
        denied += len(proof['denied'])
        total_rows += rows_this_process
        records.append({'pid': report['pid'], 'raw_rows_checked': rows_this_process,
                        'min_positive_delta_ns': min(positive),
                        'positive_delta_gcd_ns': math.gcd(*positive),
                        'cpu_delta_exceeds_enclosing_wall_count': over_wall,
                        'native_denials': len(proof['denied'])})
    return {'status': 'PASS', 'meaning': 'blocked timer evidence independently reconstructed',
            'fresh_processes': 5, 'raw_rows_checked': total_rows, 'native_denials': denied,
            'processes': records, 'S60_exit_PASS': False, 'S70_execution': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    result = verify(args.stage)
    with args.output.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(result, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(json.dumps(result, sort_keys=True))
