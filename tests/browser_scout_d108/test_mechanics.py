"""Synthetic, mechanics-only D108 checks.

These tests deliberately never contact Bluesky and never inspect a semantic label.
"""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from urllib.parse import urlencode

import jsonschema


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "experiments" / "LAB-002-social-news-radar" / "browser_mechanics_d108.py"
OBS_SCHEMA_PATH = ROOT / "experiments" / "LAB-002-social-news-radar" / "browser-observation-d108.schema.json"
ACTION_SCHEMA_PATH = ROOT / "experiments" / "LAB-002-social-news-radar" / "browser-action-d108.schema.json"


def _load_mechanics():
    spec = importlib.util.spec_from_file_location("browser_mechanics_d108_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


M = _load_mechanics()
ACTOR = "did:plc:synthetic"
URI = "at://did:plc:author/app.bsky.feed.post/one"
URI_TWO = "at://did:plc:author/app.bsky.feed.post/two"


def _clock(second: int, monotonic_ns: int):
    return {"utc": f"2026-01-01T00:00:{second:02d}+00:00", "monotonic_ns": monotonic_ns}


def _post(uri=URI, *, text="synthetic post", cid="cid-one", created="2026-01-01T00:00:00Z"):
    return {
        "uri": uri,
        "cid": cid,
        "record": {
            "text": text,
            "createdAt": created,
            "facets": [],
            "reply": {},
        },
        "author": {"did": "did:plc:author", "handle": "synthetic.example"},
        "indexedAt": "2026-01-01T00:00:01Z",
        "likeCount": 1,
        "replyCount": 2,
        "repostCount": 3,
        "quoteCount": 4,
    }


def _feed(*posts, cursor="cursor-next"):
    return {"feed": [{"post": post} for post in posts], "cursor": cursor}


def _write_single_event_tape(directory: Path):
    """Write one valid START event with a synthetic response body."""
    received = _clock(1, 100)
    action = {"kind": "START"}
    data = _feed(_post())
    raw = M.canonical(data)
    body_file = "response-01.json"
    (directory / body_file).write_bytes(raw)
    receipt = {
        "url": M.HOST + "app.bsky.feed.getAuthorFeed?" + urlencode(
            {"actor": ACTOR, "limit": 10, "filter": "posts_with_replies", "includePins": "false"}
        ),
        "request_started": _clock(0, 90),
        "received": received,
        "status": 200,
        "headers": {"content-type": "application/json"},
        "error": None,
        "bytes": len(raw),
        "sha256": M.sha(raw),
        "body_file": body_file,
        "retries": 0,
        "auth_supplied": False,
        "truncated": False,
    }
    body = M.Body(ACTOR)
    observation = body.apply(action, data, received, 0)
    event = {
        "action": action,
        "receipt": receipt,
        "observation": observation,
        "previous_sha256": "0" * 64,
    }
    digest = M.sha(M.canonical(event))
    event["sha256"] = digest
    (directory / "tape.jsonl").write_bytes(M.canonical(event))
    declaration = {
        "schema_version": M.VERSION,
        "limits": M.LIMITS,
        "actor": ACTOR,
    }
    (directory / "declaration.json").write_bytes(M.canonical(declaration))
    summary = {
        "status": "PASS",
        "observations": 1,
        "final_chain_sha256": digest,
    }
    (directory / "summary.json").write_bytes(M.canonical(summary))
    return digest


class _FakeResponse:
    def __init__(self, status, raw):
        self.status = status
        self.headers = {"content-type": "application/json", "content-length": str(len(raw))}
        self._raw = raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self, limit=-1):
        return self._raw if limit < 0 else self._raw[:limit]


class _FakeOpener:
    def __init__(self, response):
        self.response = response

    def open(self, request, timeout):
        return self.response


def _run_mock_capture(directory, raw, status=200):
    directory = Path(directory)
    response = _FakeResponse(status, raw)
    patcher = mock.patch.object(M.urllib.request, "build_opener", return_value=_FakeOpener(response))
    patcher.start()
    try:
        summary = M.run(directory, M.SELECTED_ACTOR)
    finally:
        patcher.stop()
    return directory, summary


