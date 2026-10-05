"""Host broker for five fresh isolated synthetic clock diagnostics.

Only a new external stage receives ACLs. No contestant/label/data contents are
staged or opened. Reuses the byte-pinned D079 native launcher and bootstrap.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import time

REPO = Path(__file__).resolve().parents[2]
EXP = REPO / 'experiments/LAB-001-fly-characterization/manifests'
S50 = REPO / 'scripts/a5_s50'
HERE = Path(__file__).resolve().parent


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()


def pin(path):
    data = Path(path).read_bytes()
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def require(path, expected):
    assert pin(path) == {k: expected[k] for k in ('bytes', 'sha256')}, str(path)


def frozen_inputs():
    # Immutable trust roots accepted by D078/D080, independent of current files.
    require(EXP / 'a5-s50-d079/checkpoint.json', {
        'bytes': 21736, 'sha256': '712f15a9556648f898ce7047b434e26d312c5ab5c2f73d8bf3db16f19b479990'})
    require(EXP / 'a5-s40-d077/checkpoint.json', {
        'bytes': 24632, 'sha256': '205af80eb4fcb69e966fb9ecf1b761b9dc81584f4068b932432b11fc4949dfac'})
    d79 = json.loads((EXP / 'a5-s50-d079/checkpoint.json').read_bytes())
    d77 = json.loads((EXP / 'a5-s40-d077/checkpoint.json').read_bytes())
    for relative, expected in {**d77['source_config_pins'],
                               **d79['source_config_protocol_pins']}.items():
        require(REPO / relative, expected)
    require(EXP / 'a5-s20-d074/dataset-manifest.json', {
        'bytes': 2344, 'sha256': '546e06e0d0e3152cdcbc2c910fbbcf217aa301463adbd7078cb4405a4d24b912'})
    require(EXP / 'a5-s50-d079/preflight.json', d79['committed_evidence_pins']['preflight.json'])
    reference = json.loads((EXP / 'a5-s50-d079/preflight.json').read_bytes())['host']['runtime']
    require(EXP / 'a5-s40-d077/selected-code-config.json', {
        'bytes': 688, 'sha256': '924679e1af8e2a669402845bc98c13a7e11b325fef7b0918ae70a0aee0a77a30'})
    require(EXP / 'a5-s50-d079/selected-fly-config.json', d79['committed_evidence_pins']['selected-fly-config.json'])
    dm = json.loads((EXP / 'a5-s20-d074/dataset-manifest.json').read_bytes())
    require(sys.executable, dm['runtime']['interpreter'])
    return d79, d77, dm, reference


def forbidden_paths(destination, d77, d79):
    for name, key in (('a5-s20-d074', 'd074_checkpoint'), ('a5-s30-d076', 'd076_checkpoint')):
        require(EXP / name / 'checkpoint.json', d79[key])
    d74 = json.loads((EXP / 'a5-s20-d074/checkpoint.json').read_bytes())
    d76 = json.loads((EXP / 'a5-s30-d076/checkpoint.json').read_bytes())
    probes = []
    for build in map(Path, d74['dataset_paths']):
        for relative in ('locked/contestant', 'locked/evaluator', 'dev/contestant', 'dev/evaluator'):
            probes.append({'path': str(build / relative), 'directory': True})
        for relative in ('locked/contestant/F01-0-regular.jsonl',
                         'locked/evaluator/F01-0-regular.raw.jsonl',
                         'locked/evaluator/F01-0-regular.ledger.json'):
            probes.append({'path': str(build / relative), 'directory': False})
    for key in ('locked_labels_audit_only', 'build1_labels_v5', 'build2_labels_v5', 'dev_labels_final'):
        probes.append({'path': d76['external_artifacts'][key]['path'], 'directory': False})
    for root in (REPO, destination.parent, Path(d77['external_cycle_path']) / 'scorer/out',
                 Path(d79['external_cycle_path']) / 'scorer/out'):
        probes.append({'path': str(root), 'directory': True})
    # Existence checks only; native child probes consume zero forbidden bytes.
    for item in probes:
        assert Path(item['path']).exists(), item['path']
    return probes


def run(destination):
    assert platform.python_version() == '3.14.4'
    destination = destination.resolve()
    assert not destination.is_relative_to(REPO)
    assert not REPO.is_relative_to(destination)
    d79, d77, dm, reference = frozen_inputs()
    state = (REPO / 'current_state.md').read_text(encoding='utf-8')
    assert '\nstate_id: S60\n' in state
    destination.mkdir(parents=True, exist_ok=False)
    runtime = destination / 'runtime'
    runtime.mkdir()
    original = Path(sys.executable).parent
    shutil.copyfile(sys.executable, runtime / 'python.exe')
    for source in original.glob('*.dll'):
        shutil.copyfile(source, runtime / source.name)
    for name in ('Lib', 'DLLs'):
        shutil.copytree(original / name, runtime / name, ignore=shutil.ignore_patterns(
            'site-packages', '__pycache__', 'test', 'tests', 'idlelib', 'turtledemo', 'ensurepip'))
    runtime_pins = {str(p.relative_to(destination)): pin(p)
                    for p in sorted(runtime.rglob('*')) if p.is_file()}
    relative_pins = {str(p.relative_to(runtime)): pin(p)
                     for p in sorted(runtime.rglob('*')) if p.is_file()}
    assert relative_pins == reference, 'runtime differs from frozen D079 catalog'
    probes = forbidden_paths(destination, d77, d79)
    source_pins = {str(p.relative_to(REPO)): pin(p) for p in
                   (Path(__file__), HERE / 'a5_s60_timer_worker.py',
                    S50 / 'a5_s50_windows.py', S50 / 'a5_s50_probe.py')}
    (destination / 'preflight.json').write_bytes(canonical({
        'scope': 'synthetic timer prerequisite only; no controller or data',
        'runtime_pins': runtime_pins, 'source_pins': source_pins,
        'runtime_catalog_equals_frozen_D079': True,
        'frozen_runtime_preflight_pin': d79['committed_evidence_pins']['preflight.json'],
        'interpreter': dm['runtime']['interpreter'],
        'protocol_sha256': d79['source_config_protocol_pins'][
            'experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md']['sha256'],
        'frozen_code': pin(EXP / 'a5-s40-d077/selected-code-config.json'),
        'frozen_fly': pin(EXP / 'a5-s50-d079/selected-fly-config.json'),
        'locked_contents_opened': False,
    }))
    sys.path.insert(0, str(S50))
    from a5_s50_windows import Container, K, check
    reports, launches = [], []
    for repetition in range(5):
        # Integrity before EVERY new process, including all copied runtime files.
        frozen_inputs()
        for relative, expected in source_pins.items(): require(REPO / relative, expected)
        for relative, expected in runtime_pins.items(): require(destination / relative, expected)
        stage = destination / f'probe-{repetition}'
        stage.mkdir()
        for name in ('code', 'inputs', 'out', 'control'): (stage / name).mkdir()
        for source in (HERE / 'a5_s60_timer_worker.py', S50 / 'a5_s50_probe.py'):
            expected = source_pins[str(source.relative_to(REPO))]
            content = source.read_bytes()
            assert {'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest()} == expected
            (stage / 'code' / source.name).write_bytes(content)
            require(stage / 'code' / source.name, expected)
        (stage / 'inputs/positive-control.json').write_bytes(b'{}\n')
        config = {'forbidden': probes, 'read_only': ['inputs/positive-control.json']}
        (stage / 'probe-config.json').write_bytes(canonical(config))
        container = Container(destination)
        task = None
        try:
            container.grant(destination, inherit=False)
            container.grant(runtime)
            container.grant(stage, inherit=False)
            for name in ('code', 'inputs', 'control'): container.grant(stage / name)
            container.grant(stage / 'probe-config.json', inherit=False)
            container.grant(stage / 'out', mode='M')
            task = container.launch(runtime / 'python.exe', stage / 'code/a5_s60_timer_worker.py',
                                    [stage], stage / 'out')
            launch = {k: v for k, v in task.items()
                      if k not in ('process', 'thread', 'job', 'attrs')}
            launch['repetition'] = repetition
            print(f'fresh synthetic timer probe {repetition}: PID {launch["pid"]}', flush=True)
            released = False
            while True:
                status = K.WaitForSingleObject(task['process'], 0)
                if status == 0:
                    code = W.DWORD()
                    check(K.GetExitCodeProcess(task['process'], C.byref(code)))
                    exit_code = code.value
                    break
                if status != 258:
                    check(False)
                if not released and (stage / 'out/probe-ready.json').exists():
                    proof = json.loads((stage / 'out/isolation-raw.json').read_bytes())
                    expected = [{'path': str(Path(item['path'])), 'operation': op, 'winerror': 5}
                                for item in probes
                                for op in (('open', 'list') if item['directory'] else ('open',))]
                    assert proof['status'] == 'PASS' and proof['token_is_appcontainer']
                    assert proof['denied'] == expected
                    assert proof['read_only_positive_controls'] == config['read_only']
                    proof_file = destination / f'isolation-{launch["pid"]}.json'
                    with proof_file.open('xb') as f: f.write(canonical(proof))
                    container.revoke(stage / 'probe-config.json')
                    (stage / 'out/isolation-raw.json').unlink()
                    temporary = stage / 'control/release.tmp'
                    temporary.write_bytes(canonical({'status': 'PASS', 'proof_file': proof_file.name}))
                    os.replace(temporary, stage / 'control/probe-release.json')
                    released = True
                time.sleep(.05)
            launch['exit_code'] = exit_code
            (destination / f'launch-{repetition}.json').write_bytes(canonical(launch))
            assert released and exit_code == 0, (stage, exit_code)
            report = json.loads((stage / 'out/timer-report.json').read_bytes())
            assert report['pid'] == launch['pid']
            assert report['affinity_mask'] == launch['affinity_mask']
            reports.append(report)
            launches.append(launch)
        finally:
            if task is not None:
                # This broker owns ALL handles until here, on success or failure.
                # Closing the job aborts the WHOLE diagnostic if still running.
                K.CloseHandle(task['job'])
                K.WaitForSingleObject(task['process'], 5000)
                for name in ('thread', 'process'): K.CloseHandle(task[name])
                K.DeleteProcThreadAttributeList(task['attrs'])
            container.close()
    aggregate = {
        'scope': 'five fresh synthetic clock probes, NOT S70 controller repetitions',
        'processes': launches, 'reports': reports,
        'timer_prerequisite': 'BLOCKED' if any(r['readiness']['timer_prerequisite'] == 'BLOCKED'
                                              for r in reports) else 'REQUIRES_FURTHER_VALIDATION',
        'S60_exit_PASS': False, 'S70_execution': False, 'controller_execution': False,
        'locked_contents_opened': False, 'cost_advantage_claim': False,
    }
    (destination / 'timer-resolution.json').write_bytes(canonical(aggregate))
    print(aggregate['timer_prerequisite'], flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('destination', type=Path)
    run(p.parse_args().destination)
