"""Small causal development replay for Code/Fly V3; no Luna or inference API."""
import argparse
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

import psutil

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
SPEC = importlib.util.spec_from_file_location('preserved_angle_arena_v2', BASE / 'angle_arena_v2.py')
arena = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(arena)


def replay(player, name, rounds=40, matrix_path=None):
    if not name or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in name):
        raise ValueError('invalid_trial_name')
    dest = arena.WORKSPACE / 'artifacts/code-fly-expansion-v3' / name
    if dest.exists():
        raise ValueError('trial_exists_choose_fresh_name')
    chunks = arena.load_feed()
    if not 1 <= rounds <= len(chunks):
        raise ValueError('invalid_round_count')
    matrix = json.loads(matrix_path.read_text(encoding='utf-8')) if matrix_path else None
    if matrix and matrix['feed_sha256'] != arena.FEED_SHA:
        raise ValueError('matrix_feed_mismatch')
    module_path = ROOT / ('src/labflybain/'+(f'{player}_matrix_v1.py' if matrix else f'{player}_angles_v3.py'))
    sources = [module_path, ROOT / f'src/labflybain/{player}_angles_v2.py',
               ROOT / 'src/labflybain/gdelt_probe.py',
               BASE / 'angle_arena_v2.py', BASE / 'angle_output_schema_v2.json',
               BASE / 'ANGLE_CONTRACT_V2.md', BASE / 'ROUND2_QUALITY_RULES_V2.md',
               BASE / 'CODE_FLY_EXPANSION_V3.md', Path(__file__)]
    if player == 'fly':
        sources.append(BASE / 'manifests/flywire-v783-lplc2-gf.json')
    source_bytes = {str(p.relative_to(ROOT)): p.read_bytes() for p in sources}
    hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in source_bytes.items()}
    dest.mkdir(parents=True)
    for relative, raw in source_bytes.items():
        p = dest / 'source-snapshot' / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
    matrix_hash = hashlib.sha256(matrix_path.read_bytes()).hexdigest() if matrix_path else None
    if matrix_path:
        (dest/'source-snapshot/shared-runtime-prior.json').write_bytes(matrix_path.read_bytes())
    arena.save(dest / 'manifest.json', {'player':player,'mode':'development_tuning_not_round3',
               'rounds':rounds,'feed_sha256':arena.FEED_SHA,'source_hashes':hashes,
               'started_at_utc':arena.now(),'target_usable_nonduplicate_per_player':687,
               'method':'shared_matrix_signal' if matrix else 'independent_v3',
               'shared_matrix_sha256':matrix_hash,
               'luna_paused':True,'holdout_opened':False})
    sys.path.insert(0, str(ROOT / 'src'))
    import_start = time.perf_counter()
    if matrix and player == 'code':
        from labflybain.code_matrix_v1 import CodeMatrixV1
        engine = CodeMatrixV1(matrix)
    elif matrix:
        from labflybain.fly_matrix_v1 import FlyMatrixV1
        engine = FlyMatrixV1(matrix)
    elif player == 'code':
        from labflybain.code_angles_v3 import CodeAnglesV3
        engine = CodeAnglesV3()
    else:
        from labflybain.fly_angles_v3 import FlyAnglesV3
        engine = FlyAnglesV3()
    import_init_seconds = time.perf_counter() - import_start
    process = psutil.Process()
    seen, dates, latest = {}, {}, {}
    previous_state = '{}'
    samples = []
    started, cpu_started = time.perf_counter(), time.process_time()
    try:
        for number, chunk in enumerate(chunks[:rounds], 1):
            answer = None
            if matrix_path and hashlib.sha256(matrix_path.read_bytes()).hexdigest() != matrix_hash:
                raise ValueError('shared_matrix_changed_during_trial')
            for relative, expected in hashes.items():
                if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
                    raise ValueError('source_changed_during_trial')
            payload = dict(chunk, previous_private_state=previous_state)
            tick_start = time.perf_counter()
            answer = engine.process_tick(chunk)
            seen, dates = arena.validate(answer, payload, seen, dates)
            previous_state = answer['private_state']
            for item in answer['discoveries']:
                latest[item['discovery_id']] = item
            arena.save(dest / 'rounds' / f'{number:03}' / 'commit.json',
                       {'input':payload,'output':answer,'input_sha256':arena.digest(payload),
                        'output_sha256':arena.digest(answer),'accepted_at_utc':arena.now()})
            samples.append({'round':number,'emissions':len(answer['discoveries']),
                            'wall_seconds':time.perf_counter()-tick_start,
                            'rss_bytes':process.memory_info().rss,
                            'omitted_candidate_versions':getattr(engine,'last_omitted_count',None)})
    except Exception as exc:
        arena.save(dest / 'failure.json', {'completed_rounds':len(samples),'error':str(exc),
                   'type':type(exc).__name__,'at_utc':arena.now()})
        if isinstance(answer,dict):
            arena.save(dest / 'rejected-output.json',answer)
            arena.save(dest / 'rejected-input.json',payload)
        raise
    full_feed = rounds == len(chunks) == 40 and len(seen) == 686
    summary = {'player':player,'mode':'development_tuning_not_round3','rounds':len(samples),
               'method':'shared_matrix_signal' if matrix else 'independent_v3',
               'shared_matrix_sha256':matrix_hash,
               'raw_records':len(seen),'candidate_angles':len(latest),
               'emissions':sum(s['emissions'] for s in samples),
               'wall_seconds':time.perf_counter()-started,
               'cpu_seconds':time.process_time()-cpu_started,
               'import_init_seconds':import_init_seconds,
               'peak_sampled_rss_bytes':max(s['rss_bytes'] for s in samples),
               'resource_scope':'causal replay + v2 validation + source checks + commit I/O; interpreter/harness startup excluded, engine import/init separate; RSS sampled after ticks',
               'inference_tokens':0,'billed_usd':None,'editor_accepted_angles':None,
               'full_feed_completed':full_feed,
               'target_reached':False if full_feed and len(latest)<687 else None,
               'target_status':('partial_trial_not_target_evidence' if not full_feed else
                                'requires_full_editorial_review' if len(latest)>=687 else 'fails_generation_count'),
               'raw_record_ids_cited':len({rid for item in latest.values() for rid in item['evidence_record_ids']}),
               'exact_writer_questions':len({item['writer_question'] for item in latest.values()}),
               'distinct_question_count_scope':'exact text only; not editorial semantic dedup',
               'feed_sha256':arena.FEED_SHA,'completed_at_utc':arena.now()}
    for attr in ('diagnostics','stats'):
        value = getattr(engine, attr, None)
        if isinstance(value, dict):
            summary[attr] = value
    arena.save(dest / 'resource-samples.json', samples)
    arena.save(dest / 'discovery-index.json', list(latest.values()))
    arena.save(dest / 'summary.json', summary)
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--player', choices=('code','fly'), required=True)
    parser.add_argument('--trial', required=True)
    parser.add_argument('--rounds', type=int, default=40)
    parser.add_argument('--matrix', type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.player,args.trial,args.rounds,args.matrix),ensure_ascii=False))
