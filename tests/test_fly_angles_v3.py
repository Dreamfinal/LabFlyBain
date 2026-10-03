from __future__ import annotations

import hashlib
import json
import unittest

from labflybain.fly_angles_v3 import FlyAnglesV3, FlyAnglesV3Config


def record(number: int, tick: str, title: str, source: str = "news.example") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"fly-v3-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": f"https://{source}/story/{number}",
        "text": None,
    }


def chunk(tick: str, records: list[dict[str, object]], final: bool = True) -> dict[str, object]:
    return {"final_chunk": final, "observed_at_utc": tick, "records": records, "tick_id": tick}


class FlyAnglesV3Tests(unittest.TestCase):
    def test_pinned_topology_and_nonfinal_chunk(self) -> None:
        fly = FlyAnglesV3()
        self.assertEqual(len(fly.topology_edges), 127)
        self.assertEqual(sum(edge[2] for edge in fly.topology_edges), 1177)
        tick = "2024-02-01T00:00:00Z"
        output = fly.process_tick(chunk(tick, [record(1, tick, "Boeing production faces aircraft shortage")], final=False))
        self.assertEqual(output["discoveries"], [])
        self.assertLessEqual(len(output["private_state"].encode("utf-8")), 6000)

    def test_same_event_direct_link_is_grounded_and_signal_or_watch(self) -> None:
        fly = FlyAnglesV3()
        t0, tick = "2024-02-01T00:00:00Z", "2024-02-01T00:15:00Z"
        fly.process_tick(chunk(t0, [record(1, t0, "Boeing production shortage limits 737 MAX supply")]))
        output = fly.process_tick(chunk(tick, [record(2, tick, "Boeing orders 737 MAX aircraft after production shortage")]))
        self.assertTrue(output["discoveries"])
        item = output["discoveries"][0]
        self.assertIn(item["state"], {"WATCH", "SIGNAL"})
        self.assertEqual(item["relationship_kind"], "DIRECT_LINK" if item["state"] == "SIGNAL" else "POSSIBLE_LINK")
        self.assertGreaterEqual(len(item["evidence_groups"]), 2)
        self.assertTrue(all(isinstance(group["summary"], str) and group["summary"] for group in item["evidence_groups"]))
        ids = [rid for group in item["evidence_groups"] for rid in group["record_ids"]]
        self.assertEqual(set(ids), set(item["evidence_record_ids"]))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("Boeing", " ".join(item["entities"]))
        self.assertIn("ได้รับผล", item["writer_question"])

    def test_causal_order_and_future_rejection(self) -> None:
        fly = FlyAnglesV3()
        t0 = "2024-02-02T00:00:00Z"
        t1 = "2024-02-02T00:15:00Z"
        fly.process_tick(chunk(t0, [record(3, t0, "Intel reports weak earnings and shares fall")]))
        output = fly.process_tick(chunk(t1, [record(4, t1, "Intel chip orders rebound as customers return")]))
        self.assertTrue(output["discoveries"])
        with self.assertRaisesRegex(ValueError, "future_record"):
            FlyAnglesV3().process_tick(chunk(t0, [record(5, t1, "Intel earnings improve")]))
        with self.assertRaisesRegex(ValueError, "tick_order_invalid"):
            fly.process_tick(chunk(t0, [record(6, t0, "Intel reports another earnings update")]))

    def test_unrelated_company_does_not_bridge_and_near_copy_is_event_deduped(self) -> None:
        fly = FlyAnglesV3()
        t0 = "2024-02-03T00:00:00Z"
        t1 = "2024-02-03T00:15:00Z"
        fly.process_tick(chunk(t0, [record(7, t0, "Intel production faces chip shortage")]))
        self.assertEqual(fly.process_tick(chunk(t1, [record(8, t1, "Disney launches streaming product")]))["discoveries"], [])
        dedup = FlyAnglesV3()
        dedup.process_tick(chunk(t0, [record(9, t0, "Intel shares plunge as chip maker falls behind AI race")]))
        dedup.process_tick(chunk(t1, [record(10, t1, "Intel share price plunges as chip maker falls behind AI race", "mirror.example")]))
        self.assertEqual(len(dedup._events), 1)

    def test_cross_actor_object_bridge_and_distinct_questions(self) -> None:
        fly = FlyAnglesV3()
        t0 = "2024-02-04T00:00:00Z"
        t1 = "2024-02-04T00:15:00Z"
        fly.process_tick(chunk(t0, [record(11, t0, "Boeing aircraft production shortage limits 737 MAX supply")]))
        output = fly.process_tick(chunk(t1, [record(12, t1, "Akasa orders 737 MAX aircraft for customer growth")]))
        self.assertTrue(output["discoveries"])
        item = output["discoveries"][0]
        self.assertIn("object:737 MAX", item["signal_basis"])
        self.assertEqual(len({group["role"] for group in item["evidence_groups"]}), len(item["evidence_groups"]))
        self.assertTrue(any("customers" in item["writer_question"] or "buyers" in item["writer_question"] for _ in [0]))

    def test_circuit_controls_emission(self) -> None:
        titles = [("Boeing production shortage limits 737 MAX supply", "Akasa orders 737 MAX aircraft")]
        t0, t1 = "2024-02-05T00:00:00Z", "2024-02-05T00:15:00Z"
        normal = FlyAnglesV3()
        normal.process_tick(chunk(t0, [record(13, t0, titles[0][0])]))
        normal_output = normal.process_tick(chunk(t1, [record(14, t1, titles[0][1])]))
        muted = FlyAnglesV3(FlyAnglesV3Config(global_excitatory_gain=0.000001))
        muted.process_tick(chunk(t0, [record(15, t0, titles[0][0])]))
        muted_output = muted.process_tick(chunk(t1, [record(16, t1, titles[0][1])]))
        self.assertTrue(normal_output["discoveries"])
        self.assertEqual(muted_output["discoveries"], [])


if __name__ == "__main__":
    unittest.main()
