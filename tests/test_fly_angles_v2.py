from __future__ import annotations

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from labflybain.fly_angles_v2 import FlyAnglesV2, FlyAnglesV2Config, _TOPOLOGY_PATH, _categorize, _load_edges


def _record(number: int, tick: str, title: str, source: str = "example.com") -> dict[str, object]:
    return {
        "record_id": hashlib.sha256(f"angle-{number}".encode()).hexdigest(),
        "observed_at_utc": tick,
        "source": source,
        "title": title,
        "url": f"https://{source}/{number}",
        "text": None,
    }


def _chunk(tick: str, records: list[dict[str, object]], final: bool = True) -> dict[str, object]:
    return {"final_chunk": final, "observed_at_utc": tick, "records": records, "tick_id": tick}


class FlyAnglesV2Tests(unittest.TestCase):
    def test_pinned_topology_and_tuned_defaults(self) -> None:
        fly = FlyAnglesV2()
        self.assertEqual(len(fly.topology_edges), 127)
        self.assertEqual(len({edge[0] for edge in fly.topology_edges}), 127)
        self.assertEqual(sum(edge[2] for edge in fly.topology_edges), 1177)
        self.assertEqual(FlyAnglesV2Config().signal_threshold, 0.08)

    def test_topology_rejects_wrong_post_root_even_when_count_and_sum_remain(self) -> None:
        payload = json.loads(Path(_TOPOLOGY_PATH).read_text(encoding="utf-8"))
        original = payload["edges"][0]["post_root_id"]
        payload["edges"][0]["post_root_id"] = "720575940632499757" if original == "720575940622838154" else "720575940622838154"
        with TemporaryDirectory() as directory:
            path = Path(directory) / "tampered.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                _load_edges(path)

    def test_inferred_relationship_is_watch_with_two_disjoint_events(self) -> None:
        fly = FlyAnglesV2()
        first_tick = "2024-01-01T00:00:00Z"
        second_tick = "2024-01-01T00:15:00Z"
        fly.process_tick(_chunk(first_tick, [_record(1, first_tick, "Gold prices rise", "gold.example")]))
        output = fly.process_tick(
            _chunk(second_tick, [_record(2, second_tick, "Households reduce jewelry purchases", "consumer.example")])
        )
        self.assertEqual(len(output["discoveries"]), 1)
        item = output["discoveries"][0]
        self.assertEqual(item["state"], "WATCH")
        self.assertIn(item["relationship_kind"], {"POSSIBLE_LINK", "SHARED_TREND", "CONTRAST"})
        groups = item["evidence_groups"]
        self.assertEqual({group["role"] for group in groups}, {"left", "right"})
        self.assertTrue(set(groups[0]["record_ids"]).isdisjoint(groups[1]["record_ids"]))
        self.assertEqual(groups[0]["summary"], "Households reduce jewelry purchases")
        self.assertEqual(groups[1]["summary"], "Gold prices rise")

    def test_explicit_relation_can_signal_but_volume_alone_cannot_claim_causality(self) -> None:
        fly = FlyAnglesV2()
        t0 = "2024-01-01T00:00:00Z"
        t1 = "2024-01-01T00:15:00Z"
        fly.process_tick(_chunk(t0, [_record(1, t0, "Gold prices rise", "gold.example")]))
        output = fly.process_tick(
            _chunk(t1, [_record(2, t1, "Households reduce jewelry purchases after bullion rally", "consumer.example")])
        )
        self.assertEqual(output["discoveries"][0]["state"], "SIGNAL")
        self.assertEqual(output["discoveries"][0]["relationship_kind"], "DIRECT_LINK")
        self.assertIn("explicit_relation:true", output["discoveries"][0]["signal_basis"])

        volume_only = FlyAnglesV2()
        a = "2024-01-02T00:00:00Z"
        b = "2024-01-02T00:15:00Z"
        volume_only.process_tick(_chunk(a, [_record(3, a, "Gold prices rise", "one.example")]))
        volume = volume_only.process_tick(_chunk(b, [_record(4, b, "Households reduce jewelry purchases", "two.example")]))
        self.assertEqual(volume["discoveries"][0]["state"], "WATCH")

    def test_duplicate_headlines_do_not_make_a_new_angle_and_chunking_is_causal(self) -> None:
        tick = "2024-01-03T00:00:00Z"
        duplicate = FlyAnglesV2()
        pending = duplicate.process_tick(
            _chunk(tick, [_record(5, tick, "Gold prices rise", "one.example")], final=False)
        )
        self.assertEqual(pending["discoveries"], [])
        complete = duplicate.process_tick(
            _chunk(tick, [_record(6, tick, "Gold prices rise", "two.example")], final=True)
        )
        self.assertEqual(complete["discoveries"], [])

        state = json.loads(complete["private_state"])
        self.assertLessEqual(len(complete["private_state"].encode("utf-8")), 6000)
        self.assertGreaterEqual(state["relation_count"], 0)

    def test_unrelated_cross_anchor_does_not_create_an_angle(self) -> None:
        fly = FlyAnglesV2()
        t0 = "2024-01-05T00:00:00Z"
        t1 = "2024-01-05T00:15:00Z"
        fly.process_tick(_chunk(t0, [_record(7, t0, "Intel announces layoffs", "intel.example")]))
        output = fly.process_tick(_chunk(t1, [_record(8, t1, "Intel launches a new product", "intel.example")]))
        self.assertEqual(output["discoveries"], [])

    def test_role_predicates_reject_advice_holdings_bare_data_and_bare_factory(self) -> None:
        cases = (
            ("Inflation data leaves Intel slumps", {"stock_reaction"}),
            ("Raises stock holdings in Alphabet", set()),
            ("Intel using hot water to cut natural gas use in factories", set()),
            ("Thinking about buying stock in 5 companies", set()),
        )
        for title, expected in cases:
            roles, _, _, _ = _categorize(title, "https://example.com/story")
            self.assertEqual(set(roles), expected, title)

    def test_context_chain_requires_declared_role_and_shared_fact(self) -> None:
        fly = FlyAnglesV2()
        titles = (
            "Intel chip production faces shortage",
            "Intel receives chip orders backlog",
            "Intel reports chip earnings",
        )
        output = None
        for index, title in enumerate(titles):
            tick = f"2024-01-06T00:{index * 15:02d}:00Z"
            output = fly.process_tick(_chunk(tick, [_record(20 + index, tick, title, "intel.example")]))
        assert output is not None
        self.assertTrue(any(group["role"] == "context_3" for item in output["discoveries"] for group in item["evidence_groups"]))

    def test_context_chain_can_retain_more_than_five_related_events(self) -> None:
        fly = FlyAnglesV2()
        titles = (
            "Intel chip production faces shortage",
            "Intel receives chip orders backlog",
            "Intel reports chip earnings",
            "Intel invests in chip expansion",
            "Intel launches chip accelerator model",
            "Intel launches chip server platform",
        )
        output = None
        for index, title in enumerate(titles):
            tick = f"2024-01-08T{(index * 15) // 60:02d}:{(index * 15) % 60:02d}:00Z"
            output = fly.process_tick(_chunk(tick, [_record(40 + index, tick, title, "intel.example")]))
        assert output is not None
        self.assertTrue(any(len(item["evidence_groups"]) >= 6 for item in output["discoveries"]))

    def test_near_copy_headlines_do_not_create_duplicate_core_events_but_numeric_variants_survive(self) -> None:
        fly = FlyAnglesV2()
        tick = "2024-01-09T00:00:00Z"
        first = "Intel earnings forecast trails expectations as shares plunge further behind AI race PC market hurdles"
        near_copy = "Intel earnings forecast trails expectations as share price plunges further behind AI race PC market hurdles"
        output = fly.process_tick(_chunk(tick, [_record(60, tick, first, "one.example"), _record(61, tick, near_copy, "two.example")]))
        self.assertEqual(len(fly._events), 1)
        self.assertLessEqual(len(output["discoveries"]), 1)

        numeric = FlyAnglesV2()
        first_numeric = "Intel reports 737 MAX 8 orders"
        second_numeric = "Intel reports 737 MAX 9 orders"
        numeric.process_tick(_chunk(tick, [_record(62, tick, first_numeric), _record(63, tick, second_numeric)]))
        self.assertEqual(len(numeric._events), 2)

    def test_same_issuer_different_products_do_not_form_product_regulation_angle(self) -> None:
        pairs = (
            (
                "Boeing Air Force satcom service wins regulator approval",
                "Boeing 737 MAX Kayak filter product faces regulator probe",
            ),
            (
                "Google ETF ads product wins approval",
                "Google thermometer app faces FDA probe",
            ),
        )
        for index, (first, second) in enumerate(pairs):
            fly = FlyAnglesV2()
            t0 = f"2024-01-{10 + index:02d}T00:00:00Z"
            t1 = f"2024-01-{10 + index:02d}T00:15:00Z"
            fly.process_tick(_chunk(t0, [_record(70 + index * 2, t0, first)]))
            output = fly.process_tick(_chunk(t1, [_record(71 + index * 2, t1, second)]))
            self.assertEqual(output["discoveries"], [])

    def test_inferred_context_downgrades_an_explicit_core_to_watch(self) -> None:
        fly = FlyAnglesV2()
        titles = (
            "Intel chip production faces shortage",
            "Intel receives chip orders backlog",
            "Intel reports chip earnings after shortage",
        )
        output = None
        for index, title in enumerate(titles):
            tick = f"2024-01-13T00:{index * 15:02d}:00Z"
            output = fly.process_tick(_chunk(tick, [_record(80 + index, tick, title, "intel.example")]))
        assert output is not None
        for item in output["discoveries"]:
            if len(item["evidence_groups"]) > 2:
                self.assertEqual(item["state"], "WATCH")
                self.assertEqual(item["relationship_kind"], "POSSIBLE_LINK")

    def test_time_comparison_words_and_years_do_not_bridge_unrelated_context(self) -> None:
        fly = FlyAnglesV2()
        first = "Intel earnings beat as shares plunge over 10%"
        second = "Intel investment in farm plant over 3 years"
        t0 = "2024-01-14T00:00:00Z"
        t1 = "2024-01-14T00:15:00Z"
        fly.process_tick(_chunk(t0, [_record(90, t0, first, "intel.example")]))
        output = fly.process_tick(_chunk(t1, [_record(91, t1, second, "intel.example")]))
        self.assertTrue(all(len(item["evidence_groups"]) == 2 for item in output["discoveries"]))


if __name__ == "__main__":
    unittest.main()
