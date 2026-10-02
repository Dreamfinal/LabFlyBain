"""File-based development arena for a normal Luna High session. No model API."""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import jsonschema

BASE = Path(__file__).resolve().parent
WORKSPACE = Path(r'C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee')
FEED = WORKSPACE / 'artifacts/raw-news-v4/approved-field-v1/development/feed.jsonl'
FEED_SHA = '9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7'
RUN = WORKSPACE / 'artifacts/session-arena-v1/luna-development'


def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate_json_key')
            result[key] = value
        return result
    def bad_constant(value):
        raise ValueError('nonfinite_json')
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=bad_constant)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8')


def save(path, value):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_bytes(encoded(value))
    temporary.replace(path)


def utc():
    return datetime.now(timezone.utc).isoformat()


def load_run():
    raw = FEED.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FEED_SHA:
        raise ValueError('development_feed_changed')
    chunks = [strict(line) for line in raw.splitlines() if line.strip()]
    RUN.mkdir(parents=True, exist_ok=True)
    state_path = RUN / 'progress.json'
    if not state_path.exists():
        save(state_path, {'mode': 'owner_session_trial', 'requested_model': 'gpt-6-luna',
            'requested_effort': 'high', 'feed_sha256': FEED_SHA, 'index': 0,
            'private_state': '', 'seen_record_ids': [], 'first_dates': {},
            'started_at_utc': utc(), 'usage': None, 'billed_usd': None})
    return chunks, strict(state_path.read_bytes())


def next_input(chunks, state):
    if state['index'] == len(chunks):
        print(json.dumps({'status': 'COMPLETE', 'accepted_rounds': state['index']}))
        return
    payload = {**chunks[state['index']], 'previous_private_state': state['private_state']}
    path = RUN / 'pending.json'
    if path.exists():
        pending = strict(path.read_bytes())
        if pending['index'] != state['index'] or pending['payload'] != payload:
            raise ValueError('pending_input_conflict')
    else:
        save(path, {'index': state['index'], 'released_at_utc': utc(), 'payload': payload})
    print(encoded(payload).decode('utf-8'), end='')


def submit(chunks, state, answer_path):
    pending = strict((RUN / 'pending.json').read_bytes())
    if pending['index'] != state['index']:
        raise ValueError('wrong_round')
    raw = answer_path.read_bytes()
    if len(raw) > 32000:
        raise ValueError('response_byte_limit')
    output = strict(raw)
    jsonschema.validate(output, strict((BASE / 'luna_output_schema_v4.json').read_bytes()))
    if output['discoveries'] != sorted(output['discoveries'], key=lambda item: (-item['confidence'], item['discovery_id'])):
        raise ValueError('discovery_order')
    strict(output['private_state'])
    if len(output['private_state'].encode('utf-8')) > 6000:
        raise ValueError('private_state_byte_limit')
    payload = pending['payload']
    allowed = set(state['seen_record_ids']) | {r['record_id'] for r in payload['records']}
    dates = dict(state['first_dates'])
    ids = set()
    for item in output['discoveries']:
        ident = item['discovery_id']
        if ident in ids:
            raise ValueError('duplicate_discovery_id')
        ids.add(ident)
        expected_date = dates.get(ident, payload['observed_at_utc'])
        if item['first_detected_at_utc'] != expected_date:
            raise ValueError('first_detection_time')
        if not set(item['evidence_record_ids']) <= allowed:
            raise ValueError('future_or_unknown_evidence')
        dates[ident] = expected_date
    if not payload['final_chunk'] and output['discoveries']:
        raise ValueError('nonfinal_chunk_discoveries')
    round_dir = RUN / 'rounds' / f'{state["index"] + 1:03d}'
    round_dir.mkdir(parents=True, exist_ok=True)
    if (round_dir / 'receipt.json').exists():
        raise ValueError('round_already_submitted')
    save(round_dir / 'input.json', payload)
    (round_dir / 'output.json').write_bytes(raw)
    save(round_dir / 'receipt.json', {'round': state['index'] + 1,
        'observed_at_utc': payload['observed_at_utc'], 'released_at_utc': pending['released_at_utc'],
        'submitted_at_utc': utc(), 'input_sha256': hashlib.sha256(encoded(payload)).hexdigest(),
        'output_sha256': hashlib.sha256(raw).hexdigest(), 'valid': True,
        'usage': None, 'billed_usd': None, 'formal_v4_score': None})
    state.update(index=state['index'] + 1, private_state=output['private_state'],
        seen_record_ids=sorted(allowed), first_dates=dates)
    save(RUN / 'progress.json', state)
    (RUN / 'pending.json').unlink()
    (RUN / 'failed.json').unlink(missing_ok=True)
    print(json.dumps({'status': 'ACCEPTED', 'round': state['index'], 'total_rounds': len(chunks)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['next', 'submit', 'status'])
    parser.add_argument('answer', nargs='?', type=Path)
    args = parser.parse_args()
    chunks, state = load_run()
    failed_path = RUN / 'failed.json'
    if args.action != 'status' and failed_path.exists():
        rejection = strict(failed_path.read_bytes())
        if not rejection.get('format_correction_allowed', rejection.get('identity_copy_correction_allowed', False)):
            raise ValueError('run_previously_rejected')
    if args.action == 'next':
        next_input(chunks, state)
    elif args.action == 'submit':
        if args.answer is None:
            parser.error('submit needs an answer JSON file')
        try:
            submit(chunks, state, args.answer)
        except (ValueError, OSError, jsonschema.ValidationError) as error:
            correction = isinstance(error, json.JSONDecodeError) or (isinstance(error, jsonschema.ValidationError) and error.validator in ('pattern', 'minItems', 'type') and 'evidence_record_ids' in error.absolute_path)
            rejection = {'round': state['index'] + 1, 'rejected_at_utc': utc(),
                'reason': str(error), 'format_correction_allowed': correction}
            save(failed_path, rejection)
            archive = RUN / 'rejections'
            archive.mkdir(exist_ok=True)
            stem = rejection['rejected_at_utc'].replace(':', '-')
            save(archive / f'{stem}.receipt.json', rejection)
            if args.answer.is_file():
                (archive / f'{stem}.output.json').write_bytes(args.answer.read_bytes())
                original = RUN / 'rejected-answer.json'
                if not original.exists():
                    original.write_bytes(args.answer.read_bytes())
            raise
    else:
        print(json.dumps({'accepted_rounds': state['index'], 'total_rounds': len(chunks),
            'status': 'FAILED' if (RUN / 'failed.json').exists() else 'COMPLETE' if state['index'] == len(chunks) else 'READY', 'run_directory': str(RUN)}))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    try:
        main()
    except (ValueError, OSError, jsonschema.ValidationError) as error:
        print(f'ARENA_STOP: {error}', file=sys.stderr)
        sys.exit(1)
