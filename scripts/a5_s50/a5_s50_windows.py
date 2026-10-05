"""Windows AppContainer launcher: zero capabilities, no inherited handles.

Only NEW external staging directories receive container ACLs. Existing datasets,
repository and owner runtime ACLs are never modified. Fail closed on every API.
"""
import ctypes as C
from ctypes import wintypes as W
import json
import os
from pathlib import Path
import subprocess
import uuid

K = C.WinDLL('kernel32', use_last_error=True)
A = C.WinDLL('advapi32', use_last_error=True)
U = C.WinDLL('userenv', use_last_error=True)

class STARTUPINFO(C.Structure):
    _fields_ = [('cb', W.DWORD), ('reserved', W.LPWSTR), ('desktop', W.LPWSTR),
                ('title', W.LPWSTR), ('x', W.DWORD), ('y', W.DWORD),
                ('xs', W.DWORD), ('ys', W.DWORD), ('xc', W.DWORD), ('yc', W.DWORD),
                ('fill', W.DWORD), ('flags', W.DWORD), ('show', W.WORD),
                ('reserved2', W.WORD), ('reservedptr', C.c_void_p),
                ('stdin', W.HANDLE), ('stdout', W.HANDLE), ('stderr', W.HANDLE)]
class STARTUPINFOEX(C.Structure):
    _fields_ = [('si', STARTUPINFO), ('attrs', C.c_void_p)]
class PROCESSINFO(C.Structure):
    _fields_ = [('process', W.HANDLE), ('thread', W.HANDLE),
                ('pid', W.DWORD), ('tid', W.DWORD)]
class CAPS(C.Structure):
    _fields_ = [('sid', C.c_void_p), ('caps', C.c_void_p),
                ('count', W.DWORD), ('reserved', W.DWORD)]
class BASICLIMIT(C.Structure):
    _fields_ = [('process_time', C.c_longlong), ('job_time', C.c_longlong),
                ('flags', W.DWORD), ('min_ws', C.c_size_t), ('max_ws', C.c_size_t),
                ('active', W.DWORD), ('affinity', C.c_size_t),
                ('priority', W.DWORD), ('sched', W.DWORD)]
class IOCOUNTERS(C.Structure):
    _fields_ = [(x, C.c_ulonglong) for x in ('ro', 'wo', 'oo', 'rt', 'wt', 'ot')]
class EXTLIMIT(C.Structure):
    _fields_ = [('basic', BASICLIMIT), ('io', IOCOUNTERS),
                ('process_mem', C.c_size_t), ('job_mem', C.c_size_t),
                ('peak_process', C.c_size_t), ('peak_job', C.c_size_t)]

def signature(lib, name, args, result):
    f = getattr(lib, name)
    f.argtypes, f.restype = args, result
    return f

create_profile = signature(U, 'CreateAppContainerProfile',
                          [W.LPCWSTR, W.LPCWSTR, W.LPCWSTR, C.c_void_p, W.DWORD,
                           C.POINTER(C.c_void_p)], C.c_long)
delete_profile = signature(U, 'DeleteAppContainerProfile', [W.LPCWSTR], C.c_long)
signature(A, 'ConvertSidToStringSidW', [C.c_void_p, C.POINTER(W.LPWSTR)], W.BOOL)
signature(A, 'FreeSid', [C.c_void_p], C.c_void_p)
signature(K, 'LocalFree', [C.c_void_p], C.c_void_p)
signature(K, 'InitializeProcThreadAttributeList',
          [C.c_void_p, W.DWORD, W.DWORD, C.POINTER(C.c_size_t)], W.BOOL)
signature(K, 'UpdateProcThreadAttribute',
          [C.c_void_p, W.DWORD, C.c_size_t, C.c_void_p, C.c_size_t,
           C.c_void_p, C.c_void_p], W.BOOL)
signature(K, 'DeleteProcThreadAttributeList', [C.c_void_p], None)
signature(K, 'CreateProcessW',
          [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD,
           C.c_void_p, W.LPCWSTR, C.POINTER(STARTUPINFOEX), C.POINTER(PROCESSINFO)], W.BOOL)
signature(K, 'GetCurrentProcess', [], W.HANDLE)
signature(K, 'GetProcessAffinityMask',
          [W.HANDLE, C.POINTER(C.c_size_t), C.POINTER(C.c_size_t)], W.BOOL)
signature(K, 'SetProcessAffinityMask', [W.HANDLE, C.c_size_t], W.BOOL)
signature(K, 'CreateJobObjectW', [C.c_void_p, W.LPCWSTR], W.HANDLE)
signature(K, 'SetInformationJobObject', [W.HANDLE, C.c_int, C.c_void_p, W.DWORD], W.BOOL)
signature(K, 'AssignProcessToJobObject', [W.HANDLE, W.HANDLE], W.BOOL)
signature(K, 'ResumeThread', [W.HANDLE], W.DWORD)
signature(K, 'WaitForSingleObject', [W.HANDLE, W.DWORD], W.DWORD)
signature(K, 'GetExitCodeProcess', [W.HANDLE, C.POINTER(W.DWORD)], W.BOOL)
signature(K, 'CloseHandle', [W.HANDLE], W.BOOL)

