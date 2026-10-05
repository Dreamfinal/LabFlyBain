"""Dev-only frozen paired benchmark broker. No calibration or locked execution.

Controller processes receive two opaque wire files only. All run identities,
ordering recipes, labels and prior results remain in the host-only stage root.
ACL mutations are confined to a newly created external destination.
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
import uuid

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EXP = REPO / 'experiments/LAB-001-fly-characterization/manifests'
sys.path.insert(0, str(HERE))
from a5_s60_timer_probe import frozen_inputs, forbidden_paths, pin, require, canonical
from a5_s60_measurement import host_attestation
sys.path.insert(0, str(REPO / 'scripts/a5_s50'))
from a5_s50_windows import Container, K, check
K.GetProcessTimes.argtypes = [W.HANDLE, *([C.POINTER(W.FILETIME)] * 4)]
K.GetProcessTimes.restype = W.BOOL


def ordering(family, run, repetition):
    if family not in tuple(f'F{i:02}' for i in range(1, 14)) or not 0 <= run < 64:
        raise ValueError('invalid frozen ordering identity')
    if type(repetition) is not int or not 0 <= repetition < 5:
        raise ValueError('invalid repetition')
    # Section 8 uses the locked namespace even in this dev wiring test.
    message = f'A5-PCV1/locked/{family}/{run}/order/0'.encode()
    first = int.from_bytes(hashlib.sha256(message).digest()[:8], 'big') % 2
    pair = ['Fly', 'Code'] if first == 0 else ['Code', 'Fly']
    return pair if repetition % 2 == 0 else pair[::-1]


def wait_release(container, task, stage, destination, probes, controls):
    released = False
    deadline = time.monotonic() + 300
    while True:
        status = K.WaitForSingleObject(task['process'], 0)
        if status == 0:
            code = W.DWORD()
            check(K.GetExitCodeProcess(task['process'], C.byref(code)))
            assert released and code.value == 0, (stage, code.value)
            return
        if status != 258:
            check(False)
        if time.monotonic() > deadline:
            raise TimeoutError('whole run aborted; no skipped updates or continuation')
        if not released and (stage / 'out/probe-ready.json').exists():
            proof = json.loads((stage / 'out/isolation-raw.json').read_bytes())
            expected = [{'path': str(Path(item['path'])), 'operation': op, 'winerror': 5}
                        for item in probes
                        for op in (('open', 'list') if item['directory'] else ('open',))]
            assert proof['status'] == 'PASS' and proof['token_is_appcontainer']
            assert proof['denied'] == expected
            assert proof['read_only_positive_controls'] == controls
            proof_file = destination / f'isolation-{stage.name}.json'
            with proof_file.open('xb') as f:
                f.write(canonical(proof))
            container.revoke(stage / 'probe-config.json')
            (stage / 'out/isolation-raw.json').unlink()
            temporary = stage / 'control/release.tmp'
            temporary.write_bytes(canonical({'status': 'PASS', 'proof_file': proof_file.name}))
            os.replace(temporary, stage / 'control/probe-release.json')
            released = True
        time.sleep(.01)


def prepare_stage(destination, sources, source_pins, data, warm_bytes, probes):
    stage = destination / ('p-' + uuid.uuid4().hex)
    stage.mkdir()
    for name in ('code', 'inputs', 'out', 'control'):
        (stage / name).mkdir()
    for name, source in sources.items():
        shutil.copyfile(source, stage / 'code' / name)
        require(stage / 'code' / name, source_pins[str(source.relative_to(REPO))])
    (stage / 'inputs/input.jsonl').write_bytes(data)
    (stage / 'inputs/warmup.jsonl').write_bytes(warm_bytes)
    controls = ['inputs/input.jsonl', 'inputs/warmup.jsonl']
    (stage / 'probe-config.json').write_bytes(canonical({
        'forbidden': probes, 'read_only': controls}))
    return stage


def cleanup_all(actions):
    """Attempt every owned cleanup even if one operation fails; then fail closed."""
    first_error = None
    for action in actions:
        try:
            action()
        except BaseException as error:
            if first_error is None:
                first_error = error
    if first_error is not None:
        raise first_error


def run(destination, limit=None):
    assert platform.python_version() == '3.14.4'
    assert sys.flags.optimize == 0, 'assertion guards require nonoptimized runtime'
    destination = destination.resolve()
    assert not destination.is_relative_to(REPO) and not REPO.is_relative_to(destination)
    assert '\nstate_id: S60\n' in (REPO / 'current_state.md').read_text(encoding='utf-8')
    d79, d77, dm, reference = frozen_inputs()
    d74 = json.loads((EXP / 'a5-s20-d074/checkpoint.json').read_bytes())
    build = Path(d74['dataset_paths'][0])
    require(build / 'split-registry.json', d74['artifacts']['split-registry.json'])
    registry = json.loads((build / 'split-registry.json').read_bytes())
    entries = [entry for entry in registry['streams'] if entry['split'] == 'dev']
    assert len(entries) == 336
    if limit is not None:
        assert 1 <= limit <= 336
        entries = entries[:limit]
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
    runtime_pins = {str(p.relative_to(runtime)): pin(p)
                    for p in sorted(runtime.rglob('*')) if p.is_file()}
    assert runtime_pins == reference, 'complete runtime differs from frozen D079'
    sources = {
        'benchmark.py': REPO / 'src/labflybain/a5_v1/benchmark.py',
        'payload.py': REPO / 'src/labflybain/a5_v1/payload.py',
        'a5_s60_benchmark_worker.py': HERE / 'a5_s60_benchmark_worker.py',
        'a5_s50_probe.py': REPO / 'scripts/a5_s50/a5_s50_probe.py',
        'measurement.py': HERE / 'a5_s60_measurement.py',
    }
    source_pins = {str(p.relative_to(REPO)): pin(p) for p in
                   [Path(__file__), *sources.values()]}
    for relative, expected in source_pins.items():
        snapshot = destination / 'source-snapshot' / relative
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPO / relative, snapshot)
        require(snapshot, expected)
    probes = forbidden_paths(destination, d77, d79)
    for filename in ('preflight.json', 'launches.jsonl', 'pairs.jsonl', 'progress.json'):
        probes.append({'path': str(destination / filename), 'directory': False})
    # The host files exist before the native denial probes begin.
    (destination / 'launches.jsonl').touch(exist_ok=False)
    (destination / 'pairs.jsonl').touch(exist_ok=False)
    (destination / 'progress.json').write_bytes(canonical({'completed': 0}))
    mapped = []
    warmup = build / 'dev/contestant/F01-0-regular.jsonl'
    warm_entry = next(e for e in registry['streams'] if
                      e['split'] == 'dev' and e['family'] == 'F01' and
                      e['run'] == 0 and e['member'] == 'regular')
    warm_relative = 'dev/contestant/F01-0-regular.jsonl'
    require(warmup, warm_entry['files'][warm_relative])
    warm_bytes = warmup.read_bytes()
    for index, entry in enumerate(entries):
        relative = next(name for name in entry['files'] if '/contestant/' in name)
        source = build / relative
        require(source, entry['files'][relative])
        data = source.read_bytes()
        assert len(data.splitlines(keepends=True)) == 1024
        # Registry pins checked below against the stored actual bytes.
        mapped.append({**entry, 'legacy_file': f'{index:03d}.jsonl',
                       'original': str(source), 'pin': pin(source),
                       'tick_sha256': [hashlib.sha256(line).hexdigest()
                                       for line in data.splitlines(keepends=True)]})
    host = host_attestation()
    preflight = {'scope': 'S60 DEV ONLY; no calibration/locked controller execution',
                 'host_attestation': host,
                 'host_attestation_captured_before_first_launch': True,
                 'entries': mapped, 'warmup': {'original': str(warmup), 'pin': pin(warmup)},
                 'runtime_pins': runtime_pins, 'source_pins': source_pins,
                 'runtime_catalog_equals_frozen_D079': True,
                 'frozen_code': pin(EXP / 'a5-s40-d077/selected-code-config.json'),
                 'frozen_fly': pin(EXP / 'a5-s50-d079/selected-fly-config.json'),
                 'protocol_sha256': d79['source_config_protocol_pins'][
                     'experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md']['sha256'],
                 'forbidden': probes, 'repetitions': 5,
                 'ordering_namespace': 'locked', 'locked_contents_opened': False}
    (destination / 'preflight.json').write_bytes(canonical(preflight))
    container = Container(destination)
    completed = 0
    previous_stage = None
    try:
        container.grant(destination, mode='X', inherit=False)
        container.grant(runtime)
        for index, entry in enumerate(mapped):
            data = Path(entry['original']).read_bytes()
            require(Path(entry['original']), entry['pin'])
            for repetition in range(5):
                stages = {controller: prepare_stage(destination, sources, source_pins,
                                                    data, warm_bytes, probes)
                          for controller in ('Code', 'Fly')}
                pair_data = [(stages[c] / 'inputs/input.jsonl').read_bytes()
                             for c in ('Code', 'Fly')]
                assert pair_data[0] == pair_data[1] == data
                assert pair_data[0].splitlines(keepends=True) == pair_data[1].splitlines(keepends=True)
                assert all(pin(stages[c] / 'inputs/input.jsonl') == entry['pin']
                           for c in ('Code', 'Fly'))
                with (destination / 'pairs.jsonl').open('ab') as f:
                    f.write(canonical({'entry_index': index, 'repetition': repetition,
                                       'stages': {c: s.name for c, s in stages.items()},
                                       'whole_stream_pin': entry['pin'], 'ticks': 1024,
                                       'per_tick_bytes_equal_before_execution': True}))
                for controller in ordering(entry['family'], entry['run'], repetition):
                    assert host_attestation() == host, 'host changed since prelaunch pin'
                    frozen_inputs()
                    for relative, expected in source_pins.items():
                        require(REPO / relative, expected)
                    for relative, expected in runtime_pins.items():
                        require(runtime / relative, expected)
                    stage = stages[controller]
                    controls = ['inputs/input.jsonl', 'inputs/warmup.jsonl']
                    other = stages['Fly' if controller == 'Code' else 'Code']
                    extra = [{'path': str(other), 'directory': True},
                             {'path': str(other / 'inputs/input.jsonl'), 'directory': False}]
                    if previous_stage is not None and previous_stage != other:
                        extra.extend([{'path': str(previous_stage / 'inputs'), 'directory': True},
                                      {'path': str(previous_stage / 'out/quality.jsonl.gz'), 'directory': False}])
                    launch_probes = probes + extra
                    (stage / 'probe-config.json').write_bytes(canonical({
                        'forbidden': launch_probes, 'read_only': controls}))
                    require(stage / 'inputs/input.jsonl', entry['pin'])
                    require(stage / 'inputs/warmup.jsonl', preflight['warmup']['pin'])
                    task = None
                    try:
                        container.grant(stage, mode='X', inherit=False)
                        for name in ('code', 'inputs', 'control'):
                            container.grant(stage / name)
                        container.grant(stage / 'probe-config.json', inherit=False)
                        container.grant(stage / 'out', mode='M')
                        task = container.launch(runtime / 'python.exe',
                                                stage / 'code/a5_s60_benchmark_worker.py',
                                                [stage, controller], stage / 'out')
                        launch = {k: v for k, v in task.items()
                                  if k not in ('process', 'thread', 'job', 'attrs')}
                        created, exited, kernel, user = (W.FILETIME() for _ in range(4))
                        check(K.GetProcessTimes(task['process'], C.byref(created), C.byref(exited),
                                                C.byref(kernel), C.byref(user)))
                        launch['creation_time_100ns'] = (created.dwHighDateTime << 32) | created.dwLowDateTime
                        wait_release(container, task, stage, destination, launch_probes, controls)
                        launch.update(stage=stage.name, controller=controller, repetition=repetition,
                                      entry_index=index, exit_code=0, extra_forbidden=extra)
                        with (destination / 'launches.jsonl').open('ab') as f:
                            f.write(canonical(launch))
                        completed += 1
                        (destination / 'progress.json').write_bytes(canonical({
                            'completed': completed, 'total': len(mapped) * 10,
                            'entry_index': index, 'repetition': repetition,
                            'controller': controller}))
                    finally:
                        if task is not None:
                            K.CloseHandle(task['job'])
                            K.WaitForSingleObject(task['process'], 5000)
                            for name in ('thread', 'process'):
                                K.CloseHandle(task[name])
                            K.DeleteProcThreadAttributeList(task['attrs'])
                        cleanup_all([*[lambda name=name: container.revoke(stage / name)
                                       for name in ('code', 'inputs', 'control', 'out')],
                                     lambda: container.revoke(stage)])
                    previous_stage = stage
                print(f'dev entry {index + 1}/{len(mapped)} repetition {repetition + 1}/5 completed', flush=True)
    finally:
        cleanup_all([lambda: container.revoke(runtime), lambda: container.revoke(destination),
                     container.close])
    (destination / 'complete.json').write_bytes(canonical({
        'processes': completed, 'dev_streams': len(mapped), 'repetitions': 5,
        'S70_execution': False, 'locked_contents_opened': False,
        'preflight_pin': pin(destination / 'preflight.json'),
        'launches_pin': pin(destination / 'launches.jsonl')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('destination', type=Path)
    parser.add_argument('--limit', type=int, help='dev smoke subset; cannot certify full S60')
    args = parser.parse_args()
    run(args.destination, args.limit)
