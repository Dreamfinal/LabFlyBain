"""Windows AppContainer runner for the frozen LAB-002 S20 scripted mechanics.

This module is deliberately separate from the frozen generator/evaluator. The
trusted parent keeps the tape and quota ledger; the AppContainer child receives
one challenged row over an anonymous pipe and returns one action before another
row is released.
"""
from __future__ import annotations

import ctypes as C
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import threading
import time
import uuid
from ctypes import wintypes as W


CPU_LIMIT_SECONDS = 0.100
RSS_LIMIT_BYTES = 64 * 1024 * 1024
TICK_TIMEOUT_SECONDS = 10.0  # fail-closed harness watchdog; not a protocol budget
MAX_STDERR_BYTES = 64 * 1024
APP_CONTAINER_PREFIX = "LabFlyBain.D128."

_CREATE_SUSPENDED = 0x00000004
_CREATE_UNICODE_ENVIRONMENT = 0x00000400
_EXTENDED_STARTUPINFO_PRESENT = 0x00080000
_CREATE_NO_WINDOW = 0x08000000
_PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x00020002
_PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES = 0x00020009
_HANDLE_FLAG_INHERIT = 0x00000001
_WAIT_OBJECT_0 = 0
_WAIT_TIMEOUT = 0x102
_JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x00000008
_JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
_JOB_OBJECT_EXTENDED_LIMIT_INFORMATION = 9
_TOKEN_QUERY = 0x0008
_TOKEN_IS_APP_CONTAINER = 29
_TOKEN_APP_CONTAINER_SID = 31
_PROCESS_MEMORY_COUNTERS_EX_SIZE = 72 if C.sizeof(C.c_void_p) == 8 else 44
_ENV_LOCK = threading.RLock()


if os.name == "nt":
    _kernel = C.WinDLL("kernel32", use_last_error=True)
    _userenv = C.WinDLL("userenv", use_last_error=True)
    _advapi = C.WinDLL("advapi32", use_last_error=True)
    _psapi = C.WinDLL("psapi", use_last_error=True)
else:  # pragma: no cover - the protocol runner is Windows-specific
    _kernel = _userenv = _advapi = _psapi = None

_HANDLE = W.HANDLE
_PSID = C.c_void_p


class IsolationError(RuntimeError):
    """The requested OS isolation or causal protocol could not be proven."""


class ChildFailure(IsolationError):
    """A child failed closed while processing an episode."""


class _SECURITY_ATTRIBUTES(C.Structure):
    _fields_ = [("nLength", W.DWORD), ("lpSecurityDescriptor", C.c_void_p),
                ("bInheritHandle", W.BOOL)]


class _SECURITY_CAPABILITIES(C.Structure):
    _fields_ = [("AppContainerSid", _PSID), ("Capabilities", C.c_void_p),
                ("CapabilityCount", W.DWORD), ("Reserved", W.DWORD)]


class _STARTUPINFO(C.Structure):
    _fields_ = [("cb", W.DWORD), ("lpReserved", W.LPWSTR),
                ("lpDesktop", W.LPWSTR), ("lpTitle", W.LPWSTR),
                ("dwX", W.DWORD), ("dwY", W.DWORD),
                ("dwXSize", W.DWORD), ("dwYSize", W.DWORD),
                ("dwXCountChars", W.DWORD), ("dwYCountChars", W.DWORD),
                ("dwFillAttribute", W.DWORD), ("dwFlags", W.DWORD),
                ("wShowWindow", W.WORD), ("cbReserved2", W.WORD),
                ("lpReserved2", C.c_void_p), ("hStdInput", _HANDLE),
                ("hStdOutput", _HANDLE), ("hStdError", _HANDLE)]


class _STARTUPINFOEX(C.Structure):
    _fields_ = [("StartupInfo", _STARTUPINFO), ("lpAttributeList", C.c_void_p)]


class _PROCESS_INFORMATION(C.Structure):
    _fields_ = [("hProcess", _HANDLE), ("hThread", _HANDLE),
                ("dwProcessId", W.DWORD), ("dwThreadId", W.DWORD)]


class _JOBOBJECT_BASIC_LIMIT_INFORMATION(C.Structure):
    _fields_ = [("PerProcessUserTimeLimit", C.c_longlong),
                ("PerJobUserTimeLimit", C.c_longlong), ("LimitFlags", W.DWORD),
                ("MinimumWorkingSetSize", C.c_size_t),
                ("MaximumWorkingSetSize", C.c_size_t), ("ActiveProcessLimit", W.DWORD),
                ("Affinity", C.c_size_t), ("PriorityClass", W.DWORD),
                ("SchedulingClass", W.DWORD)]


