"""Pinned-runtime numeric conformance and Windows same-method RSS helpers."""
import ctypes as C
from ctypes import wintypes as W
import math
import platform
import sys
import time

def native_windows_version():
    """Read the kernel build without the AppContainer compatibility manifest."""
    class VERSION(C.Structure):
        _fields_ = [('size', W.DWORD), ('major', W.DWORD), ('minor', W.DWORD),
                    ('build', W.DWORD), ('platform_id', W.DWORD),
                    ('service_pack', W.WCHAR * 128)]
    version = VERSION()
    version.size = C.sizeof(version)
    query = C.WinDLL('ntdll').RtlGetVersion
    query.argtypes = [C.POINTER(VERSION)]
    query.restype = W.LONG
    assert query(C.byref(version)) == 0
    return {name: getattr(version, name) for name in
            ('major', 'minor', 'build', 'platform_id', 'service_pack')}

def host_attestation():
    clock = vars(time.get_clock_info('process_time'))
    assert clock['implementation'] == 'GetProcessTimes()'
    cpu = platform.processor()
    assert cpu
    return {'cpu': cpu, 'machine': platform.machine(), 'os': platform.platform(),
            'native_windows_version': native_windows_version(),
            'python_version': platform.python_version(),
            'timer': clock, 'controller_affinity_mask': 1}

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
