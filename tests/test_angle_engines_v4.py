from __future__ import annotations

import hashlib
import json
import unittest

from labflybain.code_angles_v4 import CodeAnglesV4
from labflybain.fly_angles_v4 import FlyAnglesV4, FlyAnglesV4Config


def record(number: int, tick: str, title: str, source: str = "news.example") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"engine-v4-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": f"https://{source}/story/{number}",
        "text": None,
    }


def chunk(tick: str, records: list[dict[str, object]]) -> dict[str, object]:
    return {"tick_id": tick, "observed_at_utc": tick, "final_chunk": True, "records": records}


def star_records(tick: str) -> list[dict[str, object]]:
    titles = [
        "Boeing 737 MAX returns to service",
        "Akasa orders Boeing 737 MAX aircraft for growth",
        "FAA approves Boeing 737 MAX certification",
        "Boeing 737 MAX safety warning prompts inspection",
        "Airlines report Boeing 737 MAX delivery shortage",
        "Boeing expands 737 MAX production capacity",
        "Boeing invests in 737 MAX factory capacity",
        "737 MAX prices fall as buyers return",
    ]
    return [record(index + 2, tick, title, f"s{index}.example") for index, title in enumerate(titles)]


class AngleEnginesV4Tests(unittest.TestCase):
    def test_code_event_reuse_budget_limits_hub(self) -> None:
        t0, t1 = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine = CodeAnglesV4(max_angles_per_event=2)
        anchor = record(1, t0, "FAA restricts Boeing 737 MAX production")
        engine.process_tick(chunk(t0, [anchor]))
        output = engine.process_tick(chunk(t1, star_records(t1)))
        uses = sum(anchor["record_id"] in item["evidence_record_ids"] for item in output["discoveries"])
        self.assertLessEqual(uses, 2)
        self.assertGreater(engine.last_budget_suppressed, 0)
        state = json.loads(output["private_state"])
        self.assertEqual(state["event_reuse_cap"], 2)
        self.assertLessEqual(state["max_event_reuse"], 2)

    def test_fly_event_reuse_budget_limits_hub(self) -> None:
        t0, t1 = "2024-01-02T00:00:00Z", "2024-01-02T00:15:00Z"
        engine = FlyAnglesV4(FlyAnglesV4Config(max_angles_per_event=2))
        anchor = record(101, t0, "FAA restricts Boeing 737 MAX production")
        engine.process_tick(chunk(t0, [anchor]))
        output = engine.process_tick(chunk(t1, [
            {**item, "record_id": hashlib.sha256(f"fly-{i}".encode()).hexdigest()}
            for i, item in enumerate(star_records(t1))
        ]))
        uses = sum(anchor["record_id"] in item["evidence_record_ids"] for item in output["discoveries"])
        self.assertLessEqual(uses, 2)
        self.assertGreater(engine.last_budget_suppressed, 0)
        state = json.loads(output["private_state"])
        self.assertEqual(state["event_reuse_cap"], 2)
        self.assertLessEqual(state["max_event_reuse"], 2)


if __name__ == "__main__":
    unittest.main()
