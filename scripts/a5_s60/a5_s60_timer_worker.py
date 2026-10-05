"""Synthetic timer prerequisite only: no contestant or dataset is imported.

QPC envelopes diagnose the process CPU readings; they never replace the frozen
process_time_ns numerator. This is not the S70 five-repetition controller method.
"""
from collections import Counter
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


def describe(rows):
    """Keep raw zero readings visible without treating them as zero CPU work."""
    if any(len(r) != 4 or r[3] < r[2] for r in rows):
        raise ValueError('invalid enclosing wall interval')
    deltas = [r[1] - r[0] for r in rows]
    if not deltas or min(deltas) < 0:
        raise ValueError('empty or nonmonotonic clock evidence')
    positive = [x for x in deltas if x > 0]
    ordered_positive = sorted(positive)
    ordered = sorted(deltas)
    return {
        'samples': len(rows), 'zero_readings': deltas.count(0),
        'raw_sum_ns': sum(deltas),
        'raw_p99_ns': ordered[99 * (len(ordered) - 1) // 100],
        'raw_max_ns': max(deltas),
        'positive_delta_gcd_ns': math.gcd(*positive) if positive else None,
        'min_positive_delta_ns': min(positive) if positive else None,
        'positive_delta_p99_ns': ordered_positive[99 * (len(ordered_positive) - 1) // 100]
        if positive else None,
        'histogram_ns': dict(sorted(Counter(deltas).items())),
        'cpu_delta_exceeds_enclosing_wall_count': sum(
            (r[1] - r[0]) > (r[3] - r[2]) for r in rows),
        'interpretation': 'raw timer diagnostics, not qualified per-tick CPU costs',
    }


def readiness(descriptions):
    """A coarse quantum can block readiness; a fine reading cannot certify S60."""
    if not descriptions:
        raise ValueError('missing evidence')
    positive = [d['min_positive_delta_ns'] for d in descriptions
                if d['min_positive_delta_ns'] is not None]
    reasons = []
    if not positive:
        reasons.append('NO_POSITIVE_CPU_READING')
    elif any(d['positive_delta_p99_ns'] is not None and
             d['positive_delta_p99_ns'] >= 10_000_000 for d in descriptions):
        # Diagnostic rejection only; NOT the all-tick controller p99 statistic.
        # A rare fine positive reading cannot hide a mainly coarse distribution.
        reasons.append('POSITIVE_CPU_STEPS_TOO_LARGE_FOR_10MS_TIMING_PREREQUISITE')
    if any(d['cpu_delta_exceeds_enclosing_wall_count'] for d in descriptions):
        reasons.append('CPU_DELTA_CANNOT_BE_ATTRIBUTED_TO_ENCLOSED_CALL')
    return {
        'timer_prerequisite': 'BLOCKED' if reasons else 'REQUIRES_FURTHER_VALIDATION',
        'reasons': reasons, 'S60_exit_PASS': False,
        'qualified_cpu_p99_ns': None, 'qualified_cpu_max_ns': None,
        'qualified_numeric_cpu_per_tick_ns': None,
        'zero_means_zero_cpu_work': False,
    }


def burn(count):
    result = 0.0
    for i in range(count):
        result += (i % 24 + 1) * 0.01
    return result


def main(root):
    assert platform.python_version() == '3.14.4'
    sys.path.insert(0, str(root / 'code'))
    from a5_s50_probe import verify
    verify(root)  # trusted bootstrap; host revokes forbidden path metadata
    K = C.WinDLL('kernel32', use_last_error=True)
    K.GetCurrentProcess.restype = W.HANDLE
    K.GetProcessAffinityMask.argtypes = [W.HANDLE, C.POINTER(C.c_size_t), C.POINTER(C.c_size_t)]
    allowed, system = C.c_size_t(), C.c_size_t()
    assert K.GetProcessAffinityMask(K.GetCurrentProcess(), C.byref(allowed), C.byref(system))
    assert allowed.value and allowed.value & (allowed.value - 1) == 0
    clock = vars(time.get_clock_info('process_time'))
    assert clock['implementation'] == 'GetProcessTimes()'
    groups = {}
    # Continuous sampling provides effective clock-step evidence without sleep.
    rows = []
    deadline = time.perf_counter_ns() + 500_000_000
    while time.perf_counter_ns() < deadline:
        w0 = time.perf_counter_ns()
        c0 = time.process_time_ns()
        c1 = time.process_time_ns()
        w1 = time.perf_counter_ns()
        rows.append([c0, c1, w0, w1])
    groups['adjacent_reads'] = rows
    checksum = 0.0
    for count in (24, 240, 2400):
        rows = []
        for _ in range(4096):
            w0 = time.perf_counter_ns()
            c0 = time.process_time_ns()
            checksum += burn(count)
            c1 = time.process_time_ns()
            w1 = time.perf_counter_ns()
            rows.append([c0, c1, w0, w1])
        groups[f'synthetic_{count}_operations'] = rows
    # Same narrow measurement layout as update vs excluded infrastructure.
    rows = []
    for _ in range(1024):
        checksum += burn(2400)  # synthetic infrastructure outside CPU bracket
        w0 = time.perf_counter_ns()
        c0 = time.process_time_ns()
        checksum += burn(24)  # synthetic numeric work, not a controller
        c1 = time.process_time_ns()
        w1 = time.perf_counter_ns()
        rows.append([c0, c1, w0, w1])
    groups['narrow_intervals_with_excluded_work'] = rows
    descriptions = {name: describe(rows) for name, rows in groups.items()}
    raw = canonical({'schema': ['cpu_before', 'cpu_after', 'wall_before', 'wall_after'],
                     'groups': groups})
    with (root / 'out/raw-clock.json.gz').open('xb') as f:
        with gzip.GzipFile(fileobj=f, mode='wb', mtime=0) as z:
            z.write(raw)
    report = {
        'scope': 'synthetic timing prerequisite; no Code/Fly or dataset execution',
        'pid': os.getpid(), 'version': platform.python_version(),
        'os': platform.platform(), 'affinity_mask': allowed.value,
        'clock': clock, 'wall_clock': vars(time.get_clock_info('perf_counter')),
        'checksum_hex': checksum.hex(), 'descriptions': descriptions,
        'raw_decompressed_sha256': hashlib.sha256(raw).hexdigest(),
        'readiness': readiness(list(descriptions.values())),
        'controller_execution': False, 'locked_contents_opened': False,
        'cost_advantage_claim': False,
    }
    with (root / 'out/timer-report.json').open('xb') as f:
        f.write(canonical(report))


if __name__ == '__main__':
    root = Path(sys.argv[1])
    try:
        main(root)
    except BaseException:
        import traceback
        (root / 'out/error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
