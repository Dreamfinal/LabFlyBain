from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from labflybain.social_radar.fold import EvidenceError, Fold, iter_envelopes


def envelope(*, seq: int, time_us: int, operation: str = "create", rev: str = "rev", cid: str = "cid", text: str = "story", cursor: int | None = None) -> dict:
    value = {
        "schema_version": 1,
        "local_seq": seq,
        "received_at_utc": "2026-10-06T00:00:00Z",
        "received_monotonic_ns": seq + 1,
        "time_us": time_us,
        "frame_sha256": f"{seq:064x}",
        "event": {
            "did": "did:plc:test",
            "kind": "commit",
            "time_us": time_us,
            "commit": {
                "operation": operation,
                "collection": "app.bsky.feed.post",
                "rkey": "post",
                "rev": rev,
                "cid": cid,
                "record": {"text": text} if operation != "delete" else None,
            },
        },
    }

    if cursor is not None:
        value["cursor"] = cursor
        value["event"]["cursor"] = cursor
    return value


class FoldTests(unittest.TestCase):
    def test_iter_envelopes_is_arrival_order_and_checks_local_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "envelopes.ndjson"
            path.write_text("\n".join(json.dumps(envelope(seq=i, time_us=i)) for i in range(2)) + "\n", encoding="utf-8")
            self.assertEqual([row["local_seq"] for row in iter_envelopes(path, allow_embedded=True)], [0, 1])
            path.write_text(json.dumps(envelope(seq=1, time_us=1)) + "\n", encoding="utf-8")
            with self.assertRaises(EvidenceError):
                list(iter_envelopes(path, allow_embedded=True))

    def test_duplicate_tie_out_of_order_and_tombstone_are_preserved(self):
        fold = Fold()
        first = envelope(seq=0, time_us=100)
        second = envelope(seq=1, time_us=100, rev="rev2", cid="cid2", text="different")
        old = envelope(seq=2, time_us=90, rev="rev-old", cid="cid-old", text="old")
        delete = envelope(seq=3, time_us=110, operation="delete", rev="rev3", cid="cid3")
        self.assertEqual(fold.apply(first), "applied")
        self.assertEqual(fold.apply(first), "duplicate")
        self.assertEqual(fold.apply(second), "applied")
        self.assertEqual(fold.apply(old), "out_of_order")
        self.assertEqual(fold.apply(delete), "tombstone")
        self.assertNotIn(("did:plc:test", "app.bsky.feed.post", "post"), fold.active_records)
        self.assertIn(("did:plc:test", "app.bsky.feed.post", "post"), fold.tombstones)
        self.assertEqual(len(fold.operations), 4)

    def test_semantic_duplicate_survives_frame_reserialization(self):
        fold = Fold()
        first = envelope(seq=0, time_us=100)
        second = dict(first)
        second["frame_sha256"] = "f" * 64
        second["event"] = json.loads(json.dumps(first["event"], separators=(",", ":")))
        self.assertEqual(fold.apply(first), "applied")
        self.assertEqual(fold.apply(second), "duplicate")

    def test_delete_before_create_does_not_expose_text(self):
        fold = Fold()
        delete = envelope(seq=0, time_us=100, operation="delete")
        create = envelope(seq=1, time_us=90, operation="create", text="should not replace tombstone")
        self.assertEqual(fold.apply(delete), "tombstone")
        self.assertEqual(fold.apply(create), "out_of_order")
        self.assertNotIn(("did:plc:test", "app.bsky.feed.post", "post"), fold.active_records)
        self.assertEqual(fold.tombstones[("did:plc:test", "app.bsky.feed.post", "post")].cid, "cid")

    def test_cursor_is_preserved_and_controls_order_when_present(self):
        fold = Fold(clock_domain="received_monotonic_ns")
        first = envelope(seq=0, time_us=100, cursor=900)
        second = envelope(seq=1, time_us=1, cursor=901, rev="rev2", cid="cid2")
        self.assertEqual(fold.apply(first), "applied")
        self.assertEqual(fold.apply(second), "applied")
        self.assertEqual(fold.active_records[("did:plc:test", "app.bsky.feed.post", "post")]["cursor"], 901)
        self.assertEqual(fold.active_records[("did:plc:test", "app.bsky.feed.post", "post")]["clock_domain"], "received_monotonic_ns")

    def test_iter_envelopes_rejects_cursor_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "envelopes.ndjson"
            path.write_text("\n".join(json.dumps(envelope(seq=i, time_us=i, cursor=10 - i)) for i in range(2)) + "\n", encoding="utf-8")
            with self.assertRaises(EvidenceError):
                list(iter_envelopes(path, allow_embedded=True))

    def test_iter_envelopes_rejects_receive_clock_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "envelopes.ndjson"
            first = envelope(seq=0, time_us=0)
            second = envelope(seq=1, time_us=1)
            second["received_monotonic_ns"] = 0
            path.write_text("\n".join(json.dumps(item) for item in (first, second)) + "\n", encoding="utf-8")
            with self.assertRaises(EvidenceError):
                list(iter_envelopes(path, allow_embedded=True))

    def test_iter_envelopes_rejects_cursor_reuse_for_different_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "envelopes.ndjson"
            first = envelope(seq=0, time_us=0, cursor=42)
            second = envelope(seq=1, time_us=1, cursor=42, rev="different")
            path.write_text("\n".join(json.dumps(item) for item in (first, second)) + "\n", encoding="utf-8")
            with self.assertRaises(EvidenceError):
                list(iter_envelopes(path, allow_embedded=True))

    def test_canonical_manifest_rejects_missing_or_boolean_cursor(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "frames.ndjson").write_text("", encoding="utf-8")
            (path / "manifest.json").write_text(json.dumps({"source": {"cursor_field": "cursor"}}), encoding="utf-8")
            for cursor in (None, True, 1.5, "1"):
                value = envelope(seq=0, time_us=0, cursor=cursor) if cursor is not None else envelope(seq=0, time_us=0)
                if cursor is not None:
                    value["event"]["cursor"] = cursor
                (path / "envelopes.ndjson").write_text(json.dumps(value) + "\n", encoding="utf-8")
                with self.assertRaises(EvidenceError):
                    list(iter_envelopes(path, allow_embedded=True))


if __name__ == "__main__":
    unittest.main()