class BodyMechanicsTests(unittest.TestCase):
    def test_capture_rejects_wrong_actor_before_output_or_network(self):
        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory = Path(raw_dir) / "capture"
            with mock.patch.object(M.urllib.request, "build_opener", side_effect=AssertionError("network")):
                with self.assertRaisesRegex(ValueError, "preverified Reuters DID"):
                    M.run(directory, "did:plc:wrong")
            self.assertFalse(directory.exists())

    def test_first_seen_clock_survives_source_time_and_revision_edit(self):
        body = M.Body(ACTOR)
        first_clock = _clock(1, 100)
        first = body.apply({"kind": "START"}, _feed(_post()), first_clock, 0)["items"][0]

        edited = _post(
            text="edited source representation",
            cid="cid-two",
            created="2026-01-02T00:00:00Z",
        )
        second_clock = _clock(2, 200)
        second = body.apply({"kind": "NEXT_FEED"}, _feed(edited), second_clock, 1)["items"][0]

        self.assertEqual(second["source_time"], "2026-01-02T00:00:00Z")
        self.assertEqual(second["revision_cid"], "cid-two")
        self.assertEqual(second["first_observed"], first["first_observed"])
        self.assertEqual(second["first_observed"]["observation_seq"], 0)
        self.assertEqual(second["first_observed"]["monotonic_ns"], 100)
        self.assertEqual(second["evidence_received"]["monotonic_ns"], 200)

    def test_back_restores_prior_snapshot_without_future_hydration(self):
        body = M.Body(ACTOR)
        original = body.apply({"kind": "START"}, _feed(_post(text="original")), _clock(1, 100), 0)
        opened = body.apply(
            {"kind": "OPEN_ITEM", "item_id": URI},
            {"posts": [_post(text="future detail", cid="cid-future", created="2027-01-01T00:00:00Z")]},
            _clock(2, 200),
            1,
        )
        self.assertEqual(opened["view_type"], "ITEM")
        restored = body.apply({"kind": "BACK"}, None, _clock(3, 300), 2)
        self.assertEqual(restored["view_type"], "FEED")
        self.assertEqual(restored["items"], original["items"])
        self.assertNotEqual(restored["items"][0]["text"], "future detail")
        self.assertEqual(restored["coverage"]["state"], "RESTORED_SNAPSHOT")

    def test_invalid_unseen_and_coordinate_actions_fail_closed(self):
        body = M.Body(ACTOR)
        body.apply({"kind": "START"}, _feed(_post()), _clock(1, 100), 0)
        with self.assertRaises(ValueError):
            body.spec({"kind": "NOT_A_LOGICAL_ACTION"})
        with self.assertRaises(ValueError):
            body.spec({"kind": "OPEN_ITEM", "item_id": URI_TWO})
        with self.assertRaises(ValueError):
            body.spec({"kind": "OPEN_ITEM", "item_id": URI, "x": 4, "y": 5})

    def test_action_and_resource_budgets_reject_before_work(self):
        body = M.Body(ACTOR)
        body.apply({"kind": "START"}, _feed(_post()), _clock(1, 100), 0)
        cases = (
            ("actions", {"kind": "NEXT_FEED"}),
            ("opens", {"kind": "OPEN_ITEM", "item_id": URI}),
            ("expansions", {"kind": "EXPAND_THREAD", "item_id": URI}),
            ("routes", {"kind": "ROUTE", "item_id": URI}),
        )
        for counter, action in cases:
            with self.subTest(counter=counter):
                body.used[counter] = M.LIMITS[counter]
                with self.assertRaises(ValueError):
                    body.spec(action)
                body.used[counter] = 0

        body.used["visible_presentations"] = M.LIMITS["visible_presentations"] - 9
        with self.assertRaises(ValueError):
            body.spec({"kind": "NEXT_FEED"})

    def test_start_rejects_extra_fields(self):
        body = M.Body(ACTOR)
        with self.assertRaisesRegex(ValueError, "START may only initialize"):
            body.spec({"kind": "START", "item_id": URI})
        with self.assertRaisesRegex(ValueError, "START may only initialize"):
            body.spec({"kind": "START", "x": 1})

    def test_http_error_is_terminal_taped_and_replays_offline(self):
        raw = b'{"error":"RATE_LIMIT_SECRET"}'
        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory, summary = _run_mock_capture(Path(raw_dir) / "capture", raw, status=429)
            self.assertEqual(summary["status"], "STOPPED")
            self.assertEqual(summary["requests"], 1)
            self.assertEqual(summary["response_bytes"], len(raw))
            self.assertEqual(summary["observations"], 0)
            self.assertEqual(summary["events"], 1)
            self.assertEqual(summary["http_errors"], 1)
            self.assertNotIn("RATE_LIMIT_SECRET", summary["error"])

            terminal = json.loads((directory / "tape.jsonl").read_bytes().splitlines()[-1])
            self.assertEqual(terminal["event_type"], "ERROR")
            self.assertEqual(terminal["attempted_observation_seq"], 0)
            self.assertEqual(terminal["receipt"]["status"], 429)
            with mock.patch.object(M.urllib.request, "build_opener", side_effect=AssertionError("network")):
                replayed = M.replay(directory)
            self.assertEqual(replayed["status"], "PASS")
            self.assertTrue(replayed["recorded_failure"])
            self.assertEqual(replayed["observations"], 0)
            self.assertEqual(replayed["events"], 1)
            self.assertEqual(replayed["network_requests"], 0)

    def test_json_and_observation_schema_failures_are_terminal_without_raw_leak(self):
        invalid_post = _post(text="LEAK_SECRET", cid="cid-invalid")
        invalid_post["likeCount"] = -1
        cases = (
            (b'{"feed":[{"post":"LEAK_SECRET"}', "JSONDecodeError", 1),
            (M.canonical(_feed(invalid_post)), "ValueError", 0),
        )
        for raw, error_prefix, parse_errors in cases:
            with self.subTest(error_prefix=error_prefix):
                with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
                    directory, summary = _run_mock_capture(Path(raw_dir) / "capture", raw)
                    self.assertEqual(summary["status"], "STOPPED")
                    self.assertEqual(summary["observations"], 0)
                    self.assertEqual(summary["events"], 1)
                    self.assertEqual(summary["response_bytes"], len(raw))
                    self.assertEqual(summary["parse_errors"], parse_errors)
                    self.assertTrue(summary["error"].startswith(error_prefix + ":"))
                    self.assertNotIn("LEAK_SECRET", summary["error"])
                    terminal = json.loads((directory / "tape.jsonl").read_bytes().splitlines()[-1])
                    self.assertEqual(terminal["event_type"], "ERROR")
                    self.assertIsNone(terminal["receipt"]["error"])
                    self.assertEqual(terminal["receipt"]["bytes"], len(raw))
                    replayed = M.replay(directory)
                    self.assertEqual(replayed["status"], "PASS")
                    self.assertTrue(replayed["recorded_failure"])
                    self.assertEqual(replayed["observations"], 0)
                    self.assertEqual(replayed["events"], 1)

    def test_failed_receipt_body_deletion_and_receipt_corruption_reject_replay(self):
        raw = b'{"error":"RATE_LIMIT_SECRET"}'
        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory, _ = _run_mock_capture(Path(raw_dir) / "capture", raw, status=429)
            (directory / "response-01.json").unlink()
            with self.assertRaises((FileNotFoundError, ValueError)):
                M.replay(directory)

        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory, _ = _run_mock_capture(Path(raw_dir) / "capture", raw, status=429)
            lines = (directory / "tape.jsonl").read_bytes().splitlines()
            terminal = json.loads(lines[-1])
            terminal["receipt"]["bytes"] += 1
            terminal.pop("sha256")
            terminal["sha256"] = M.sha(M.canonical(terminal))
            (directory / "tape.jsonl").write_bytes(M.canonical(terminal))
            with self.assertRaisesRegex(ValueError, "response integrity mismatch"):
                M.replay(directory)

    def test_replay_is_network_free_and_rejects_response_corruption(self):
        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory = Path(raw_dir)
            _write_single_event_tape(directory)
            with mock.patch.object(M.urllib.request, "build_opener", side_effect=AssertionError("network")):
                result = M.replay(directory)
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["network_requests"], 0)

            (directory / "response-01.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "response integrity mismatch"):
                M.replay(directory)

    def test_replay_rejects_deleted_tape_event(self):
        with tempfile.TemporaryDirectory(prefix="labflybain-d108-") as raw_dir:
            directory = Path(raw_dir)
            _write_single_event_tape(directory)
            (directory / "tape.jsonl").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "seal mismatch"):
                M.replay(directory)


class SchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observation_schema = json.loads(OBS_SCHEMA_PATH.read_bytes())
        cls.action_schema = json.loads(ACTION_SCHEMA_PATH.read_bytes())

    def test_synthetic_observation_and_public_actions_validate(self):
        body = M.Body(ACTOR)
        observation = body.apply({"kind": "START"}, _feed(_post()), _clock(1, 100), 0)
        jsonschema.Draft202012Validator(self.observation_schema).validate(observation)
        for action in (
            {"kind": "NEXT_FEED"},
            {"kind": "OPEN_ITEM", "item_id": URI},
            {"kind": "EXPAND_THREAD", "item_id": URI},
            {"kind": "BACK"},
            {"kind": "SKIP", "item_id": URI},
            {"kind": "ROUTE", "item_id": URI},
        ):
            with self.subTest(action=action):
                jsonschema.Draft202012Validator(self.action_schema).validate(action)

    def test_schemas_reject_coordinates_extra_fields_and_public_start(self):
        validator = jsonschema.Draft202012Validator(self.action_schema)
        for invalid in (
            {"kind": "START"},
            {"kind": "SKIP", "item_id": URI, "x": 1},
            {"kind": "OPEN_ITEM", "item_id": URI, "y": 2},
            {"kind": "ROUTE", "item_id": "not-a-native-post-id"},
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(jsonschema.ValidationError):
                    validator.validate(invalid)

        body = M.Body(ACTOR)
        observation = body.apply({"kind": "START"}, _feed(_post()), _clock(1, 100), 0)
        malformed = copy.deepcopy(observation)
        malformed["unexpected"] = "future field"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.Draft202012Validator(self.observation_schema).validate(malformed)


if __name__ == "__main__":
    unittest.main()