class _IO_COUNTERS(C.Structure):
    _fields_ = [(name, C.c_ulonglong) for name in
                ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                 "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class _JOBOBJECT_EXTENDED_LIMIT_INFORMATION(C.Structure):
    _fields_ = [("BasicLimitInformation", _JOBOBJECT_BASIC_LIMIT_INFORMATION),
                ("IoInfo", _IO_COUNTERS), ("ProcessMemoryLimit", C.c_size_t),
                ("JobMemoryLimit", C.c_size_t), ("PeakProcessMemoryUsed", C.c_size_t),
                ("PeakJobMemoryUsed", C.c_size_t)]


class _FILETIME(C.Structure):
    _fields_ = [("dwLowDateTime", W.DWORD), ("dwHighDateTime", W.DWORD)]


class _PROCESS_MEMORY_COUNTERS_EX(C.Structure):
    _fields_ = [("cb", W.DWORD), ("PageFaultCount", W.DWORD),
                ("PeakWorkingSetSize", C.c_size_t), ("WorkingSetSize", C.c_size_t),
                ("QuotaPeakPagedPoolUsage", C.c_size_t),
                ("QuotaPagedPoolUsage", C.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", C.c_size_t),
                ("QuotaNonPagedPoolUsage", C.c_size_t),
                ("PagefileUsage", C.c_size_t), ("PeakPagefileUsage", C.c_size_t),
                ("PrivateUsage", C.c_size_t)]


def _winerr(operation: str) -> IsolationError:
    return IsolationError(f"{operation}: {C.WinError(C.get_last_error())}")


def _check_windows() -> None:
    if os.name != "nt":
        raise IsolationError("APP_CONTAINER_REQUIRES_WINDOWS")


def _configure_apis() -> None:
    """Set ctypes signatures once; bad ABI declarations fail before launch."""
    _kernel.CreatePipe.argtypes = [C.POINTER(_HANDLE), C.POINTER(_HANDLE),
                                   C.POINTER(_SECURITY_ATTRIBUTES), W.DWORD]
    _kernel.CreatePipe.restype = W.BOOL
    _kernel.SetHandleInformation.argtypes = [_HANDLE, W.DWORD, W.DWORD]
    _kernel.SetHandleInformation.restype = W.BOOL
    _kernel.InitializeProcThreadAttributeList.argtypes = [C.c_void_p, W.DWORD, W.DWORD,
                                                          C.POINTER(C.c_size_t)]
    _kernel.InitializeProcThreadAttributeList.restype = W.BOOL
    _kernel.UpdateProcThreadAttribute.argtypes = [C.c_void_p, W.DWORD, C.c_size_t,
                                                  C.c_void_p, C.c_size_t,
                                                  C.c_void_p, C.c_void_p]
    _kernel.UpdateProcThreadAttribute.restype = W.BOOL
    _kernel.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p,
                                       W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR,
                                       C.POINTER(_STARTUPINFOEX),
                                       C.POINTER(_PROCESS_INFORMATION)]
    _kernel.CreateProcessW.restype = W.BOOL
    _kernel.ReadFile.argtypes = [_HANDLE, C.c_void_p, W.DWORD,
                                 C.POINTER(W.DWORD), C.c_void_p]
    _kernel.ReadFile.restype = W.BOOL
    _kernel.WriteFile.argtypes = [_HANDLE, C.c_void_p, W.DWORD,
                                  C.POINTER(W.DWORD), C.c_void_p]
    _kernel.WriteFile.restype = W.BOOL
    _kernel.PeekNamedPipe.argtypes = [_HANDLE, C.c_void_p, W.DWORD,
                                      C.c_void_p, C.POINTER(W.DWORD), C.c_void_p]
    _kernel.PeekNamedPipe.restype = W.BOOL
    _kernel.WaitForSingleObject.argtypes = [_HANDLE, W.DWORD]
    _kernel.WaitForSingleObject.restype = W.DWORD
    _kernel.GetExitCodeProcess.argtypes = [_HANDLE, C.POINTER(W.DWORD)]
    _kernel.GetExitCodeProcess.restype = W.BOOL
    _kernel.GetProcessTimes.argtypes = [_HANDLE, C.POINTER(_FILETIME),
                                        C.POINTER(_FILETIME), C.POINTER(_FILETIME),
                                        C.POINTER(_FILETIME)]
    _kernel.GetProcessTimes.restype = W.BOOL
    _kernel.SetProcessAffinityMask.argtypes = [_HANDLE, C.c_size_t]
    _kernel.SetProcessAffinityMask.restype = W.BOOL
    _kernel.CreateJobObjectW.argtypes = [C.c_void_p, W.LPCWSTR]
    _kernel.CreateJobObjectW.restype = _HANDLE
    _kernel.SetInformationJobObject.argtypes = [_HANDLE, C.c_int, C.c_void_p, W.DWORD]
    _kernel.SetInformationJobObject.restype = W.BOOL
    _kernel.AssignProcessToJobObject.argtypes = [_HANDLE, _HANDLE]
    _kernel.AssignProcessToJobObject.restype = W.BOOL
    _kernel.ResumeThread.argtypes = [_HANDLE]
    _kernel.ResumeThread.restype = W.DWORD
    _kernel.TerminateJobObject.argtypes = [_HANDLE, W.UINT]
    _kernel.TerminateJobObject.restype = W.BOOL
    _psapi.GetProcessMemoryInfo.argtypes = [_HANDLE,
                                             C.POINTER(_PROCESS_MEMORY_COUNTERS_EX),
                                             W.DWORD]
    _psapi.GetProcessMemoryInfo.restype = W.BOOL
    _advapi.OpenProcessToken.argtypes = [_HANDLE, W.DWORD, C.POINTER(_HANDLE)]
    _advapi.OpenProcessToken.restype = W.BOOL
    _advapi.GetTokenInformation.argtypes = [_HANDLE, C.c_int, C.c_void_p,
                                            W.DWORD, C.POINTER(W.DWORD)]
    _advapi.GetTokenInformation.restype = W.BOOL


_api_configured = False


def _sid_to_string(sid: int) -> str:
    out = W.LPWSTR()
    fn = _advapi.ConvertSidToStringSidW
    fn.argtypes = [_PSID, C.POINTER(W.LPWSTR)]
    fn.restype = W.BOOL
    if not fn(_PSID(sid), C.byref(out)):
        raise _winerr("ConvertSidToStringSidW")
    try:
        return out.value
    finally:
        _kernel.LocalFree(C.cast(out, C.c_void_p))


def _profile_create(name: str) -> tuple[int, str]:
    sid = _PSID()
    create = _userenv.CreateAppContainerProfile
    create.argtypes = [W.LPCWSTR, W.LPCWSTR, W.LPCWSTR, C.c_void_p, W.DWORD,
                       C.POINTER(_PSID)]
    create.restype = C.c_long
    hr = create(name, "LAB-002 isolated scripted consumer",
                "D128 per-consumer S20 AppContainer", None, 0, C.byref(sid))
    if (hr & 0xFFFFFFFF) == 0x800700B7:  # already exists after an interrupted run
        derive = _userenv.DeriveAppContainerSidFromAppContainerName
        derive.argtypes = [W.LPCWSTR, C.POINTER(_PSID)]
        derive.restype = C.c_long
        hr = derive(name, C.byref(sid))
    if hr < 0:
        raise IsolationError(f"APPCONTAINER_PROFILE_CREATE_FAILED:0x{hr & 0xFFFFFFFF:08x}")
    return sid.value, _sid_to_string(sid.value)


def _profile_delete(name: str) -> None:
    delete = _userenv.DeleteAppContainerProfile
    delete.argtypes = [W.LPCWSTR]
    delete.restype = C.c_long
    hr = delete(name)
    if hr < 0 and (hr & 0xFFFFFFFF) != 0x80070002:
        raise IsolationError(f"APPCONTAINER_PROFILE_DELETE_FAILED:0x{hr & 0xFFFFFFFF:08x}")


def _appcontainer_folder(sid: str) -> Path:
    ptr = W.LPWSTR()
    fn = _userenv.GetAppContainerFolderPath
    fn.argtypes = [W.LPCWSTR, C.POINTER(W.LPWSTR)]
    fn.restype = C.c_long
    hr = fn(sid, C.byref(ptr))
    if hr < 0:
        raise IsolationError(f"APPCONTAINER_DATA_PATH_UNAVAILABLE:0x{hr & 0xFFFFFFFF:08x}")
    try:
        path = Path(ptr.value)
    finally:
        C.WinDLL("ole32").CoTaskMemFree(C.c_void_p(C.cast(ptr, C.c_void_p).value))
    packages = (Path(os.environ["LOCALAPPDATA"]) / "Packages").resolve()
    resolved = path.resolve()
    if packages not in resolved.parents:
        raise IsolationError("APPCONTAINER_DATA_PATH_OUTSIDE_PACKAGE_ROOT")
    return resolved


def _clear_private_state(path: Path) -> None:
    """Remove only children of a verified AppContainer LocalState directory."""
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
    if path.is_symlink() or not path.is_dir():
        raise IsolationError("APPCONTAINER_DATA_PATH_UNSAFE")
    root = path.resolve()
    for item in root.iterdir():
        if item.is_symlink() or item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)


