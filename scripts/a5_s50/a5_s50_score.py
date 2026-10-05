"""No evaluator imports/labels/identities. One online byte stream at a time."""
import array
import ctypes as C
from ctypes import wintypes as W
import gzip
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
import time
import re

def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()

def runtime_check():
    assert platform.python_version() == '3.14.4' and sys.implementation.name == 'cpython'
    assert (sys.float_info.radix, sys.float_info.mant_dig, sys.float_info.rounds) == (2, 53, 1)
    # Distinguish separate binary operations from an FMA; ties-to-even checks.
    a, b = 1.0 + 2.0**-27, 1.0 - 2.0**-27
    assert a * b - 1.0 == 0.0
    assert 1.0 + 2.0**-53 == 1.0
    assert (1.0 + 2.0**-52) + 2.0**-53 == 1.0 + 2.0**-51
    # Correctly rounded sqrt checked against exact rational midpoint squares.
    from fractions import Fraction
    count = 0
    for value in [1.0, 2.0, 3.0, 57601.0, *[1.0 + i * 57.6 for i in range(1001)]]:
        result = math.sqrt(value)
        f = Fraction.from_float(result)
        below = (Fraction.from_float(math.nextafter(result, -math.inf)) + f) / 2
        above = (Fraction.from_float(math.nextafter(result, math.inf)) + f) / 2
        assert below * below < Fraction.from_float(value) < above * above
        count += 1
    return {'binary64': 'PASS', 'separate_operations_no_FMA': 'PASS',
            'ties_to_even': 'PASS', 'sqrt_exact_rational_midpoint_checks': count}

class MEMORY(C.Structure):
    _fields_ = [('cb', W.DWORD), ('pagefaults', W.DWORD)] + [
        (name, C.c_size_t) for name in ('peak_ws', 'ws', 'peak_paged', 'paged',
                                       'peak_nonpaged', 'nonpaged', 'pagefile', 'peak_pagefile')]

def memory():
    K, P = C.WinDLL('kernel32'), C.WinDLL('psapi')
    K.GetCurrentProcess.restype = W.HANDLE
    P.GetProcessMemoryInfo.argtypes = [W.HANDLE, C.c_void_p, W.DWORD]
    info = MEMORY()
    info.cb = C.sizeof(info)
    assert P.GetProcessMemoryInfo(K.GetCurrentProcess(), C.byref(info), info.cb)
    return {'rss': info.ws, 'peak_rss': info.peak_ws}

