from __future__ import annotations

import hashlib
import io
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from labflybain.social_radar.collector import (
    CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS,
    CollectorConfig,
    JetstreamCollector,
    LEGACY_CURSOR_FIELD,
    _CaptureState,
    build_subscribe_uri,
)


class CollectorTests(unittest.TestCase):
    def test_default_is_canonical_cursor_source_and_local_clock(self):
        config = CollectorConfig(Path("capture"), max_events=0)
        self.assertEqual(config.endpoint, "wss://jetstream.us-east.bsky.network/subscribe")
        self.assertEqual(config.resume_field, "cursor")
        self.assertEqual(config.clock_domain, CLOCK_DOMAIN_RECEIVED_MONOTONIC_NS)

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
        state.resume_field = LEGACY_CURSOR_FIELD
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

    def test_canonical_commit_requires_integer_cursor(self):
        state = _CaptureState("2026-10-06T00:00:00Z", 1)
        frames = io.BytesIO()
        envelopes = io.BytesIO()
        missing = b'{"kind":"commit","commit":{"operation":"create"}}'
        with self.assertRaises(ValueError):
            JetstreamCollector._append_frame(frames, envelopes, missing, state)
        boolean = b'{"kind":"commit","cursor":true,"commit":{"operation":"create"}}'
        with self.assertRaises(ValueError):
            JetstreamCollector._append_frame(frames, envelopes, boolean, state)

    def test_cursor_resume_counts_inclusive_overlap_and_catchup(self):
        state = _CaptureState("2026-10-06T00:00:00Z", 1)
        state.resume_field = "cursor"
        frames = io.BytesIO()
        envelopes = io.BytesIO()
        first = b'{"kind":"commit","cursor":100,"time_us":100,"commit":{"operation":"create","collection":"app.bsky.feed.post","rkey":"a"}}'
        second = b'{"kind":"commit","cursor":101,"time_us":101,"commit":{"operation":"create","collection":"app.bsky.feed.post","rkey":"b"}}'
        JetstreamCollector._append_frame(frames, envelopes, first, state)
        state.attempt_highwater_cursor = state.last_cursor
        state.caught_up_pending = True
        JetstreamCollector._append_frame(frames, envelopes, first, state)
        JetstreamCollector._append_frame(frames, envelopes, second, state)
        self.assertEqual(state.last_cursor, 101)
        self.assertEqual(state.overlap_observations, 1)
        self.assertEqual(state.overlap_duplicate_count, 1)
        self.assertEqual(state.caught_up_observations, 1)


if __name__ == "__main__":
    unittest.main()
