import hashlib
import json
from pathlib import Path
import tempfile
import time
import unittest
from labflybain.social_radar.collector import JetstreamCollector, LEGACY_CURSOR_FIELD, _CaptureState
from labflybain.social_radar.replay import replay

class ReplayTests(unittest.TestCase):
    @staticmethod
    def _capture(path: Path, *, cursors: list[int], time_values: list[int] | None = None) -> None:
        path.mkdir()
        state = _CaptureState("2026-10-06T00:00:00Z", 0)
        with (path / "frames.ndjson").open("ab") as frames, (path / "envelopes.ndjson").open("ab") as envelopes:
            for index, cursor in enumerate(cursors):
                time_us = cursor if time_values is None else time_values[index]
                event = {"kind": "commit", "did": f"did:example:{cursor}", "cursor": cursor, "time_us": time_us,
                         "commit": {"operation": "create", "collection": "app.bsky.feed.post", "rkey": str(cursor),
                                    "cid": str(cursor), "rev": str(cursor), "record": {"langs": ["en"], "text": f"Story {cursor}"}}}
                JetstreamCollector._append_frame(frames, envelopes, json.dumps(event).encode(), state)
        files = [{"path": p.name, "bytes": p.stat().st_size,
                  "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                 for p in path.iterdir()]
        (path / "manifest.json").write_text(json.dumps({
            "complete": True, "counts": {"events": len(cursors)}, "wall_seconds": 10,
            "started_monotonic_ns": 0, "acquisition_finished_monotonic_ns": time.monotonic_ns(),
            "decision_clock": {"domain": "received_monotonic_ns", "field": "received_monotonic_ns"},
            "source": {"host": "jetstream.us-east.bsky.network", "cursor_field": "cursor"}, "files": files}), encoding="utf-8")

    def test_replay_preserves_create_snapshot_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            capture = base / "capture"
            capture.mkdir()
            state = _CaptureState("2026-10-06T00:00:00Z", 0)
            state.resume_field = LEGACY_CURSOR_FIELD
            events = []
            for time_us, op, key, text in [
                    (1_000_000, "create", "a", "Example company announces profit"),
                    (2_000_000, "update", "a", "Later changed claim"),
                    (2_101_000_000, "create", "b", "Unrelated weather update")]:
                events.append({"kind": "commit", "did": "did:example:one", "time_us": time_us,
                    "commit": {"operation": op, "collection": "app.bsky.feed.post",
                        "rkey": key, "cid": str(time_us), "rev": str(time_us),
                        "record": {"langs": ["en"], "text": text}}})
            with (capture / "frames.ndjson").open("ab") as frames, (capture / "envelopes.ndjson").open("ab") as envelopes:
                for event in events:
                    JetstreamCollector._append_frame(frames, envelopes, json.dumps(event).encode(), state, 1_000_000)
            (capture / "attempts.ndjson").write_text("", encoding="utf-8")
            pins = [{"path": p.name, "bytes": p.stat().st_size,
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                    for p in capture.iterdir()]
            (capture / "manifest.json").write_text(json.dumps({
                "complete": True, "counts": {"events": 3}, "wall_seconds": 2100,
                "started_monotonic_ns": 0, "acquisition_finished_monotonic_ns": time.monotonic_ns(),
                "files": pins}), encoding="utf-8")
            with self.assertRaises(ValueError):
                replay(capture, base / "canonical-reject", clock_domain="received_monotonic_ns")
            first = replay(capture, base / "first", clock_domain="received_monotonic_ns", allow_legacy_source_local_clock=True)
            second = replay(capture, base / "second", clock_domain="received_monotonic_ns", allow_legacy_source_local_clock=True)
            legacy = replay(capture, base / "legacy", clock_domain="legacy_provider_time_us")
            docs = json.loads((base / "first" / "documents.json").read_text(encoding="utf-8"))
            self.assertEqual(docs[0]["text"], "Example company announces profit")
            self.assertEqual(first["clustering"]["assignment_sequence_sha256"],
                             second["clustering"]["assignment_sequence_sha256"])
            self.assertEqual(first["clustering"]["original_posts"], 2)
            self.assertFalse(first["protocol_frozen"])
            self.assertEqual(first["clock_domain"], "received_monotonic_ns")
            self.assertTrue(first["capture"]["legacy_source_local_clock_diagnostic"])
            self.assertEqual(legacy["clock_domain"], "legacy_provider_time_us")

    def test_replay_requires_explicit_clock_domain(self):
        with tempfile.TemporaryDirectory() as temporary:
            capture = Path(temporary) / "capture"
            capture.mkdir()
            (capture / "manifest.json").write_text(json.dumps({"complete": True}), encoding="utf-8")
            with self.assertRaises(ValueError):
                replay(capture, Path(temporary) / "out")

    def test_replay_compares_primary_shadow_in_cursor_space(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            self._capture(base / "primary", cursors=[10, 12, 14])
            self._capture(base / "shadow", cursors=[10, 12, 13, 14])
            report = replay(base / "primary", base / "audit", base / "shadow", clock_domain="received_monotonic_ns")
            comparator = report["capture"]["observed_comparator"]
            self.assertEqual(comparator["clock_domain"], "provider_cursor")
            self.assertEqual(comparator["missing_from_primary"], 1)

    def test_replay_blind_packet_preserves_causal_quote_context(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            capture = base / "capture"
            capture.mkdir()
            state = _CaptureState("2026-10-06T00:00:00Z", 0)
            target_uri = "at://did:example:one/app.bsky.feed.post/target"
            events = [
                {"kind": "commit", "did": "did:example:one", "cursor": 10, "time_us": 10,
                 "commit": {"operation": "create", "collection": "app.bsky.feed.post", "rkey": "target",
                             "cid": "cid-target", "rev": "10", "record": {"langs": ["en"], "text": "Target announcement"}}},
                {"kind": "commit", "did": "did:example:two", "cursor": 11, "time_us": 11,
                 "commit": {"operation": "create", "collection": "app.bsky.feed.post", "rkey": "quote",
                             "cid": "cid-quote", "rev": "11", "record": {"langs": ["en"], "text": "Commentary", "embed": {"$type": "app.bsky.embed.record", "record": {"uri": target_uri, "cid": "cid-target"}}}}},
            ]
            with (capture / "frames.ndjson").open("ab") as frames, (capture / "envelopes.ndjson").open("ab") as envelopes:
                for event in events:
                    JetstreamCollector._append_frame(frames, envelopes, json.dumps(event).encode(), state)
            (capture / "attempts.ndjson").write_text("", encoding="utf-8")
            files = [{"path": p.name, "bytes": p.stat().st_size,
                      "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                     for p in capture.iterdir()]
            (capture / "manifest.json").write_text(json.dumps({
                "complete": True, "counts": {"events": 2}, "wall_seconds": 10,
                "started_monotonic_ns": 0, "acquisition_finished_monotonic_ns": time.monotonic_ns(),
                "decision_clock": {"domain": "received_monotonic_ns", "field": "received_monotonic_ns"},
                "source": {"host": "jetstream.us-east.bsky.network", "cursor_field": "cursor"},
                "files": files}), encoding="utf-8")
            report = replay(capture, base / "audit", clock_domain="received_monotonic_ns")
            self.assertEqual(report["clustering"]["native_repost_activity"], 0)
            packets = json.loads((base / "audit" / "blind-packets.json").read_text(encoding="utf-8"))
            self.assertEqual(packets["editorial_packets"], [])
            views = [view for pair in packets["pair_packets"] for view in (pair["a"], pair["b"])]
            self.assertTrue(any("quote_context" in view for view in views))

    def test_legacy_local_clock_diagnostic_compares_provider_time(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            times = [1_000_000_000, 2_000_000_000, 10_000_000_000]
            self._capture(base / "primary", cursors=[10, 12, 14], time_values=times)
            self._capture(base / "shadow", cursors=[10, 12, 14], time_values=times)
            for name in ("primary", "shadow"):
                path = base / name / "manifest.json"
                manifest = json.loads(path.read_text(encoding="utf-8"))
                manifest["source"].pop("cursor_field", None)
                path.write_text(json.dumps(manifest), encoding="utf-8")
            report = replay(base / "primary", base / "audit", base / "shadow",
                            clock_domain="received_monotonic_ns",
                            allow_legacy_source_local_clock=True)
            self.assertTrue(report["capture"]["legacy_source_local_clock_diagnostic"])
            self.assertEqual(report["capture"]["observed_comparator"]["clock_domain"], "legacy_provider_time_us")

if __name__ == "__main__":
    unittest.main()
