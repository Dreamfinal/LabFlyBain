"""Host broker for dev-only staging and fail-closed AppContainer execution.

The broker never executes a contestant. No locked file contents are opened.
Use explicit pinned CPython 3.14.4. External outputs are exclusive, never resumed.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import time

from a5_s40_windows import Container, finished

REPO = Path(__file__).resolve().parents[1]
EXP = REPO / 'experiments/LAB-001-fly-characterization'
SCRIPTS = REPO / 'scripts'
SOURCE = REPO / 'src/labflybain/a5_v1'

def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()

def pin(path):
    b = Path(path).read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

def require(path, expected):
    assert pin(path) == {k: expected[k] for k in ('bytes', 'sha256')}, str(path)

def prepare(destination, probe_only=False):
    assert platform.python_version() == '3.14.4'
    sys.path.insert(0, str(REPO / 'src'))
    from labflybain.a5_v1.dataset import verify_protocol
    protocol = verify_protocol(REPO)
    d74 = json.loads((EXP / 'manifests/a5-s20-d074/checkpoint.json').read_bytes())
    d76 = json.loads((EXP / 'manifests/a5-s30-d076/checkpoint.json').read_bytes())
    require(EXP / d76['s20_checkpoint']['path'].split('LAB-001-fly-characterization/')[1], d76['s20_checkpoint'])
    for key in ('s30_report', 's30_validator'):
        require(REPO / d76[key]['path'], d76[key])
    for name, expected in d74['artifacts'].items():
        require(EXP / 'manifests/a5-s20-d074' / name, expected)
    builds = [Path(x) for x in d74['dataset_paths']]
    for build in builds:
        for name in ('dataset-manifest.json', 'split-registry.json', 's20-validation.json', 'seal.json'):
            require(build / name, d74['artifacts'][name])
    dm = json.loads((builds[0] / 'dataset-manifest.json').read_bytes())
    for relative, expected in dm['sources_config_schema'].items():
        require(REPO / relative, expected)
    require(sys.executable, dm['runtime']['interpreter'])
    label_pin = d76['external_artifacts']['dev_labels_final']
    require(label_pin['path'], label_pin)
    labels_bytes = Path(label_pin['path']).read_bytes()
    labels = [json.loads(x) for x in labels_bytes.splitlines()]
    assert len(labels) == 336 and all(x['split'] == 'dev' and 0 <= x['run'] < 24 for x in labels)
    registry = json.loads((builds[0] / 'split-registry.json').read_bytes())
    entries = [e for e in registry['streams'] if e['split'] == 'dev']
    assert len(entries) == 336
    # The stage is a brand-new directory under caller-selected external artifacts.
    destination.mkdir(parents=True, exist_ok=False)
    runtime_dir = destination / 'runtime'
    runtime_dir.mkdir()
    original_runtime = Path(sys.executable).parent
    for file in original_runtime.glob('*.dll'):
        shutil.copyfile(file, runtime_dir / file.name)
    shutil.copyfile(sys.executable, runtime_dir / 'python.exe')
    for directory in ('Lib', 'DLLs'):
        shutil.copytree(original_runtime / directory, runtime_dir / directory,
                        ignore=shutil.ignore_patterns('site-packages', '__pycache__', 'test', 'tests', 'idlelib', 'turtledemo', 'ensurepip'))
    stages = {}
    for role in ('scorer', 'evaluator'):
        stage = destination / role
        stage.mkdir()
        for sub in ('code', 'inputs', 'out'): (stage / sub).mkdir()
        shutil.copyfile(SCRIPTS / 'a5_s40_probe.py', stage / 'code/a5_s40_probe.py')
        stages[role] = stage
    anonymous = []
    mapping = []
    for i, entry in enumerate(entries):
        relative = next(x for x in entry['files'] if x.startswith('dev/contestant/'))
        expected = entry['files'][relative]
        for build in builds: require(build / relative, expected)
        name = f'{i:03d}.jsonl'
        shutil.copyfile(builds[0] / relative, stages['scorer'] / 'inputs' / name)
        anonymous.append({'file': name, **expected})
        label = next(x for x in labels if (x['family'], x['run'], x['member']) ==
                     (entry['family'], entry['run'], entry['member']))
        mapping.append({'file': name, 'label_index': labels.index(label), **expected})
    (stages['scorer'] / 'inputs/manifest.json').write_bytes(canonical(anonymous))
    (stages['evaluator'] / 'inputs/labels.jsonl').write_bytes(labels_bytes)
    (stages['evaluator'] / 'inputs/mapping.json').write_bytes(canonical(mapping))
    if not probe_only:
        for name in ('code.py', 'payload.py'):
            shutil.copyfile(SOURCE / name, stages['scorer'] / 'code' / name)
        for role, name in (('scorer', 'a5_s40_score.py'), ('evaluator', 'a5_s40_select.py')):
            shutil.copyfile(SCRIPTS / name, stages[role] / 'code' / name)
    forbidden = []
    for build in builds:
        for relative in ('locked/contestant', 'locked/evaluator', 'dev/evaluator'):
            forbidden.append({'path': str(build / relative), 'directory': True})
        for relative in ('locked/contestant/F01-0-regular.jsonl',
                         'locked/evaluator/F01-0-regular.raw.jsonl',
                         'locked/evaluator/F01-0-regular.ledger.json',
                         'dev/evaluator/F01-0-regular.raw.jsonl'):
            forbidden.append({'path': str(build / relative), 'directory': False})
    for key in ('locked_labels_audit_only', 'build1_labels_v5', 'build2_labels_v5'):
        forbidden.append({'path': d76['external_artifacts'][key]['path'], 'directory': False})
    forbidden.append({'path': str(REPO / 'current_state.md'), 'directory': False})
    # Original dev source is also denied: only staged bytes may be consumed.
    forbidden.append({'path': label_pin['path'], 'directory': False})
    for role, stage in stages.items():
        other = stages['evaluator' if role == 'scorer' else 'scorer']
        for p in forbidden: assert Path(p['path']).exists()
        probes = forbidden + [{'path': str(other / 'inputs'), 'directory': True}]
        readonly = ['inputs/manifest.json'] if role == 'scorer' else ['inputs/labels.jsonl', 'inputs/mapping.json']
        (stage / 'probe-config.json').write_bytes(canonical({'forbidden': probes, 'read_only': readonly}))
    runtime_pins = {str(p.relative_to(runtime_dir)): pin(p) for p in sorted(runtime_dir.rglob('*')) if p.is_file()}
    source_pins = {str(p.relative_to(destination)): pin(p) for role in stages for p in sorted((stages[role] / 'code').glob('*.py'))}
    broker_pins = {str(p.relative_to(REPO)): pin(p) for p in
                   [SCRIPTS / 'a5_s40_checkpoint.py', SCRIPTS / 'a5_s40_windows.py',
                    REPO / 'tests/a5_v1/test_code.py', EXP / 'a5_v1/code-grid.json']}
    host = {'version': platform.python_version(), 'os': platform.platform(),
            'cpu': platform.processor(), 'machine': platform.machine(),
            'timer': vars(time.get_clock_info('process_time')), 'runtime': runtime_pins}
    preflight = {'status': 'PASS', 'protocol': protocol, 'd74': pin(EXP / 'manifests/a5-s20-d074/checkpoint.json'),
                 'd76': pin(EXP / 'manifests/a5-s30-d076/checkpoint.json'),
                 'dev_label_pin': label_pin, 'dev_streams': anonymous,
                 'sources': source_pins, 'broker_tests_config': broker_pins,
                 'host': host, 'locked_contents_opened': False}
    (destination / 'preflight.json').write_bytes(canonical(preflight))
    print('prepared dev-only stage:', destination, flush=True)

def run(destination, role, script, arguments):
    stage = destination / role
    # Assert sealed runtime, inputs, source BEFORE creating any process.
    preflight = json.loads((destination / 'preflight.json').read_bytes())
    for relative, expected in preflight['host']['runtime'].items(): require(destination / 'runtime' / relative, expected)
    for relative, expected in preflight['sources'].items(): require(destination / relative, expected)
    for relative, expected in preflight['broker_tests_config'].items(): require(REPO / relative, expected)
    if role == 'scorer':
        for item in preflight['dev_streams']: require(stage / 'inputs' / item['file'], item)
    else:
        require(stage / 'inputs/labels.jsonl', preflight['dev_label_pin'])
    container = Container(destination)
    try:
        container.grant(destination, inherit=False)
        container.grant(destination / 'runtime')
        container.grant(stage, inherit=False)
        for sub in ('code', 'inputs'): container.grant(stage / sub)
        container.grant(stage / 'probe-config.json', inherit=False)
        container.grant(stage / 'out', mode='M')
        task = container.launch(destination / 'runtime/python.exe', stage / 'code' / script,
                                [stage, *arguments], stage / 'out')
        metadata = {k: v for k, v in task.items() if k not in ('process', 'thread', 'job', 'attrs')}
        metadata.update(role=role, script=script, arguments=arguments)
        log = destination / f'launch-{role}-{script}-{int(time.time_ns())}.json'
        log.write_bytes(canonical(metadata))
        print('AppContainer started', role, metadata['pid'], 'single core', metadata['affinity_mask'], flush=True)
        while (code := finished(task)) is None:
            time.sleep(0.5)
        metadata['exit_code'] = code
        log.write_bytes(canonical(metadata))
        if code:
            error = stage / 'out/error.txt'
            raise RuntimeError(error.read_text() if error.exists() else f'child failed: {code:#x}')
        print('AppContainer completed', role, flush=True)
    finally:
        container.close()

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('action', choices=['prepare-probe', 'prepare', 'probe-scorer', 'probe-evaluator', 'score', 'select', 'replay'])
    p.add_argument('destination', type=Path)
    p.add_argument('extra', nargs='*')
    args = p.parse_args()
    if args.action.startswith('prepare'):
        prepare(args.destination.resolve(), args.action == 'prepare-probe')
    else:
        role, script = {'probe-scorer': ('scorer', 'a5_s40_probe.py'), 'probe-evaluator': ('evaluator', 'a5_s40_probe.py'),
                        'score': ('scorer', 'a5_s40_score.py'), 'select': ('evaluator', 'a5_s40_select.py'),
                        'replay': ('scorer', 'a5_s40_score.py')}[args.action]
        run(args.destination.resolve(), role, script, args.extra)