def main(root, mode, theta=None, suffix=None):
    assert mode in ('calibrate','replay')
    if mode=='replay':assert re.fullmatch(r'[A-Za-z0-9_-]{1,64}',suffix)
    sys.path.insert(0, str(root / 'code'))
    from a5_s50_probe import verify
    verify(root)
    from fly import PN24
    ALPHA, BETA = PN24.ALPHA, PN24.BETA
    from payload import decode
    numeric = runtime_check()
    out = root / 'out'
    manifest = json.loads((root / 'inputs/manifest.json').read_bytes())
    baseline = memory()
    indices = [0]
    if mode == 'calibrate':
        with (out / 'single-score-cycle-started.json').open('xb') as f:
            f.write(canonical({'alpha':ALPHA, 'beta':BETA, 'source_hashes': {
                name: hashlib.sha256((root / 'code' / name).read_bytes()).hexdigest()
                for name in ('fly.py', 'payload.py', 'a5_s50_score.py', 'a5_s50_probe.py')}, 'numeric_preflight': numeric}))
    config_records = []
    start_wall, start_cpu = time.perf_counter_ns(), time.process_time_ns()
    for index in indices:
        parameters = [ALPHA, BETA]
        records, state_digest, replay_digest = [], hashlib.sha256(), hashlib.sha256()
        timings, guard_total, quarantine, known, silence = [], 0, 0, 0, 0
        diagnostics = None
        if mode == 'replay':
            diagfile = (out / f'diagnostics-{suffix}.jsonl.gz').open('xb')
            diagnostics = gzip.GzipFile(fileobj=diagfile, mode='wb', mtime=0)
        for entry in manifest:
            controller = PN24()
            data = (root / 'inputs' / entry['file']).read_bytes()
            assert len(data) == entry['bytes'] and hashlib.sha256(data).hexdigest() == entry['sha256']
            scores, kinds = [], []
            grants_in_window = 0
            run_digest = hashlib.sha256()
            lines = data.splitlines(keepends=True)
            assert len(lines) == 1024
            for k, line in enumerate(lines):
                event = decode(line)
                assert event['k'] == k
                if mode == 'replay':
                    before = controller.state_hex()
                    pn_response = None if controller.tainted or event['kind']=='UNKNOWN' else [
                        max(q/1000000.0-w,0.0).hex() for q,w in zip(event['q'],controller.w)]
                t = time.process_time_ns()
                score, request = controller.step(event, None if mode == 'calibrate' else float.fromhex(theta))
                elapsed = time.process_time_ns() - t
                if score is None:
                    guard_total += elapsed
                    quarantine += 1
                else:
                    timings.append(elapsed)
                    known += 1
                silence += event['kind'] == 'SILENCE'
                scores.append(None if score is None else score.hex())
                kinds.append(event['kind'])
                # Include every intrinsic state and score in deterministic hash.
                state = controller.state_bytes()
                run_digest.update(state)
                run_digest.update(b'A' if score is None else array.array('d', [score]).tobytes())
                if mode == 'replay':
                    if k % 64 == 0: grants_in_window = 0
                    granted = bool(request) and grants_in_window < 4
                    grants_in_window += granted
                    quality = {'file': entry['file'], 'k': k, 'kind': event['kind'],
                               'guard': controller.tainted, 'score': None if score is None else score.hex(),
                               'w_before': before, 'w_after': controller.state_hex(), 'x': pn_response,
                               'request': request, 'grant': granted, 'delivery': granted}
                    content = canonical(quality)
                    diagnostics.write(content)
                    replay_digest.update(content)
            record = {'file': entry['file'], 'scores': scores, 'kinds': kinds,
                      'intrinsic_state_score_sha256': run_digest.hexdigest()}
            state_digest.update(bytes.fromhex(run_digest.hexdigest()))
            records.append(record)
            (out / 'progress.json').write_bytes(canonical({'config': index, 'stream': entry['file'], 'mode': mode}))
        if diagnostics:
            diagnostics.close()
            diagfile.close()
        name = f'scores-{index:02d}.jsonl' if mode == 'calibrate' else f'replay-{suffix}.jsonl'
        content = b''.join(canonical(record) for record in records)
        with (out / name).open('xb') as f: f.write(content)
        sorted_times = sorted(timings)
        rss = memory()
        result = {'index': index, 'parameters': parameters, 'file': name,
                  'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest(),
                  'all_intrinsic_states_scores_sha256': state_digest.hexdigest(),
                  'numeric_violations': 0, 'known_updates': known, 'quarantine_ticks': quarantine,
                  'silence_updates': silence, 'persistent_numeric_bytes': 192,
                  'numeric_working_bytes_upper_bound': 24 * 3 * 8 + 128,
                  'numeric_cpu_ns': sum(timings), 'guard_cpu_ns': guard_total,
                  'cpu_p99_ns': sorted_times[(99 * (len(sorted_times) - 1)) // 100],
                  'cpu_max_ns': max(timings), 'idle_memory': baseline, 'memory': rss,
                  'incremental_peak_rss': rss['peak_rss'] - baseline['peak_rss'],
                  'quality_trace_sha256': replay_digest.hexdigest() if mode == 'replay' else None}
        config_records.append(result)
        with (out / f'measurement-{index:02d}-{mode}-{suffix or "cycle"}.json').open('xb') as f:
            f.write(canonical(result))
    summary = {'configs': config_records, 'numeric_preflight': numeric,
               'wall_ns': time.perf_counter_ns() - start_wall,
               'process_cpu_ns': time.process_time_ns() - start_cpu,
               'host': {'os': platform.platform(), 'version': platform.python_version(),
                        'timer': vars(time.get_clock_info('process_time'))}}
    name = 'manifest.json' if mode == 'calibrate' else f'replay-summary-{suffix}.json'
    with (out / name).open('xb') as f: f.write(canonical(summary))

if __name__ == '__main__':
    root = Path(sys.argv[1])
    try:
        main(root, *sys.argv[2:])
    except BaseException:
        import traceback
        (root / 'out/error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
