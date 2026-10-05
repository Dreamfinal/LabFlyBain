"""Seal completed dev-only S60 evidence; never run or select a controller."""
import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MANIFESTS = REPO / 'experiments/LAB-001-fly-characterization/manifests'


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()


def pin(path):
    content = path.read_bytes()
    return {'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest()}


def seal(stage, verification, review, conformance, output):
    assert not stage.resolve().is_relative_to(REPO)
    assert '\nstate_id: S60\n' in (REPO / 'current_state.md').read_text(encoding='utf-8')
    complete = json.loads((stage / 'complete.json').read_bytes())
    checked = json.loads(verification.read_bytes())
    source_review = json.loads(review.read_bytes())
    tests = json.loads(conformance.read_bytes())
    assert complete['processes'] == 3360 and complete['dev_streams'] == 336
    assert complete['repetitions'] == 5 and complete['S70_execution'] is False
    assert checked['status'] == 'PASS' and checked['streams'] == 336
    assert checked['repetitions'] == 5 and checked['locked_contents_opened'] is False
    assert source_review['status'] == 'PASS' and source_review['independent_S60_exit_review'] == 'PENDING_REX_GPT'
    assert tests['status'] == 'PASS' and tests['reference_runtime'] == '3.14.4'
    assert complete['preflight_pin'] == pin(stage / 'preflight.json')
    assert complete['launches_pin'] == pin(stage / 'launches.jsonl')
    pre = json.loads((stage / 'preflight.json').read_bytes())
    assert pre['source_pins']
    twins = [entry for entry in pre['entries'] if entry['family'] == 'F11' and entry['member'] == 'jitter']
    assert len(twins) == 24
    for twin in twins:
        regular = next(entry for entry in pre['entries'] if entry['family'] == 'F11'
                       and entry['run'] == twin['run'] and entry['member'] == 'regular')
        assert twin['pin'] == regular['pin'] and twin['tick_sha256'] == regular['tick_sha256']
    for relative, expected in pre['source_pins'].items():
        assert pin(REPO / relative) == expected
        assert pin(stage / 'source-snapshot' / relative) == expected
    launches = [json.loads(line) for line in (stage / 'launches.jsonl').read_bytes().splitlines()]
    assert len(launches) == 3360
    external = {name: pin(stage / name) for name in
                ('preflight.json', 'pairs.jsonl', 'launches.jsonl', 'complete.json')}
    resources = {controller: {'processes': 0, 'absolute_peak_rss_max': 0,
                             'incremental_peak_rss_max': 0, 'full_wall_ns_min': None,
                             'full_wall_ns_max': 0, 'numeric_violations': 0,
                             'known_untainted_ticks': 0, 'quarantine_ticks': 0}
                 for controller in ('Code', 'Fly')}
    deterministic_files = {}
    for launch in launches:
        for name in ('out/quality.jsonl.gz', 'out/replay.json', 'out/timing.json', 'out/isolation.json',
                     'inputs/input.jsonl', 'inputs/warmup.jsonl', 'probe-config.json'):
            relative = launch['stage'] + '/' + name
            external[relative] = pin(stage / relative)
        quality_pins = tuple(external[launch['stage'] + '/' + name]
                             for name in ('out/quality.jsonl.gz', 'out/replay.json'))
        key = (launch['entry_index'], launch['controller'])
        if key in deterministic_files:
            assert quality_pins == deterministic_files[key], 'stored quality/replay bytes differ across repetitions'
        else:
            deterministic_files[key] = quality_pins
        name = 'isolation-' + launch['stage'] + '.json'
        external[name] = pin(stage / name)
        timing = json.loads((stage / launch['stage'] / 'out/timing.json').read_bytes())
        metrics = timing['metrics']
        resource = resources[launch['controller']]
        resource['processes'] += 1
        for key in ('absolute_peak_rss', 'incremental_peak_rss'):
            resource[key + '_max'] = max(resource[key + '_max'], metrics[key])
        wall = metrics['full_wall_ns']
        resource['full_wall_ns_min'] = min(resource['full_wall_ns_min'], wall) if resource['full_wall_ns_min'] is not None else wall
        resource['full_wall_ns_max'] = max(resource['full_wall_ns_max'], wall)
        resource['numeric_violations'] += metrics['numeric_violations']
        resource['known_untainted_ticks'] += metrics['known_untainted_ticks']
        resource['quarantine_ticks'] += metrics['quarantine_ticks']
    for controller, resource in resources.items():
        medians = [value['full_wall_ns'] for key, value in checked['timing_medians'].items()
                   if key.endswith(':' + controller)]
        assert resource['processes'] == 1680 and len(medians) == 336
        resource['per_run_five_repetition_full_wall_median_ns_min'] = min(medians)
        resource['per_run_five_repetition_full_wall_median_ns_max'] = max(medians)
        resource['persistent_numeric_bytes'] = 960 if controller == 'Code' else 192
        resource['numeric_working_bytes_upper_bound'] = 1280 if controller == 'Code' else 704
        resource['interpretation'] = 'RAW_DEV_OPERATIONAL_WALL_AND_AGGREGATE_RSS; NO_COST_ADVANTAGE'
    quarantine_ticks = sum(value['quarantine_ticks'] for value in resources.values())
    known_ticks = sum(value['known_untainted_ticks'] for value in resources.values())
    assert known_ticks + quarantine_ticks == 3360 * 1024
    assert quarantine_ticks == 169370 and checked['unknown_rows_tested'] == 240
    partials = {}
    for name, expected_count, reason in (
            ('a5-s60-d084-final', 193, 'LIVE_SOURCE_PIN_ABORT_FOR_CLEANUP_HARDENING'),
            ('a5-s60-d084-final2', 802, 'INTENTIONAL_ABORT_FOR_CURRENT_HOST_PRELAUNCH_PIN_GAP')):
        partial = stage.parent / name
        history = json.loads((partial / 'preflight.json').read_bytes())
        records = (partial / 'launches.jsonl').read_bytes().splitlines()
        assert len(records) == expected_count and not (partial / 'complete.json').exists()
        snapshots = {}
        for relative, expected in history['source_pins'].items():
            saved = partial / 'source-snapshot' / relative
            assert pin(saved) == expected
            snapshots[relative] = expected
        partials[name] = {'path': str(partial), 'completed_processes': expected_count,
                          'status': 'INCOMPLETE_EXCLUDED_FROM_FINAL_ACCEPTANCE', 'reason': reason,
                          'host_records': {file: pin(partial / file) for file in
                                           ('preflight.json', 'launches.jsonl', 'progress.json')},
                          'exact_executed_source_snapshots': snapshots}
        if name == 'a5-s60-d084-final2':
            cleanup_file = stage.parent / 'a5-s60-d084-partial2-cleanup.json'
            cleanup = json.loads(cleanup_file.read_bytes())
            assert cleanup['status'] == 'PASS' and cleanup['profile_deleted'] is True
            assert cleanup['remaining_owned_SID_grants'] == 0
            assert cleanup['original_paths_modified'] is False
            assert cleanup['container_sid'] == json.loads(records[-1])['container_sid']
            assert pin(Path(cleanup['log']['path'])) == {key: cleanup['log'][key] for key in ('bytes', 'sha256')}
            partials[name]['post_interrupt_cleanup'] = {'path': str(cleanup_file), **pin(cleanup_file),
                                                       'audit': cleanup}
    output.mkdir(parents=True, exist_ok=False)
    (output / '.gitattributes').write_text('* text eol=lf\n', encoding='utf-8', newline='\n')
    for source, name in ((verification, 'independent-verification.json'),
                         (review, 'source-risk-review.json'), (conformance, 'conformance.json')):
        (output / name).write_bytes(canonical(json.loads(source.read_bytes())))
    sources = {str(p.relative_to(REPO)): pin(p) for p in
               [*sorted((REPO / 'scripts/a5_s60').glob('*.py')),
                REPO / 'src/labflybain/a5_v1/benchmark.py',
                *sorted((REPO / 'tests/a5_v1').glob('test_benchmark*.py')),
                REPO / 'experiments/LAB-001-fly-characterization/.gitattributes',
                REPO / 'experiments/LAB-001-fly-characterization/A5_S60_SHARED_HARNESS_V1.md']}
    (output / 'execution-source-freeze.json').write_bytes(canonical({
        'sources': sources, 'executed_sources': pre['source_pins'],
        'runtime_catalog': pre['runtime_pins'], 'runtime_catalog_equals_frozen_D079': True}))
    (output / 'external-artifact-pins.json').write_bytes(canonical({
        'stage': str(stage.resolve()), 'artifacts': external,
        'verification': {'path': str(verification.resolve()), **pin(verification)},
        'external_receipts': {name: {'path': str(source.resolve()), **pin(source)}
                              for name, source in (('source-risk-review', review), ('conformance', conformance))},
        'retained_partial_stages': partials,
        'scope': 'dev-only raw clocks/quality/native denials; no locked contents'}))
    d77 = json.loads((MANIFESTS / 'a5-s40-d077/checkpoint.json').read_bytes())
    d79 = json.loads((MANIFESTS / 'a5-s50-d079/checkpoint.json').read_bytes())
    immutable = {**d77['source_config_pins'], **d79['source_config_protocol_pins']}
    for relative, expected in immutable.items():
        actual = pin(REPO / relative)
        assert actual == {key: expected[key] for key in ('bytes', 'sha256')}
    checkpoint = {
        'decision': 'D-084', 'date': '2026-10-05', 'timezone': 'Asia/Bangkok',
        'base_commit': '1a1f14932809118098a942b9ee42671438622e3f',
        'active_experiment': 'LAB-001-A5-habituation-renovelty', 'active_protocol': 'A5_PROTOCOL_V1',
        'state_id': 'S60', 'state': 'BENCHMARK_READY', 'state_transition_performed': False,
        'status': 'DEV_HARNESS_COMPLETE_PENDING_INDEPENDENT_S60_EXIT_REVIEW',
        'S60_exit_review': 'PENDING_REX_GPT', 'S70_execution': False,
        'locked_contents_opened': False, 'recalibration': False, 'controller_retuning': False,
        'threshold_pool_rebuilt': False, 'protocol_changed': False, 'comparative_winner': None,
        'dev_streams': 336, 'controllers': ['Code', 'Fly'], 'fresh_processes': 3360,
        'repetitions_per_run_controller': 5,
        'quality_rows_counted_once': checked['quality_rows'],
        'quality_rows_verified': checked['quality_rows_verified'],
        'frozen_numeric_rows_reconstructed': checked['frozen_numeric_rows_reconstructed'],
        'quality_verification_method': checked['quality_repetition_method'],
        'warmup_rows_discarded': checked['warmup_rows_discarded'],
        'F11_twin_comparisons': checked['f11_twins_tested'],
        'F11_stored_whole_and_per_tick_bytes_equal': True,
        'UNKNOWN_events_verified_across_five_repetitions': checked['unknown_rows_tested'],
        'UNKNOWN_no_update_rows': quarantine_ticks,
        'UNKNOWN_no_update_rows_scope': 'TAINTED_SUFFIX_ROWS_ACROSS_FIVE_REPETITIONS',
        'host_attestation': pre['host_attestation'],
        'host_attestation_captured_before_first_launch': True,
        'reference_runtime': tests['reference_runtime'],
        'conformance_tests_passed': tests['passed'],
        'native_ACCESS_DENIED_probes': checked['native_access_denied_probes'],
        'scheduler_denial_rows_across_five_repetitions': checked['scheduler_denial_rows'],
        'SILENCE_numeric_updates_across_five_repetitions': checked['silence_numeric_updates'],
        'raw_dev_resource_summary': resources,
        'deterministic_quality': 'BYTE_IDENTICAL_ACROSS_FIVE_REPETITIONS_COUNTS_ONCE',
        'compressed_quality_and_replay_files_byte_identical_across_repetitions': True,
        'frozen_output_reproduction': checked['accepted_legacy_hashes'],
        'timing_cost_interpretation': 'INCONCLUSIVE', 'qualified_cost_advantage': None,
        'process_time_ns_unchanged': True, 'full_wall_reported_separately': True,
        'gates': {'shared_bytes_order_tick_count': 'PASS', 'shared_decoder_classification': 'PASS',
                  'shared_guard_unknown_no_numeric_update': 'PASS', 'scheduled_boundary_reset': 'PASS',
                  'common_scheduler_independent_oracle': 'PASS', 'scheduler_no_feedback': 'PASS',
                  'deterministic_logging': 'PASS', 'frozen_dev_behavior': 'PASS',
                  'F11_regular_jitter': 'PASS', 'SILENCE_UNKNOWN': 'PASS',
                  'actual_process_filesystem_isolation': 'PASS', 'structural_memory_and_RSS': 'PASS',
                  'current_host_and_runtime_prelaunch_pinning': 'PASS',
                  'warmup_reset_five_fresh_process_order': 'PASS',
                  'fine_cpu_timing_ceiling_and_cost': 'INCONCLUSIVE'},
        'external_final_stage': str(stage.resolve()),
        'external_preflight': pin(stage / 'preflight.json'),
        'immutable_source_config_protocol_pins': immutable,
        'committed_evidence_pins': {p.name: pin(p) for p in sorted(output.iterdir()) if p.is_file()},
        'next_action': 'Rex/GPT independently review D084 S60 exit from exact committed source/evidence. '
                       'Keep S60; only a passing independent review may open canonical S70 locked execution. '
                       'Do not recalibrate or infer a Code-vs-Fly winner.'}
    (output / 'checkpoint.json').write_bytes(canonical(checkpoint))
    print('D084 completed dev evidence sealed; S60 remains pending independent Rex/GPT exit review')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('stage', 'verification', 'review', 'conformance', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    seal(args.stage, args.verification, args.review, args.conformance, args.output)
