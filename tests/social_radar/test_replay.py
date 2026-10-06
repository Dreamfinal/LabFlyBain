import hashlib
import json
from pathlib import Path
import tempfile
import time
import unittest
from labflybain.social_radar.collector import JetstreamCollector, _CaptureState
from labflybain.social_radar.replay import replay

class ReplayTests(unittest.TestCase):
    def test_replay_preserves_create_snapshot_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            capture = base / "capture"
            capture.mkdir()
            state = _CaptureState("2026-10-06T00:00:00Z", 0)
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
            first = replay(capture, base / "first")
            second = replay(capture, base / "second")
            docs = json.loads((base / "first" / "documents.json").read_text(encoding="utf-8"))
            self.assertEqual(docs[0]["text"], "Example company announces profit")
            self.assertEqual(first["clustering"]["assignment_sequence_sha256"],
                             second["clustering"]["assignment_sequence_sha256"])
            self.assertEqual(first["clustering"]["original_posts"], 2)
            self.assertFalse(first["protocol_frozen"])

if __name__ == "__main__":
    unittest.main()
