"""Mechanical S70 host binding over the certified D084/D087 sources.

No contestant, timing, scheduler, isolation, or scientific implementation changes.
Original source files remain untouched; every applied binding is retained.
"""
import ast
import difflib
import hashlib
import json
import os
from pathlib import Path
import sys
import time

REPO = Path(r'C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain')
ART = Path(__file__).resolve().parent
STAGE = ART / 'a5-s70-d091-locked'
sys.path.insert(0, str(REPO / 'scripts/a5_s60'))
from a5_s60_timer_probe import canonical, pin, require, frozen_inputs

def bind(path, replacements, stem, changed_functions):
    before = path.read_text(encoding='utf-8')
    after = before
    changes = []
    for old, new, count in replacements:
        assert after.count(old) == count, (stem, old, after.count(old), count)
        after = after.replace(old, new)
        changes.append({'old': old, 'new': new, 'occurrences': count})
    left = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(before).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    right = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(after).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert left.keys() == right.keys()
    actual = {name for name in left if left[name] != right[name]}
    assert actual == changed_functions, (stem, actual)
    generated = ART / (stem + '.py')
    generated.write_text(after, encoding='utf-8', newline='\n')
    (ART / (stem + '.diff')).write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=str(path), tofile=str(generated))), encoding='utf-8', newline='\n')
    return after, {'original': str(path), 'original_pin': pin(path), 'bound': str(generated), 'bound_pin': pin(generated), 'bindings': changes, 'unchanged_functions': sorted(left.keys() - actual)}

BROKER = REPO / 'scripts/a5_s60/a5_s60_benchmark.py'
VERIFIER = REPO / 'scripts/a5_s60/a5_s60_benchmark_verify.py'
broker_bindings = [
    ("assert '\\nstate_id: S60\\n'", "assert '\\nstate_id: S70\\n'", 1),
    ("entry['split'] == 'dev'", "entry['split'] == 'locked'", 1),
    ('len(entries) == 336', 'len(entries) == 896', 1),
    ('limit <= 336', 'limit <= 896', 1),
    ('S60 DEV ONLY; no calibration/locked controller execution', 'S70 LOCKED EXECUTION; frozen contestants; no calibration or analysis', 1),
    ("'locked_contents_opened': False", "'locked_contents_opened': True", 2),
    ("'S70_execution': False", "'S70_execution': True", 1),
    ("'dev_streams': len(mapped)", "'locked_streams': len(mapped)", 1),
    ("f'dev entry ", "f'locked entry ", 1),
]
verifier_bindings = [
    ('STREAMS = 336', 'STREAMS = 896', 1),
    ('frozen = [row for row in registry.get("streams", []) if row.get("split") == "dev"]', 'frozen = [row for row in registry.get("streams", []) if row.get("split") == "locked"]', 1),
    ('name.startswith("dev/contestant/")', 'name.startswith("locked/contestant/")', 1),
    ('complete.get("dev_streams")', 'complete.get("locked_streams")', 1),
    ('complete.get("S70_execution") is False', 'complete.get("S70_execution") is True', 1),
    ('complete.get("locked_contents_opened") is False', 'complete.get("locked_contents_opened") is True', 1),
    ('preflight.get("locked_contents_opened") is False', 'preflight.get("locked_contents_opened") is True', 2),
    ('_require(actual == LEGACY[controller], f"accepted {controller} replay hashes differ: {actual}")', '# Locked hashes are newly acquired evidence; dev aggregate pins are not locked expected outputs.', 1),
    ('"accepted_legacy_hashes": result_hashes', '"locked_replay_hashes": result_hashes', 1),
    ('"locked_contents_opened": False', '"locked_contents_opened": True', 1),
    ('"S60 dev-only offline verification"', '"S70 locked structural verification; no comparative analysis"', 1),
    ('f"verified dev streams ', 'f"verified locked streams ', 1),
]

def load_bound(path, source, name):
    namespace = {'__file__': str(path), '__name__': name}
    exec(compile(source, str(path), 'exec'), namespace)
    return namespace

def main(mode):
    frozen_inputs()
    freeze = json.loads((REPO / 'experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/execution-source-freeze.json').read_bytes())
    for relative, expected in freeze['sources'].items():
        require(REPO / relative, expected)
    broker_source, bp = bind(BROKER, broker_bindings, 'd091-bound-broker', {'run'})
    verifier_source, vp = bind(VERIFIER, verifier_bindings, 'd091-bound-verifier', {'_registry_check', '_completion_check', 'verify'})
    metadata = {'decision': 'D-091', 'adapter': pin(Path(__file__)), 'broker': bp, 'verifier': vp,
                'frozen_worker_and_scientific_source_unchanged': True,
                'legacy_worker_metadata_note': 'Worker locked_controller_execution=False is an unchanged S60 literal, not a split detector. Host preflight and launch identities establish that S70 began. Completion requires complete.json and full verifier/conformance PASS; the prelaunch binding alone does not assert completion.',
                'dev_aggregate_hashes_note': 'Dev outputs cannot be expected locked hashes. Frozen per-row oracle, repetition/twin equality and all structural checks remain unchanged.'}
    (ART / 'a5-s70-d091-host-binding.json').write_bytes(canonical(metadata))
    if mode == 'prepare':
        print(json.dumps({'status': 'PREPARED_NO_LOCKED_INPUT_OPENED', 'adapter': metadata['adapter']}))
        return
    os.chdir(REPO)
    if mode == 'run':
        receipt = ART / 'a5-s70-d091-clean-start.json'
        binding_path = receipt.with_suffix('.pin.json')
        binding = json.loads(binding_path.read_bytes())
        assert binding['status'] == json.loads(receipt.read_bytes())['status'] == 'PASS'
        assert binding['receipt_pin'] == pin(receipt)
        assert not STAGE.exists()
        gate = {'receipt': str(receipt), 'receipt_pin': pin(receipt), 'binding_pin': pin(binding_path),
                'host_binding_pin': pin(ART / 'a5-s70-d091-host-binding.json'),
                'launch_authorized_filetime_100ns': time.time_ns() // 100 + 116444736000000000}
        assert binding['hash_finalized']['filetime_100ns'] < gate['launch_authorized_filetime_100ns']
        with (ART / 'a5-s70-d091-launch-gate.json').open('xb') as f:
            f.write(canonical(gate)); f.flush(); os.fsync(f.fileno())
        load_bound(BROKER, broker_source, 'd091_broker')['run'](STAGE)
    elif mode == 'verify':
        result = load_bound(VERIFIER, verifier_source, 'd091_verifier')['verify'](STAGE)
        with (ART / 'a5-s70-d091-verification.json').open('xb') as f:
            f.write(canonical(result))
        print(json.dumps({k: v for k, v in result.items() if k != 'timing_medians'}))
    else:
        raise ValueError(mode)

if __name__ == '__main__':
    main(sys.argv[1])