def _grant_runtime_access(runtime: Path, sids: list[str]) -> None:
    for sid in sids:
        command = ["icacls", str(runtime), "/grant", f"*{sid}:(OI)(CI)(RX)", "/T", "/C"]
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            raise IsolationError("APPCONTAINER_RUNTIME_ACL_GRANT_FAILED: " +
                                 completed.stdout[-500:] + completed.stderr[-500:])


def _remove_runtime_access(runtime: Path, sids: list[str]) -> list[str]:
    errors = []
    for sid in sids:
        completed = subprocess.run(["icacls", str(runtime), "/remove:g", f"*{sid}",
                                    "/T", "/C"], capture_output=True, text=True,
                                   check=False)
        if completed.returncode != 0:
            errors.append(completed.stdout[-500:] + completed.stderr[-500:])
    return errors


def _create_pipe_pair() -> tuple[int, int]:
    sa = _SECURITY_ATTRIBUTES(C.sizeof(_SECURITY_ATTRIBUTES), None, True)
    read_end, write_end = _HANDLE(), _HANDLE()
    if not _kernel.CreatePipe(C.byref(read_end), C.byref(write_end), C.byref(sa), 0):
        raise _winerr("CreatePipe")
    return int(read_end.value), int(write_end.value)


def _noninheritable(handle: int) -> None:
    if not _kernel.SetHandleInformation(_HANDLE(handle), _HANDLE_FLAG_INHERIT, 0):
        raise _winerr("SetHandleInformation")


