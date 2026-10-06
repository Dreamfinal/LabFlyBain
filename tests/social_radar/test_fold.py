from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from labflybain.social_radar.fold import EvidenceError, Fold, iter_envelopes


def envelope(*, seq: int, time_us: int, operation: str = "create", rev: str = "rev", cid: str = "cid", text: str = "story") -> dict:
    return {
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


if __name__ == "__main__":
    unittest.main()
