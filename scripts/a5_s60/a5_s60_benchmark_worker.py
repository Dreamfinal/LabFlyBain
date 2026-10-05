"""One opaque run, shared input/guard/scheduler, separate quality and CPU logs."""
import array
import ctypes as C
from ctypes import wintypes as W
import gzip
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import sys
import time


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()


def main(root, contestant):
    assert platform.python_version() == '3.14.4' and sys.flags.optimize == 0
    assert contestant in ('Code', 'Fly')
    sys.path.insert(0, str(root / 'code'))
    from a5_s50_probe import verify
    verify(root)  # Metadata is revoked before contestant adapters are imported.
    from benchmark import (SharedDecoder, ReliabilityGuard, CausalScheduler,
                           NumericCode, NumericFly, CODE_THRESHOLD, FLY_THRESHOLD)
    from measurement import runtime_check, memory, native_windows_version
    numeric_preflight = runtime_check()
    K = C.WinDLL('kernel32', use_last_error=True)
    K.GetCurrentProcess.restype = W.HANDLE
    K.GetProcessAffinityMask.argtypes = [W.HANDLE, C.POINTER(C.c_size_t), C.POINTER(C.c_size_t)]
    affinity, system = C.c_size_t(), C.c_size_t()
    assert K.GetProcessAffinityMask(K.GetCurrentProcess(), C.byref(affinity), C.byref(system))
    assert affinity.value and affinity.value & (affinity.value - 1) == 0
    K.GetProcessTimes.argtypes = [W.HANDLE, *([C.POINTER(W.FILETIME)] * 4)]
    K.GetProcessTimes.restype = W.BOOL
    created, exited, kernel, user = (W.FILETIME() for _ in range(4))
    assert K.GetProcessTimes(K.GetCurrentProcess(), C.byref(created), C.byref(exited),
                             C.byref(kernel), C.byref(user))
    creation_time = (created.dwHighDateTime << 32) | created.dwLowDateTime
    clock = vars(time.get_clock_info('process_time'))
    assert clock['implementation'] == 'GetProcessTimes()'
    native_os = native_windows_version()
    factory = NumericCode if contestant == 'Code' else NumericFly
    theta = CODE_THRESHOLD if contestant == 'Code' else FLY_THRESHOLD
    idle = memory()
    # Discarded warm-up is a complete separate prescribed run. No logging,
    # timing numerator, scheduler budget, controller state or guard survives it.
    warm_numeric, warm_guard, warm_decoder, warm_scheduler = (
        factory(), ReliabilityGuard(), SharedDecoder(), CausalScheduler())
    initial_state_sha256 = hashlib.sha256(warm_numeric.state_bytes()).hexdigest()
    warm_hash = hashlib.sha256()
    with (root / 'inputs/warmup.jsonl').open('rb') as f:
        for line in f:
            warm_hash.update(line)
            event = warm_decoder.decode(line)
            assert warm_guard.advance(event) and event.kind == 'OBS'
            score, request = warm_numeric.update_numeric(event.s, event.kind, theta)
            warm_numeric.validate()
            assert math.isfinite(score)
            warm_scheduler.grant(event.k, request)
    assert warm_guard.next_k == warm_decoder.decode_count == 1024
    warm_final_state_sha256 = hashlib.sha256(warm_numeric.state_bytes()).hexdigest()
    del warm_numeric, warm_guard, warm_decoder, warm_scheduler

    full_wall_before, full_cpu_before = time.perf_counter_ns(), time.process_time_ns()
    init_wall_before, init_cpu_before = time.perf_counter_ns(), time.process_time_ns()
    numeric, guard, decoder, scheduler = factory(), ReliabilityGuard(), SharedDecoder(), CausalScheduler()
    init_cpu_after, init_wall_after = time.process_time_ns(), time.perf_counter_ns()
    reset_state_sha256 = hashlib.sha256(numeric.state_bytes()).hexdigest()
    assert reset_state_sha256 == initial_state_sha256
    quality_hash, state_hash, input_hash = hashlib.sha256(), hashlib.sha256(), hashlib.sha256()
    input_tick_hashes, scores, kinds, timings = [], [], [], []
    known = silence = quarantine = 0
    quality_file = (root / 'out/quality.jsonl.gz').open('xb')
    quality = gzip.GzipFile(fileobj=quality_file, mode='wb', mtime=0)
    with (root / 'inputs/input.jsonl').open('rb') as f:
        for k, line in enumerate(f):
            input_hash.update(line)
            input_tick_hashes.append(hashlib.sha256(line).hexdigest())
            event = decoder.decode(line)
            before = numeric.state_hex()
            state_before = numeric.state_bytes()
            guard_cpu_before = time.process_time_ns()
            allowed = guard.advance(event)
            guard_cpu_after = time.process_time_ns()
            assert event.k == k
            x = None
            if allowed and contestant == 'Fly':
                x = [float.hex(max(s - w, 0.0)) for s, w in zip(event.s, numeric.w)]
            if allowed:
                wall_before = time.perf_counter_ns()
                cpu_before = time.process_time_ns()
                score, request = numeric.update_numeric(event.s, event.kind, theta)
                cpu_after = time.process_time_ns()
                wall_after = time.perf_counter_ns()
                known += 1
                numeric.validate()  # Safety/diagnostics excluded from numerator.
                upper, tolerance = (1000000.0, 1e-8) if contestant == 'Code' else (1.0, 1e-10)
                assert math.isfinite(score) and -tolerance <= score <= upper + tolerance
            else:
                cpu_before = cpu_after = wall_before = wall_after = None
                score = request = None
                quarantine += 1
                assert numeric.state_bytes() == state_before
            silence += allowed and event.kind == 'SILENCE'
            grant = scheduler.grant(k, request is True)
            row = {'k': k, 'kind': event.kind, 'guard': guard.tainted,
                   'score': None if score is None else score.hex(), 'request': request,
                   'grant': grant, 'denial': request is True and not grant, 'delivery': grant}
            if contestant == 'Fly':
                row.update(w_before=before, w_after=numeric.state_hex(), x=x,
                           r=None if score is None else score.hex())
            else:
                row.update(before=before, after=numeric.state_hex())
            content = canonical(row)
            quality.write(content)
            quality_hash.update(content)
            state_hash.update(numeric.state_bytes())
            state_hash.update(b'A' if score is None else array.array('d', [score]).tobytes())
            scores.append(None if score is None else score.hex())
            kinds.append(event.kind)
            timings.append([k, allowed, guard_cpu_before, guard_cpu_after,
                            cpu_before, cpu_after, wall_before, wall_after])
    quality.close()
    quality_file.close()
    assert guard.next_k == decoder.decode_count == scheduler.next_k == len(timings) == 1024
    full_cpu_after, full_wall_after = time.process_time_ns(), time.perf_counter_ns()
    end_memory = memory()
    persistent = 960 if contestant == 'Code' else 192
    working = 1280 if contestant == 'Code' else 704
    incremental_peak = max(0, end_memory['peak_rss'] - idle['rss'])
    assert persistent <= 4096 and working <= 65536 and incremental_peak <= 128 * 1024 * 1024
    numeric_deltas = [r[5] - r[4] for r in timings if r[1]]
    guard_total = sum(r[3] - r[2] for r in timings)
    ordered = sorted(numeric_deltas)
    numeric_total = sum(numeric_deltas)
    positive = [n for n in numeric_deltas if n > 0]
    metrics = {'known_untainted_ticks': known, 'quarantine_ticks': quarantine,
               'silence_updates': silence, 'numeric_cpu_ns_raw': numeric_total,
               'guard_cpu_ns_raw': guard_total,
               'numeric_cpu_per_known_tick_ns_raw': numeric_total / known if known else None,
               'numeric_and_guard_per_1024_ns_raw': (numeric_total + guard_total) / 1024,
               'full_run_cpu_per_1024_ns_raw': (full_cpu_after - full_cpu_before) / 1024,
               'initialization_cpu_ns_raw': init_cpu_after - init_cpu_before,
               'initialization_cpu_amortized_1024_ns_raw': (init_cpu_after - init_cpu_before) / 1024,
               'cpu_p99_ns_raw': ordered[99 * (len(ordered) - 1) // 100] if ordered else None,
               'cpu_max_ns_raw': max(ordered) if ordered else None,
               'positive_cpu_delta_gcd_ns': math.gcd(*positive) if positive else None,
               'cpu_delta_exceeds_wall_count': sum(r[5] - r[4] > r[7] - r[6]
                                                  for r in timings if r[1]),
               'full_wall_ns': full_wall_after - full_wall_before,
               'absolute_peak_rss': end_memory['peak_rss'], 'incremental_peak_rss': incremental_peak,
               'persistent_numeric_bytes': persistent, 'numeric_working_bytes_upper_bound': working,
               'numeric_violations': 0, 'timing_cost_interpretation': 'INCONCLUSIVE',
               'qualified_cpu_p99_ns': None, 'qualified_cpu_max_ns': None,
               'qualified_numeric_cpu_per_tick_ns': None,
               'timing_reason': 'D081/D082 effective process CPU accounting 15.625ms; narrow attribution unresolved',
               'cost_advantage_claim': False}
    result = {'pid': os.getpid(), 'creation_time_100ns': creation_time, 'affinity_mask': affinity.value,
              'version': platform.python_version(), 'os': platform.platform(), 'clock': clock,
              'native_windows_version': native_os,
              'numeric_preflight': numeric_preflight,
              'initialization': [init_cpu_before, init_cpu_after, init_wall_before, init_wall_after],
              'full_run': [full_cpu_before, full_cpu_after, full_wall_before, full_wall_after],
              'tick_schema': ['k', 'allowed', 'guard_cpu_before', 'guard_cpu_after',
                              'numeric_cpu_before', 'numeric_cpu_after', 'wall_before', 'wall_after'],
              'ticks': timings, 'idle_memory': idle, 'memory': end_memory, 'metrics': metrics,
              'warmup': {'discarded': True, 'ticks': 1024, 'input_sha256': warm_hash.hexdigest(),
                         'initial_state_sha256': initial_state_sha256,
                         'final_state_sha256': warm_final_state_sha256,
                         'reset_state_sha256': reset_state_sha256},
              'input': {'sha256': input_hash.hexdigest(), 'ticks': 1024,
                        'tick_sha256': input_tick_hashes, 'decoder_count': decoder.decode_count},
              'locked_controller_execution': False}
    replay = {'quality_sha256': quality_hash.hexdigest(),
              'intrinsic_state_score_sha256': state_hash.hexdigest(),
              'scores': scores, 'kinds': kinds}
    with (root / 'out/replay.json').open('xb') as f:
        f.write(canonical(replay))
    with (root / 'out/timing.json').open('xb') as f:
        f.write(canonical(result))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    try:
        main(root, sys.argv[2])
    except BaseException:
        import traceback
        (root / 'out/error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