def _close(handle: int | None) -> None:
    if handle:
        _kernel.CloseHandle(_HANDLE(handle))


def _filetime_value(value: _FILETIME) -> int:
    return (value.dwHighDateTime << 32) | value.dwLowDateTime


def _process_cpu_100ns(process: int) -> int:
    creation, exit_time, kernel, user = _FILETIME(), _FILETIME(), _FILETIME(), _FILETIME()
    if not _kernel.GetProcessTimes(_HANDLE(process), C.byref(creation), C.byref(exit_time),
                                   C.byref(kernel), C.byref(user)):
        raise _winerr("GetProcessTimes")
    return _filetime_value(kernel) + _filetime_value(user)


def _peak_rss(process: int) -> int:
    counters = _PROCESS_MEMORY_COUNTERS_EX()
    counters.cb = C.sizeof(counters)
    if not _psapi.GetProcessMemoryInfo(_HANDLE(process), C.byref(counters), counters.cb):
        raise _winerr("GetProcessMemoryInfo")
    return int(counters.PeakWorkingSetSize)


def _process_identity(process: int) -> dict:
    token = _HANDLE()
    if not _advapi.OpenProcessToken(_HANDLE(process), _TOKEN_QUERY, C.byref(token)):
        raise _winerr("OpenProcessToken")
    try:
        value, needed = W.DWORD(), W.DWORD()
        if not _advapi.GetTokenInformation(token, _TOKEN_IS_APP_CONTAINER,
                                           C.byref(value), C.sizeof(value), C.byref(needed)):
            raise _winerr("GetTokenInformation(TokenIsAppContainer)")
        if value.value != 1:
            raise IsolationError("CHILD_TOKEN_NOT_APPCONTAINER")
        size = W.DWORD()
        _advapi.GetTokenInformation(token, _TOKEN_APP_CONTAINER_SID, None, 0, C.byref(size))
        if not size.value:
            raise IsolationError("CHILD_APPCONTAINER_SID_MISSING")
        raw = C.create_string_buffer(size.value)
        if not _advapi.GetTokenInformation(token, _TOKEN_APP_CONTAINER_SID,
                                           raw, size.value, C.byref(size)):
            raise _winerr("GetTokenInformation(TokenAppContainerSid)")
        sid_ptr = C.cast(raw, C.POINTER(_PSID))[0]
        return {"is_app_container": True, "package_sid": _sid_to_string(sid_ptr)}
    finally:
        _close(token.value)


def _pipe_peek(handle: int) -> int:
    available = W.DWORD()
    if not _kernel.PeekNamedPipe(_HANDLE(handle), None, 0, None,
                                 C.byref(available), None):
        error = C.get_last_error()
        if error in (109, 232):  # ERROR_BROKEN_PIPE / ERROR_NO_DATA
            return -1
        raise _winerr("PeekNamedPipe")
    return int(available.value)


def _read_available(handle: int, amount: int) -> bytes:
    if amount <= 0:
        return b""
    buffer = C.create_string_buffer(amount)
    read = W.DWORD()
    if not _kernel.ReadFile(_HANDLE(handle), buffer, amount, C.byref(read), None):
        error = C.get_last_error()
        if error in (109, 232):
            return b""
        raise _winerr("ReadFile(pipe)")
    return buffer.raw[:read.value]


def _write_all(handle: int, data: bytes) -> None:
    sent = W.DWORD()
    buf = C.create_string_buffer(data)
    if not _kernel.WriteFile(_HANDLE(handle), buf, len(data), C.byref(sent), None):
        raise _winerr("WriteFile(pipe)")
    if sent.value != len(data):
        raise IsolationError("IPC_SHORT_WRITE")


def _bootstrap(consumer_source: str) -> str:
    source_literal = repr(consumer_source)
    return (
        "import sys\n"
        f"_ns={{}}; exec(compile({source_literal}, '<consumer>', 'exec'), _ns, _ns)\n"
        "_fn=_ns.get('consume')\n"
        "if not callable(_fn): raise SystemExit(71)\n"
        "for _line in sys.stdin.buffer:\n"
        " _nonce,_tick,_row=_line[:-1].split(b'\\t',2)\n"
        " _action=_fn(_row)\n"
        " if _action is None or _action=='SKIP': _encoded=b'S'\n"
        " elif type(_action) is int and 0<=_action<16: _encoded=b'R'+bytes((_action,))\n"
        " else: _encoded=b'X'\n"
        " _out=_nonce+b'\\t'+_tick+b'\\t'+_encoded+b'\\n'\n"
        # Python is launched with -u, so the binary stream writes through immediately.
        " sys.stdout.buffer.write(_out)\n"
    )