def check(ok):
    if not ok:
        raise C.WinError(C.get_last_error())

class Container:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.name = 'LabFlyBain.D077.' + uuid.uuid4().hex
        self.sidptr = C.c_void_p()
        hr = create_profile(self.name, self.name, 'Dev-only A5 Code', None, 0,
                            C.byref(self.sidptr))
        if hr:
            raise OSError(f'CreateAppContainerProfile HRESULT {hr:#x}')
        string = W.LPWSTR()
        check(A.ConvertSidToStringSidW(self.sidptr, C.byref(string)))
        self.sid = string.value
        K.LocalFree(string)

    def grant(self, path, mode='RX', inherit=True):
        path = Path(path).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError('ACL change outside NEW external stage forbidden')
        ace = '*' + self.sid + ':' + ('(OI)(CI)' if inherit else '') + '(' + mode + ')'
        subprocess.run(['icacls', str(path), '/grant', ace], check=True,
                       stdout=subprocess.DEVNULL)

    def revoke(self, path):
        path=Path(path).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError('ACL change outside NEW external stage forbidden')
        subprocess.run(['icacls',str(path),'/remove:g','*'+self.sid],check=True,
                       stdout=subprocess.DEVNULL)

    def launch(self, python, script, arguments, cwd):
        size = C.c_size_t()
        K.InitializeProcThreadAttributeList(None, 1, 0, C.byref(size))
        attrs = C.create_string_buffer(size.value)
        check(K.InitializeProcThreadAttributeList(attrs, 1, 0, C.byref(size)))
        caps = CAPS(self.sidptr, None, 0, 0)
        check(K.UpdateProcThreadAttribute(attrs, 0, 0x20009, C.byref(caps),
                                         C.sizeof(caps), None, None))
        startup, proc = STARTUPINFOEX(), PROCESSINFO()
        startup.si.cb = C.sizeof(startup)
        startup.attrs = C.cast(attrs, C.c_void_p)
        command = C.create_unicode_buffer(subprocess.list2cmdline(
            [str(python), '-I', '-S', '-B', str(script), *map(str, arguments)]))
        # LOCALAPPDATA is needed by Windows to locate the new container profile.
        # Copy only OS path variables; never inherit secrets or project variables.
        variables = {name: os.environ[name] for name in
                     ('SystemRoot', 'LOCALAPPDATA', 'USERPROFILE')}
        variables.update(TEMP=str(cwd), TMP=str(cwd), PATH='C:\\WINDOWS\\System32')
        env = C.create_unicode_buffer('\0'.join(name + '=' + value for name, value
                                                in sorted(variables.items())) + '\0\0')
        job = K.CreateJobObjectW(None, None)
        check(job)
        limits = EXTLIMIT()
        limits.basic.flags = 0x2000 | 0x8  # KILL_ON_JOB_CLOSE + ACTIVE_PROCESS
        limits.basic.active = 1
        check(K.SetInformationJobObject(job, 9, C.byref(limits), C.sizeof(limits)))
        try:
            check(K.CreateProcessW(str(python), command, None, None, False,
                                   0x80000 | 0x400 | 0x4 | 0x08000000,
                                   env, str(cwd), C.byref(startup), C.byref(proc)))
            check(K.AssignProcessToJobObject(job, proc.process))
            allowed, system = C.c_size_t(), C.c_size_t()
            check(K.GetProcessAffinityMask(K.GetCurrentProcess(), C.byref(allowed), C.byref(system)))
            core = allowed.value & -allowed.value
            check(K.SetProcessAffinityMask(proc.process, core))
            if K.ResumeThread(proc.thread) == 0xffffffff:
                check(False)
            return {'pid': proc.pid, 'affinity_mask': core, 'container_sid': self.sid,
                    'capabilities': [], 'inherited_handles': False,
                    'job_active_process_limit': 1, 'process': proc.process,
                    'thread': proc.thread, 'job': job, 'attrs': attrs}
        except BaseException:
            K.CloseHandle(job)
            if proc.thread: K.CloseHandle(proc.thread)
            if proc.process: K.CloseHandle(proc.process)
            K.DeleteProcThreadAttributeList(attrs)
            raise

    def close(self):
        A.FreeSid(self.sidptr)
        hr = delete_profile(self.name)
        if hr:
            raise OSError(f'DeleteAppContainerProfile HRESULT {hr:#x}')

def finished(run):
    result = K.WaitForSingleObject(run['process'], 0)
    if result == 258:
        return None
    if result != 0: check(False)
    code = W.DWORD()
    check(K.GetExitCodeProcess(run['process'], C.byref(code)))
    for name in ('thread', 'process', 'job'): K.CloseHandle(run[name])
    K.DeleteProcThreadAttributeList(run['attrs'])
    return code.value
