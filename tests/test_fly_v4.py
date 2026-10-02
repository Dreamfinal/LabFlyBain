from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import FrozenInstanceError

from labflybain.fly_v4 import FlyV4, FlyV4Config


def _record(number: int, tick: str, title: str, source: str = "www.example.com.") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"record-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": "https://example.com/" + title.replace(" ", "-"),
        "text": None,
    }


def _chunk(tick: str, records: list[dict[str, object]], final: bool = True) -> dict[str, object]:
    return {
        "final_chunk": final,
        "observed_at_utc": tick,
        "records": records,
        "tick_id": tick,
    }


class FlyV4Tests(unittest.TestCase):
    def test_defaults_are_frozen_round_one_values(self) -> None:
        config = FlyV4Config()
        self.assertEqual(
            (config.excitatory_gain, config.inhibitory_gain, config.decay,
             config.normalization, config.signal_threshold, config.watch_ratio),
            (4.0, 1.0, 0.5, 1.0, 0.05, 0.5),
        )
        with self.assertRaises(FrozenInstanceError):
            config.decay = 0.9  # type: ignore[misc]

    def test_pinned_topology_uses_all_direct_edges_and_signed_sum(self) -> None:
        fly = FlyV4()
        edges = fly.topology_edges
        self.assertEqual(len(edges), 127)
        self.assertEqual(len({edge[0] for edge in edges}), 127)
        self.assertEqual(len({edge[1] for edge in edges}), 2)
        self.assertEqual(sum(edge[2] for edge in edges), 1177)
        self.assertEqual(tuple(edge[0] for edge in edges), tuple(sorted(edge[0] for edge in edges)))

    def test_nonfinal_chunk_is_buffered_and_matches_single_final_tick(self) -> None:
        tick = "2024-01-01T00:00:00Z"
        first = _record(1, tick, "Intel chips")
        second = _record(2, tick, "Intel profits")
        split = FlyV4()
        pending = split.process_tick(_chunk(tick, [first], final=False))
        self.assertEqual(pending["discoveries"], [])
        final = split.process_tick(_chunk(tick, [second], final=True))

        whole = FlyV4().process_tick(_chunk(tick, [first, second], final=True))
        self.assertEqual(final, whole)
        self.assertLessEqual(len(final["discoveries"]), 32)

    def test_duplicate_title_is_one_fingerprint_but_sources_are_retained(self) -> None:
        tick = "2024-01-01T00:00:00Z"
        fly = FlyV4(FlyV4Config(signal_threshold=0.001))
        first = _record(1, tick, "alpha beta", "www.Example.COM.")
        second = _record(2, tick, "alpha beta", "other.example.org")
        output = fly.process_tick(_chunk(tick, [first, second]))
        pattern = fly._patterns[("alpha", "beta")]
        self.assertEqual(pattern.n_by_tick[0], 1)
        self.assertEqual(pattern.s_by_tick[0], 2)
        matching = [item for item in output["discoveries"] if item["discovery_id"] == pattern.discovery_id]
        self.assertTrue(matching)
        expected = min(first["record_id"], second["record_id"])
        self.assertEqual(matching[0]["evidence_record_ids"], [expected])

    def test_future_records_cannot_appear_in_prefix_evidence(self) -> None:
        tick0 = "2024-01-01T00:00:00Z"
        tick1 = "2024-01-01T00:15:00Z"
        old = _record(1, tick0, "alpha beta")
        future = _record(2, tick1, "alpha beta")
        fly = FlyV4(FlyV4Config(signal_threshold=0.001))
        prefix = fly.process_tick(_chunk(tick0, [old]))
        self.assertTrue(all(old["record_id"] in item["evidence_record_ids"] for item in prefix["discoveries"]))
        self.assertTrue(all(future["record_id"] not in item["evidence_record_ids"] for item in prefix["discoveries"]))
        with self.assertRaises(ValueError):
            fly.process_tick(_chunk(tick0, [future]))

    def test_cap_does_not_mark_undelivered_candidates_or_backdate_first_date(self) -> None:
        tick = "2024-01-01T00:00:00Z"
        title = " ".join(f"term{index:02d}" for index in range(12))
        fly = FlyV4(FlyV4Config(signal_threshold=0.001))
        output = fly.process_tick(_chunk(tick, [_record(1, tick, title)]))
        self.assertLessEqual(len(output["discoveries"]), 32)
        delivered_ids = {item["discovery_id"] for item in output["discoveries"]}
        self.assertTrue(delivered_ids)
        for pattern in fly._patterns.values():
            if pattern.discovery_id in delivered_ids:
                self.assertEqual(pattern.first_detected_at_utc, tick)
            else:
                self.assertIsNone(pattern.first_detected_at_utc)
        self.assertEqual(json.loads(output["private_state"])["tick_index"], 0)
        self.assertLessEqual(len(output["private_state"].encode("utf-8")), 6000)


if __name__ == "__main__":
    unittest.main()