class _ChildProcess:
    def __init__(self, app_sid: int, app_sid_text: str, runtime: Path,
                 consumer_source: str, app_data: Path):
        self.process = self.thread = self.job = 0
        self.parent_in = self.parent_out = self.parent_err = 0
        self.child_in = self.child_out = self.child_err = 0
        self.attr_list = None
        self.attr_buffer = None
        self.stderr = bytearray()
        self.stdout_buffer = bytearray()
        self.runtime = runtime
        self.app_sid_text = app_sid_text
        self.app_data = app_data
        self.started = 0.0
        self.cpu_samples = []
        self.affinity_mask = 0
        self.identity = None
        try:
            self._launch(app_sid, consumer_source)
        except BaseException:
            self.abort()
            self.close()
            raise

    def _launch(self, app_sid: int, consumer_source: str) -> None:
        global _api_configured
        if not _api_configured:
            _configure_apis()
            _api_configured = True
        # Child stdin, stdout and stderr are the only handles in its inherited set.
        child_stdin_read, parent_stdin_write = _create_pipe_pair()
        parent_stdout_read, child_stdout_write = _create_pipe_pair()
        parent_stderr_read, child_stderr_write = _create_pipe_pair()
        self.child_in, self.parent_in = child_stdin_read, parent_stdin_write
        self.parent_out, self.child_out = parent_stdout_read, child_stdout_write
        self.parent_err, self.child_err = parent_stderr_read, child_stderr_write
        for handle in (self.parent_in, self.parent_out, self.parent_err):
            _noninheritable(handle)

        attr_size = C.c_size_t()
        _kernel.InitializeProcThreadAttributeList(None, 2, 0, C.byref(attr_size))
        self.attr_buffer = C.create_string_buffer(attr_size.value)
        self.attr_list = C.cast(self.attr_buffer, C.c_void_p)
        if not _kernel.InitializeProcThreadAttributeList(self.attr_list, 2, 0,
                                                         C.byref(attr_size)):
            raise _winerr("InitializeProcThreadAttributeList")
        caps = _SECURITY_CAPABILITIES(app_sid, None, 0, 0)
        if not _kernel.UpdateProcThreadAttribute(
                self.attr_list, 0, _PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                C.byref(caps), C.sizeof(caps), None, None):
            raise _winerr("UpdateProcThreadAttribute(SecurityCapabilities)")
        handles = (_HANDLE * 3)(self.child_in, self.child_out, self.child_err)
        if not _kernel.UpdateProcThreadAttribute(
                self.attr_list, 0, _PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                C.byref(handles), C.sizeof(handles), None, None):
            raise _winerr("UpdateProcThreadAttribute(HandleList)")

        si = _STARTUPINFOEX()
        si.StartupInfo.cb = C.sizeof(_STARTUPINFOEX)
        si.StartupInfo.dwFlags = 0x00000100  # STARTF_USESTDHANDLES
        si.StartupInfo.hStdInput = _HANDLE(self.child_in)
        si.StartupInfo.hStdOutput = _HANDLE(self.child_out)
        si.StartupInfo.hStdError = _HANDLE(self.child_err)
        si.lpAttributeList = self.attr_list
        exe = str(Path(sys.executable).resolve())
        cmdline = subprocess.list2cmdline([exe, "-I", "-S", "-u", "-c",
                                           _bootstrap(consumer_source)])
        command_buffer = C.create_unicode_buffer(cmdline)
        pi = _PROCESS_INFORMATION()
        self.started = time.perf_counter()
        # NULL lpEnvironment inherits the caller's environment. Temporarily reduce
        # that process environment under a lock while CreateProcess snapshots it;
        # also move the drive's current-directory slot away from the project tree.
        # This avoids passing secrets and avoids custom-block parsing ambiguity.
        with _ENV_LOCK:
            saved_env = dict(os.environ)
            old_cwd = os.getcwd()
            safe_env = {
                "SystemRoot": os.environ.get("SystemRoot", r"C:\Windows"),
                "WINDIR": os.environ.get("WINDIR", os.environ.get("SystemRoot", r"C:\Windows")),
                "PATH": str(self.runtime) + os.pathsep +
                        str(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"),
                "USERPROFILE": str(self.app_data), "LOCALAPPDATA": str(self.app_data),
                "APPDATA": str(self.app_data), "TEMP": str(self.app_data),
                "TMP": str(self.app_data),
            }
            try:
                os.environ.clear()
                os.environ.update(safe_env)
                os.chdir(self.runtime)
                if not _kernel.CreateProcessW(
                        exe, command_buffer, None, None, True,
                        _CREATE_SUSPENDED | _EXTENDED_STARTUPINFO_PRESENT | _CREATE_NO_WINDOW,
                        None, str(self.runtime), C.byref(si), C.byref(pi)):
                    error = C.get_last_error()
                    raise IsolationError(f"CreateProcessW(AppContainer): {C.WinError(error)}")
            finally:
                os.chdir(old_cwd)
                os.environ.clear()
                os.environ.update(saved_env)
        self.process, self.thread = int(pi.hProcess), int(pi.hThread)
        # The process is still suspended. Job limits and affinity are in force before
        # any consumer instruction executes; descendants cannot leave the job.
        self.job = int(_kernel.CreateJobObjectW(None, None))
        if not self.job:
            raise _winerr("CreateJobObjectW")
        limits = _JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        limits.BasicLimitInformation.LimitFlags = (
            _JOB_OBJECT_LIMIT_ACTIVE_PROCESS | _JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE)
        limits.BasicLimitInformation.ActiveProcessLimit = 1
        if not _kernel.SetInformationJobObject(
                _HANDLE(self.job), _JOB_OBJECT_EXTENDED_LIMIT_INFORMATION,
                C.byref(limits), C.sizeof(limits)):
            raise _winerr("SetInformationJobObject")
        if not _kernel.AssignProcessToJobObject(_HANDLE(self.job), _HANDLE(self.process)):
            raise _winerr("AssignProcessToJobObject")
        if not _kernel.SetProcessAffinityMask(_HANDLE(self.process), 1):
            raise _winerr("SetProcessAffinityMask(one core)")
        self.affinity_mask = 1
        self.identity = _process_identity(self.process)
        if self.identity["package_sid"] != self.app_sid_text:
            raise IsolationError("CHILD_APPCONTAINER_SID_MISMATCH")
        for handle in (self.child_in, self.child_out, self.child_err):
            _close(handle)
        self.child_in = self.child_out = self.child_err = 0
        if _kernel.ResumeThread(_HANDLE(self.thread)) == 0xFFFFFFFF:
            raise _winerr("ResumeThread")

    def _sample(self) -> tuple[int, int]:
        cpu = _process_cpu_100ns(self.process)
        rss = _peak_rss(self.process)
        self.cpu_samples.append(cpu)
        if cpu > int(CPU_LIMIT_SECONDS * 10_000_000):
            raise ChildFailure(f"EPISODE_CPU_LIMIT_EXCEEDED:{cpu / 10_000_000:.6f}s")
        if rss > RSS_LIMIT_BYTES:
            raise ChildFailure("EPISODE_PEAK_RSS_LIMIT_EXCEEDED")
        return cpu, rss

    def _drain_stderr(self) -> None:
        available = _pipe_peek(self.parent_err)
        if available < 0:
            return
        if available:
            self.stderr.extend(_read_available(self.parent_err,
                                               min(available, MAX_STDERR_BYTES + 1)))
            if len(self.stderr) > MAX_STDERR_BYTES:
                raise ChildFailure("CHILD_STDERR_LIMIT_EXCEEDED")

    def _read_response(self, tick: int, nonce: str) -> object:
        deadline = time.perf_counter() + TICK_TIMEOUT_SECONDS
        while True:
            self._sample()
            self._drain_stderr()
            available = _pipe_peek(self.parent_out)
            if available < 0:
                self._drain_stderr()
                code = W.DWORD()
                _kernel.GetExitCodeProcess(_HANDLE(self.process), C.byref(code))
                detail = bytes(self.stderr).decode("utf-8", "replace")[-1000:]
                raise ChildFailure(f"CHILD_EXITED_BEFORE_ACTION_TICK_{tick}:exit={code.value}:"
                                   f"stderr={detail}")
            if available:
                self.stdout_buffer.extend(_read_available(self.parent_out,
                                                          min(available, 65537)))
                if len(self.stdout_buffer) > 65536:
                    raise ChildFailure("CHILD_RESPONSE_TOO_LARGE")
                newline = self.stdout_buffer.find(b"\n")
                if newline >= 0:
                    line = bytes(self.stdout_buffer[:newline])
                    extra = bytes(self.stdout_buffer[newline + 1:])
                    self.stdout_buffer.clear()
                    if extra:
                        raise ChildFailure("CHILD_EXTRA_OR_EARLY_RESPONSE")
                    try:
                        response_nonce, response_tick, action_bytes = line.split(b"\t", 2)
                        response_tick = int(response_tick)
                        if action_bytes == b'S':
                            response_action = "SKIP"
                        elif len(action_bytes) == 2 and action_bytes[:1] == b'R':
                            response_action = action_bytes[1]
                        else:
                            response_action = "INVALID_ACTION"
                    except (UnicodeDecodeError, ValueError) as exc:
                        raise ChildFailure("CHILD_RESPONSE_MALFORMED") from exc
                    if response_nonce.decode("ascii", "replace") != nonce or response_tick != tick:
                        raise ChildFailure("CHILD_RESPONSE_DESYNCHRONIZED")
                    return response_action
            if _kernel.WaitForSingleObject(_HANDLE(self.process), 0) == _WAIT_OBJECT_0:
                raise ChildFailure(f"CHILD_EXITED_BEFORE_ACTION_TICK_{tick}")
            if time.perf_counter() >= deadline:
                raise ChildFailure(f"CHILD_ACTION_TIMEOUT_TICK_{tick}")
            time.sleep(0.001)

    def release_and_receive(self, tick: int, row: bytes) -> object:
        nonce = secrets.token_hex(16)
        message = nonce.encode("ascii") + b"\t" + f"{tick:03d}".encode("ascii") + b"\t" + row
        # Parent emits exactly one current row and waits for its challenged action.
        _write_all(self.parent_in, message)
        action = self._read_response(tick, nonce)
        cpu, rss = self._sample()
        # Catch queued duplicate output before the supervisor advances the tape.
        if _pipe_peek(self.parent_out) > 0:
            raise ChildFailure("CHILD_EXTRA_OR_EARLY_RESPONSE")
        self._drain_stderr()
        return action

    def finish(self) -> dict:
        _close(self.parent_in)
        self.parent_in = 0
        deadline = time.perf_counter() + TICK_TIMEOUT_SECONDS
        while _kernel.WaitForSingleObject(_HANDLE(self.process), 1) == _WAIT_TIMEOUT:
            self._sample()
            self._drain_stderr()
            if _pipe_peek(self.parent_out) > 0:
                raise ChildFailure("CHILD_OUTPUT_AFTER_FINAL_ACTION")
            if time.perf_counter() >= deadline:
                raise ChildFailure("CHILD_SHUTDOWN_TIMEOUT")
        self._drain_stderr()
        if self.stdout_buffer or _pipe_peek(self.parent_out) > 0:
            raise ChildFailure("CHILD_OUTPUT_AFTER_FINAL_ACTION")
        exit_code = W.DWORD()
        if not _kernel.GetExitCodeProcess(_HANDLE(self.process), C.byref(exit_code)):
            raise _winerr("GetExitCodeProcess")
        cpu = _process_cpu_100ns(self.process)
        rss = _peak_rss(self.process)
        if cpu > int(CPU_LIMIT_SECONDS * 10_000_000):
            raise ChildFailure(f"EPISODE_CPU_LIMIT_EXCEEDED:{cpu / 10_000_000:.6f}s")
        if rss > RSS_LIMIT_BYTES:
            raise ChildFailure("EPISODE_PEAK_RSS_LIMIT_EXCEEDED")
        if exit_code.value != 0:
            raise ChildFailure(f"CHILD_EXIT_CODE_{exit_code.value}")
        elapsed = time.perf_counter() - self.started
        increments = [b - a for a, b in zip(self.cpu_samples, self.cpu_samples[1:]) if b > a]
        gcd = math.gcd(*increments) if increments else 0
        return {"pid": int(self._pid()), "exit_code": int(exit_code.value),
                "identity": self.identity, "affinity_mask": self.affinity_mask,
                "process_cpu_seconds": cpu / 10_000_000,
                "peak_rss_bytes": rss, "monotonic_wall_seconds": elapsed,
                "cpu_positive_steps": len(increments),
                "cpu_positive_step_gcd_100ns": gcd,
                "cpu_qualified": bool(len(increments) >= 20 and gcd < 10_000),
                "stderr": bytes(self.stderr).decode("utf-8", "replace")}

    def _pid(self) -> int:
        # GetProcessId is stable while the process handle is retained.
        return int(_kernel.GetProcessId(_HANDLE(self.process)))

    def abort(self) -> None:
        if self.job:
            _kernel.TerminateJobObject(_HANDLE(self.job), 0xD128)
        elif self.process:
            _kernel.TerminateProcess(_HANDLE(self.process), 0xD128)
        if self.process:
            _kernel.WaitForSingleObject(_HANDLE(self.process), 5000)

    def close(self) -> None:
        for handle in (self.parent_in, self.parent_out, self.parent_err,
                       self.child_in, self.child_out, self.child_err,
                       self.thread, self.process, self.job):
            _close(handle)
        self.parent_in = self.parent_out = self.parent_err = 0
        self.child_in = self.child_out = self.child_err = 0
        self.thread = self.process = self.job = 0
        if self.attr_list:
            _kernel.DeleteProcThreadAttributeList(self.attr_list)
            self.attr_list = None
            self.attr_buffer = None


class IsolatedRunner:
    """Owns two private consumer identities and runs one fresh child per episode."""

    def __init__(self):
        _check_windows()
        global _api_configured
        if not _api_configured:
            _configure_apis()
            _api_configured = True
        self.runtime = Path(sys.executable).resolve().parent
        self.names = [APP_CONTAINER_PREFIX + uuid.uuid4().hex,
                      APP_CONTAINER_PREFIX + uuid.uuid4().hex]
        self.sids: list[int] = []
        self.sid_texts: list[str] = []
        self.app_data: list[Path] = []
        self.acl_installed = False
        self.closed = False
        try:
            for name in self.names:
                sid, sid_text = _profile_create(name)
                self.sids.append(sid)
                self.sid_texts.append(sid_text)
                self.app_data.append(_appcontainer_folder(sid_text))
            _grant_runtime_access(self.runtime, self.sid_texts)
            self.acl_installed = True
        except BaseException:
            self.close()
            raise

    def run_episode(self, tape: bytes, consumer_sources: tuple[str, str], quota: int = 8):
        if self.closed:
            raise IsolationError("RUNNER_CLOSED")
        if len(consumer_sources) != 2 or any(type(s) is not str for s in consumer_sources):
            raise ValueError("exactly two scripted consumer source strings required")
        rows = tape.splitlines(keepends=True)
        if len(rows) != 256 or any(not row.endswith(b"\n") for row in rows):
            raise ValueError("canonical 256-row tape required")
        from lab002_synthetic_s20 import QuotaLedger, decode_tape
        decode_tape(tape)
        ledgers = [QuotaLedger(quota), QuotaLedger(quota)]
        action_history, transcripts, resources = [[], []], [[], []], [None, None]
        children = []
        try:
            # Keep both identities' private storage in place until both scripts
            # have exited, so the second adversary can test cross-identity denial.
            for path in self.app_data:
                _clear_private_state(path)
            for index, source in enumerate(consumer_sources):
                child = _ChildProcess(self.sids[index], self.sid_texts[index],
                                      self.runtime, source, self.app_data[index])
                children.append(child)
                transcripts[index] = []
                for tick, row in enumerate(rows):
                    action = child.release_and_receive(tick, row)
                    try:
                        outcome = ledgers[index].apply(action, tick)
                    except ValueError as exc:
                        raise ChildFailure(f"CHILD_ACTION_INVALID_TICK_{tick}") from exc
                    action_history[index].append(outcome)
                    transcripts[index].append(row)
                resources[index] = child.finish()
                child.close()
                children[-1] = None
        except BaseException:
            for child in children:
                if child is not None:
                    child.abort()
                    child.close()
            raise
        finally:
            for path in self.app_data:
                _clear_private_state(path)
        return {"input_sha256": hashlib.sha256(tape).hexdigest(),
                "consumed_sha256": [hashlib.sha256(b"".join(x)).hexdigest()
                                    for x in transcripts],
                "byte_identical": transcripts[0] == transcripts[1],
                "action_histories": action_history,
                "ledgers": [ledger.snapshot() for ledger in ledgers],
                "resources": resources,
                "isolation": {"mechanism": "Windows AppContainer low-integrity token",
                              "appcontainer_sids": self.sid_texts,
                              "no_capabilities_granted": True,
                              "environment": ["SystemRoot", "WINDIR"],
                              "inherited_handles": ["stdin", "stdout", "stderr"],
                              "tape_or_truth_files_granted": False}}

    def probe_once(self, row: bytes, consumer_source: str, index: int = 0,
                   clear_state: bool = True) -> dict:
        """Run one adversarial access probe against a single released row."""
        if self.closed or index not in (0, 1):
            raise IsolationError("RUNNER_CLOSED_OR_BAD_CONSUMER_INDEX")
        from lab002_synthetic_s20 import validate_row
        if not row.endswith(b"\n") or validate_row(json.loads(row)) is None:
            raise ValueError("one canonical observation row required")
        if clear_state:
            for path in self.app_data:
                _clear_private_state(path)
        child = None
        try:
            child = _ChildProcess(self.sids[index], self.sid_texts[index],
                                  self.runtime, consumer_source, self.app_data[index])
            action = child.release_and_receive(0, row)
            resources = child.finish()
            return {"action": action, "resources": resources}
        except BaseException:
            if child is not None:
                child.abort()
            raise
        finally:
            if child is not None:
                child.close()
            if clear_state:
                for path in self.app_data:
                    _clear_private_state(path)

    def probe_pair(self, row: bytes, consumer_sources: tuple[str, str]) -> list[dict]:
        """Probe two isolated consumer identities without sharing AppContainer data."""
        if len(consumer_sources) != 2:
            raise ValueError("exactly two scripted consumers required")
        for path in self.app_data:
            _clear_private_state(path)
        results = []
        try:
            for index, source in enumerate(consumer_sources):
                results.append(self.probe_once(row, source, index=index, clear_state=False))
            return results
        finally:
            for path in self.app_data:
                _clear_private_state(path)

    def close(self):
        if self.closed:
            return
        errors = []
        if self.acl_installed:
            errors.extend(_remove_runtime_access(self.runtime, self.sid_texts))
            self.acl_installed = False
        for name in self.names[:len(self.sids)]:
            try:
                _profile_delete(name)
            except IsolationError as exc:
                errors.append(str(exc))
        self.closed = True
        if errors:
            raise IsolationError("ISOLATION_CLEANUP_FAILED: " + "; ".join(errors))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
        return False


def replay_two_isolated(tape: bytes, consumer_sources: tuple[str, str], quota: int = 8,
                        runner: IsolatedRunner | None = None) -> dict:
    """Run two deterministic mechanics scripts in separate AppContainer children."""
    if runner is not None:
        return runner.run_episode(tape, consumer_sources, quota)
    with IsolatedRunner() as owned_runner:
        return owned_runner.run_episode(tape, consumer_sources, quota)
