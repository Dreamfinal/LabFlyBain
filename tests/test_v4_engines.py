from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from labflybain.code_angles_v4 import CodeAnglesV4
from labflybain.fly_angles_v4 import FlyAnglesV4, FlyAnglesV4Config


def record(number: int, tick: str, title: str, source: str = "news.example") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"engines-v4-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": f"https://{source}/story/{number}",
        "text": None,
    }


def chunk(tick: str, records: list[dict[str, object]], final: bool = True) -> dict[str, object]:
    return {"final_chunk": final, "observed_at_utc": tick, "records": records, "tick_id": tick}


class V4EngineTests(unittest.TestCase):
    def _schema(self) -> dict:
        path = Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_output_schema_v2.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_code_uses_raw_news_and_emits_bounded_specific_object_angles(self) -> None:
        code = CodeAnglesV4()
        t0, t1 = "2024-02-01T00:00:00Z", "2024-02-01T00:15:00Z"
        code.process_tick(chunk(t0, [record(1, t0, "FAA restricts Boeing 737 MAX production")]))
        output = code.process_tick(chunk(t1, [record(2, t1, "Akasa orders 737 MAX aircraft for customer growth", "two.example")]))
        self.assertEqual(len(output["discoveries"]), 1)
        self.assertIn("737 MAX", json.dumps(output["discoveries"][0], ensure_ascii=False))
        Draft202012Validator(self._schema(), format_checker=FormatChecker()).validate(output)

    def test_code_can_emit_three_event_angle(self) -> None:
        code = CodeAnglesV4()
        ticks = [f"2024-02-01T00:{minute:02}:00Z" for minute in (0, 15, 30)]
        code.process_tick(chunk(ticks[0], [record(3, ticks[0], "FAA restricts Boeing 737 MAX production")]))
        code.process_tick(chunk(ticks[1], [record(4, ticks[1], "Akasa orders 737 MAX aircraft for customer growth", "two.example")]))
        output = code.process_tick(chunk(ticks[2], [record(5, ticks[2], "Boeing 737 MAX delivery shortage raises airline costs", "three.example")]))
        self.assertTrue(any(len(item["evidence_groups"]) == 3 for item in output["discoveries"]))

    def test_fly_topology_controls_attention(self) -> None:
        t0, t1 = "2024-02-02T00:00:00Z", "2024-02-02T00:15:00Z"
        normal = FlyAnglesV4()
        normal.process_tick(chunk(t0, [record(6, t0, "FAA restricts Boeing 737 MAX production")]))
        normal_output = normal.process_tick(chunk(t1, [record(7, t1, "Akasa orders 737 MAX aircraft for customer growth", "two.example")]))
        muted = FlyAnglesV4(FlyAnglesV4Config(global_excitatory_gain=0.0))
        muted.process_tick(chunk(t0, [record(8, t0, "FAA restricts Boeing 737 MAX production")]))
        muted_output = muted.process_tick(chunk(t1, [record(9, t1, "Akasa orders 737 MAX aircraft for customer growth", "two.example")]))
        self.assertEqual(len(normal.topology_edges), 127)
        self.assertEqual(sum(edge[2] for edge in normal.topology_edges), 1177)
        self.assertTrue(normal_output["discoveries"])
        self.assertEqual(muted_output["discoveries"], [])

    def test_delivery_cap_does_not_backdate_first_detection(self) -> None:
        t0, t1, t2 = "2024-02-03T00:00:00Z", "2024-02-03T00:15:00Z", "2024-02-03T00:30:00Z"
        engines = [
            CodeAnglesV4(max_discoveries=1),
            FlyAnglesV4(FlyAnglesV4Config(max_discoveries=1)),
        ]
        for offset, engine in enumerate(engines, start=20):
            engine.process_tick(chunk(t0, [
                record(offset, t0, "FAA restricts Boeing 737 MAX production"),
                record(offset + 1, t0, "AT&T outage causes service disruption", "telecom-one.example"),
            ]))
            first = engine.process_tick(chunk(t1, [
                record(offset + 10, t1, "Akasa orders 737 MAX aircraft for customer growth", "two.example"),
                record(offset + 11, t1, "AT&T posts quarterly earnings results", "telecom-two.example"),
            ]))
            self.assertEqual(len(first["discoveries"]), 1)
            second = engine.process_tick(chunk(t2, []))
            self.assertEqual(len(second["discoveries"]), 1)
            self.assertEqual(second["discoveries"][0]["first_detected_at_utc"], t2)

    def test_future_record_and_nonfinal_chunk_guards(self) -> None:
        code = CodeAnglesV4()
        tick = "2024-02-03T00:00:00Z"
        self.assertEqual(code.process_tick(chunk(tick, [record(10, tick, "Intel reports weak earnings")], False))["discoveries"], [])
        with self.assertRaisesRegex(ValueError, "future_record"):
            CodeAnglesV4().process_tick(chunk(tick, [record(11, "2024-02-03T00:15:00Z", "Intel shares fall")]))


if __name__ == "__main__":
    unittest.main()
