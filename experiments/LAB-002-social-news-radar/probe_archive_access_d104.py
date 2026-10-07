"""Bounded unauthenticated Jetstream v2 access diagnostic; never downloads posts.

Run with --output NEW_EXTERNAL_DIRECTORY. This is an S10 probe, not a replay
implementation. Every response body, including HTTP errors, is retained.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

HOSTS = ('jetstream.us-east.bsky.network', 'jetstream.us-west.bsky.network')
MAX_BODY = 1024 * 1024
TIMEOUT = 10
PLAN = {'afterSeq': 0, 'beforeSeq': 4096,
        'collections': ['app.bsky.feed.post', 'app.bsky.feed.repost']}


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def save_json(path: Path, value: dict) -> None:
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, sort_keys=True, indent=2)
        handle.write('\n')


def request_specs() -> list[dict]:
    specs = []
    for host in HOSTS:
        specs.append({'host': host, 'method': 'POST',
                      'url': f'https://{host}/xrpc/network.bsky.jetstream.planSnapshot',
                      'json_body': PLAN})
        specs.append({'host': host, 'method': 'GET',
                      'url': f'https://{host}/xrpc/network.bsky.jetstream.listSegments?limit=1',
                      'json_body': None})
    return specs


def probe(spec: dict, output: Path, ordinal: int) -> dict:
    name = f'{ordinal:02d}-{spec["host"]}-{spec["method"]}'
    payload = (json.dumps(spec['json_body'], sort_keys=True, separators=(',', ':')).encode()
               if spec['json_body'] is not None else None)
    headers = {'User-Agent': 'LabFlyBain-S10-public-feasibility/1.0', 'Accept': 'application/json'}
    if payload is not None:
        headers['Content-Type'] = 'application/json'
    started, wall = now(), time.perf_counter()
    status, response_headers, error, body, final_url = None, {}, None, b'', spec['url']
    truncated = False
    try:
        request = urllib.request.Request(spec['url'], data=payload, headers=headers, method=spec['method'])
        try:
            response = urllib.request.urlopen(request, timeout=TIMEOUT)
        except urllib.error.HTTPError as exc:
            response = exc  # preserve server rejection as evidence, not a transport failure
        with response:
            status, response_headers, final_url = response.status, dict(response.headers), response.url
            body = response.read(MAX_BODY + 1)
            truncated = len(body) > MAX_BODY
            body = body[:MAX_BODY]
    except Exception as exc:
        error = type(exc).__name__ + ': ' + str(exc)
    body_file = output / (name + '.body')
    with body_file.open('xb') as handle:
        handle.write(body)
    receipt = {**spec, 'started_utc': started, 'finished_utc': now(),
               'wall_seconds': time.perf_counter() - wall, 'status': status,
               'response_headers': response_headers, 'final_url': final_url,
               'request_body_sha256': hashlib.sha256(payload).hexdigest() if payload else None,
               'bytes': len(body), 'sha256': hashlib.sha256(body).hexdigest(),
               'body_file': body_file.name, 'response_truncated': truncated,
               'transport_error': error, 'auth_supplied': False, 'retries': 0}
    save_json(output / (name + '.receipt.json'), receipt)
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    repo = Path(__file__).resolve().parents[2]
    if output == repo or repo in output.parents:
        parser.error('response bodies must be stored outside the repository')
    output.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).read_bytes()
    declaration = {'schema_version': 1, 'decision_id': 'D-104', 'declared_utc': now(),
                   'purpose': 'unauthenticated bounded public archive access feasibility only',
                   'source_sha256': hashlib.sha256(source).hexdigest(),
                   'python_version': sys.version, 'timeout_seconds_per_request': TIMEOUT,
                   'response_body_cap_per_request': MAX_BODY, 'requests': request_specs(),
                   'max_requests': 4, 'retries': 0, 'credentials_used': False,
                   'labels_opened': False, 'window_48h_declared': False,
                   'downloads_historical_event_payloads': False,
                   'stop_rule': 'if access is blocked, stop before replay/window/labels; no alternate strategy'}
    save_json(output / 'preprobe-declaration.json', declaration)
    receipts = [probe(spec, output, index) for index, spec in enumerate(request_specs(), 1)]
    result = {'schema_version': 1, 'finished_utc': now(), 'requests': receipts,
              'planner_success_hosts': [r['host'] for r in receipts if r['method'] == 'POST'
                                        and r['status'] == 200 and not r['response_truncated']],
              'archive_access_proven': False, 'causal_replay_proven': False,
              'paid_access_used': False, 'labels_opened': False,
              'note': 'Even HTTP 200 planning alone does not prove archive download, zero-dollar eligibility or causal history.'}
    save_json(output / 'probe-result.json', result)
    print(json.dumps({'statuses': [r['status'] for r in receipts],
                      'planner_success_hosts': result['planner_success_hosts'],
                      'output': str(output)}, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
