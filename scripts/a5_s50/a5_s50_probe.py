"""Executed inside the exact AppContainer used for each S50 process."""
import ctypes as C
from ctypes import wintypes as W
import json
from pathlib import Path
import sys
import time

def verify(root):
    root = Path(root)
    K, A = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('advapi32', use_last_error=True)
    K.GetCurrentProcess.restype = W.HANDLE
    A.OpenProcessToken.argtypes = [W.HANDLE, W.DWORD, C.POINTER(W.HANDLE)]
    A.GetTokenInformation.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD, C.POINTER(W.DWORD)]
    K.CloseHandle.argtypes = [W.HANDLE]
    K.CreateFileW.argtypes = [W.LPCWSTR, W.DWORD, W.DWORD, C.c_void_p,
                             W.DWORD, W.DWORD, W.HANDLE]
    K.CreateFileW.restype = W.HANDLE
    token, size, is_container = W.HANDLE(), W.DWORD(), W.DWORD()
    if not A.OpenProcessToken(K.GetCurrentProcess(), 8, C.byref(token)):
        raise C.WinError(C.get_last_error())
    try:
        if not A.GetTokenInformation(token, 29, C.byref(is_container), 4, C.byref(size)):
            raise C.WinError(C.get_last_error())
        assert is_container.value == 1
    finally:
        K.CloseHandle(token)
    config = json.loads((root / 'probe-config.json').read_bytes())
    results = []
    for item in config['forbidden']:
        path = Path(item['path'])
        for operation in ('open', 'list') if item['directory'] else ('open',):
            try:
                if operation == 'list':
                    list(path.iterdir())
                else:
                    handle = K.CreateFileW(str(path), 0x80000000, 7, None, 3,
                                           0x02000000 if item['directory'] else 0, None)
                    if handle == C.c_void_p(-1).value:
                        raise C.WinError(C.get_last_error())
                    K.CloseHandle(handle)  # Consume no forbidden contents on breach.
            except OSError as e:
                if e.winerror != 5:
                    raise AssertionError(f'{path}: expected ACCESS_DENIED, got {e}') from e
                results.append({'path': str(path), 'operation': operation, 'winerror': 5})
            else:
                raise AssertionError(f'ISOLATION BREACH: {operation} {path}')
    for name in config['read_only']:
        path = root / name
        with path.open('rb'):
            pass
        try:
            with path.open('r+b'):
                pass
        except OSError as e:
            assert e.winerror == 5 or (e.winerror is None and e.errno == 13)
        else:
            raise AssertionError('staged input is writable')
    result = {'status': 'PASS', 'token_is_appcontainer': True,
              'denied': results, 'read_only_positive_controls': config['read_only']}
    out=root/'out'
    (out/'isolation-raw.json').write_text(json.dumps(result,sort_keys=True)+'\n',encoding='utf-8')
    (out/'probe-ready.json').write_text('{}\n',encoding='utf-8')
    # Trusted bootstrap only: wait before contestant/evaluator import. The host
    # retains raw proof outside our readable tree and revokes path metadata.
    handle=K.CreateFileW(str(root/'control/child-write-probe'),0x40000000,7,None,1,0,None)
    assert handle==C.c_void_p(-1).value and C.get_last_error()==5
    while not (root/'control/probe-release.json').exists():time.sleep(.05)
    with (root/'control/probe-release.json').open() as f:release=json.load(f)
    assert release['status']=='PASS'
    handle=K.CreateFileW(str(root/'probe-config.json'),0x80000000,7,None,3,0,None)
    assert handle==C.c_void_p(-1).value and C.get_last_error()==5
    assert not (out/'isolation-raw.json').exists()
    handle=K.CreateFileW(str(root.parent/release['proof_file']),0x80000000,7,None,3,0,None)
    assert handle==C.c_void_p(-1).value and C.get_last_error()==5
    sanitized={'status':'PASS','token_is_appcontainer':True,
               'denied':[{'probe_index':i,'operation':row['operation'],'winerror':5}
                         for i,row in enumerate(results)],
               'probe_metadata_native_denied_after_bootstrap':True,
               'host_proof_native_denied':True,
               'host_release_channel_native_write_denied':True,
               'read_only_positive_controls':config['read_only']}
    del config,result,results,item,path
    (out/'isolation.json').write_text(json.dumps(sanitized,sort_keys=True)+'\n',encoding='utf-8')
    return sanitized

if __name__ == '__main__':
    try:
        verify(sys.argv[1])
    except BaseException:
        import traceback
        (Path(sys.argv[1]) / 'out' / 'error.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
