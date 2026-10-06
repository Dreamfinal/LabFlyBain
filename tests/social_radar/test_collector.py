from __future__ import annotations

import hashlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from labflybain.social_radar.collector import (
    CollectorConfig,
    JetstreamCollector,
    _CaptureState,
    build_subscribe_uri,
)


class CollectorTests(unittest.TestCase):
    def test_legacy_uri_repeats_filters_and_cursor(self):
        uri = build_subscribe_uri(cursor=123, collections=("app.bsky.feed.post", "app.bsky.feed.repost"))
        self.assertIn("wantedCollections=app.bsky.feed.post", uri)
        self.assertIn("wantedCollections=app.bsky.feed.repost", uri)
        self.assertIn("cursor=123", uri)

    def test_output_must_be_outside_repository_and_new(self):
        with self.assertRaises(ValueError):
            JetstreamCollector(CollectorConfig(Path("capture")))
        with TemporaryDirectory() as temp:
            output = Path(temp) / "capture"
            collector = JetstreamCollector(CollectorConfig(output=output, max_events=0))
            self.assertFalse(output.exists())
            self.assertEqual(collector.output, output.resolve())

    def test_frame_index_preserves_absent_provider_fields(self):
        state = _CaptureState("2026-10-06T00:00:00Z", 1)
        frames = io.BytesIO()
        envelopes = io.BytesIO()
        frame = b'{"did":"did:plc:test","kind":"commit","commit":{"operation":"delete","collection":"app.bsky.feed.post","rkey":"r"}}'
        JetstreamCollector._append_frame(frames, envelopes, frame, state, 1_000_000)
        envelope = json.loads(envelopes.getvalue().decode())
        self.assertNotIn("time_us", envelope)
        self.assertNotIn("cursor", envelope)
        self.assertNotIn("event", envelope)
        self.assertIsNone(envelope["previous_frame_sha256"])
        self.assertEqual(envelope["frame_length"], len(frame))
        self.assertEqual(envelope["frame_sha256"], hashlib.sha256(frame).hexdigest())


if __name__ == "__main__":
    unittest.main()
