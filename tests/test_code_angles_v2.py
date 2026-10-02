import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, FormatChecker

from labflybain.code_angles_v2 import CodeAnglesV2


def record(number, stamp, title, source="one.example", url=None):
    return {
        "record_id": f"{number:064x}",
        "observed_at_utc": stamp,
        "source": source,
        "title": title,
        "url": url or f"https://{source}/story",
        "text": None,
    }


def chunk(stamp, records=(), final=True):
    return {"tick_id": stamp, "observed_at_utc": stamp, "final_chunk": final, "records": list(records)}


class CodeAnglesV2Tests(unittest.TestCase):
    def test_title_grounded_direct_link_has_two_disjoint_groups(self):
        engine = CodeAnglesV2()
        first = "2024-01-01T00:00:00Z"
        second = "2024-01-01T00:15:00Z"
        self.assertEqual(engine.process_tick(chunk(first, [record(1, first, "Intel reports revenue growth and raises outlook")]))["discoveries"], [])
        output = engine.process_tick(chunk(second, [record(2, second, "Intel upbeat forecast drives shares higher", "two.example")]))
        self.assertEqual(len(output["discoveries"]), 1)
        item = output["discoveries"][0]
        self.assertEqual(item["relationship_kind"], "DIRECT_LINK")
        self.assertIn("ผลประกอบการ", item["angle"])
        self.assertEqual(item["evidence_record_ids"], [f"{1:064x}", f"{2:064x}"])
        groups = item["evidence_groups"]
        self.assertEqual([group["role"] for group in groups], ["left", "right"])
        self.assertTrue(set(groups[0]["record_ids"]).isdisjoint(groups[1]["record_ids"]))
        self.assertEqual(groups[0]["summary"], "Intel reports revenue growth and raises outlook")
        self.assertEqual(groups[1]["summary"], "Intel upbeat forecast drives shares higher")
        self.assertGreaterEqual(len(item["writer_question"]), 10)
        self.assertIn("ไม่สรุปเหตุผลเชิงสาเหตุ", item["signal_basis"])

    def test_after_without_both_roles_stays_possible_link(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports revenue growth")]))
        item = engine.process_tick(chunk(b, [record(2, b, "Intel shares rise after upbeat forecast", "two.example")]))["discoveries"][0]
        self.assertEqual(item["relationship_kind"], "POSSIBLE_LINK")
        self.assertEqual(item["state"], "WATCH")

    def test_generic_mentions_without_behavior_change_do_not_form_angles(self):
        cases = [
            ("Intel launches an app", "Users discuss the app"),
            ("Intel reports a factory", "Intel shares rise"),
            ("Investors raise stock holdings in Intel", "Intel launches an app"),
            ("People think about buying stocks in Intel and Boeing", "Intel launches an app"),
        ]
        for number, (left_title, right_title) in enumerate(cases, start=1):
            engine = CodeAnglesV2()
            a = f"2024-01-01T{number:02d}:00:00Z"
            b = f"2024-01-01T{number:02d}:15:00Z"
            engine.process_tick(chunk(a, [record(number * 2 - 1, a, left_title)]))
            output = engine.process_tick(chunk(b, [record(number * 2, b, right_title, "two.example")]))
            self.assertEqual(output["discoveries"], [], (left_title, right_title))

    def test_market_earnings_and_product_roles_require_subjects(self):
        cases = [
            ("Intel revenues are down", "Intel shares rise"),
            ("Boeing aircraft search results", "Boeing shares rise"),
            ("Intel updates stock investor advice", "Intel shares rise"),
        ]
        for number, (left_title, right_title) in enumerate(cases, start=1):
            engine = CodeAnglesV2()
            a = f"2024-01-05T{number:02d}:00:00Z"
            b = f"2024-01-05T{number:02d}:15:00Z"
            engine.process_tick(chunk(a, [record(number * 2 - 1, a, left_title)]))
            output = engine.process_tick(chunk(b, [record(number * 2, b, right_title, "two.example")]))
            self.assertEqual(output["discoveries"], [], (left_title, right_title))

    def test_market_direction_synonyms_share_one_semantic_identity(self):
        engine = CodeAnglesV2()
        a = "2024-01-06T00:00:00Z"
        b = "2024-01-06T00:15:00Z"
        c = "2024-01-06T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports revenue growth")]))
        first = engine.process_tick(chunk(b, [record(2, b, "Intel shares fall", "two.example")]))
        self.assertEqual(len(first["discoveries"]), 1)
        update = engine.process_tick(chunk(c, [record(3, c, "Intel stock prices drop", "three.example")]))
        self.assertEqual(update["discoveries"], [])

    def test_duplicate_title_cannot_form_new_angle_and_first_date_is_delivery_date(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        c = "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Gold prices rise as households buy jewelry", "one.example")]))
        self.assertEqual(engine.process_tick(chunk(b, [record(2, b, "Gold prices rise as households buy jewelry!", "two.example")]))["discoveries"], [])
        output = engine.process_tick(chunk(c, [record(3, c, "Housewives increase gold purchases as prices climb", "three.example")]))
        self.assertEqual(len(output["discoveries"]), 1)
        item = output["discoveries"][0]
        self.assertEqual(item["first_detected_at_utc"], c)
        self.assertEqual(item["relationship_kind"], "POSSIBLE_LINK")
        self.assertEqual(item["state"], "WATCH")
        self.assertEqual(len(item["evidence_record_ids"]), 2)
        self.assertEqual(set(item["evidence_record_ids"]), {f"{1:064x}", f"{3:064x}"})

    def test_nonfinal_chunk_buffers_without_emitting(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        self.assertEqual(engine.process_tick(chunk(a, [record(1, a, "Walmart reports strong retail sales")], False))["discoveries"], [])
        self.assertEqual(engine.process_tick(chunk(a, [record(2, a, "Walmart sales growth drives shares higher")]))["discoveries"][0]["relationship_kind"], "DIRECT_LINK")
        self.assertEqual(engine.process_tick(chunk(b))["discoveries"], [])

    def test_contrast_is_explicit_for_opposing_earnings_and_market_titles(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Boeing reports strong earnings and growth")]))
        item = engine.process_tick(chunk(b, [record(2, b, "Boeing shares fall despite results", "two.example")]))["discoveries"][0]
        self.assertEqual(item["relationship_kind"], "CONTRAST")
        self.assertEqual(item["state"], "WATCH")

    def test_payload_and_output_caps(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        records = [record(n, a, f"Intel reports revenue growth for product {n}", f"source{n}.example") for n in range(1, 50)]
        output = engine.process_tick(chunk(a, records))
        self.assertLessEqual(len(output["discoveries"]), 128)
        self.assertLessEqual(len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")), 256000)

    def test_unrelated_anchors_do_not_create_arbitrary_pair(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports revenue growth")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Gold prices rise", "two.example")]))
        self.assertEqual(output["discoveries"], [])

    def test_near_copy_with_same_role_identity_does_not_emit_same_angle_update(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        c = "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports chip revenue growth")]))
        first = engine.process_tick(chunk(b, [record(2, b, "Intel chip shares rise", "two.example")]))
        self.assertEqual(len(first["discoveries"]), 1)
        # Different wording/source, but the same title-grounded role/fact
        # identity. It must not become a new evidence update.
        update = engine.process_tick(chunk(c, [record(3, c, "Intel chip stock prices rise", "three.example")]))
        self.assertEqual(update["discoveries"], [])

    def test_same_issuer_different_product_does_not_become_context(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        c = "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports chip revenue growth")]))
        base = engine.process_tick(chunk(b, [record(2, b, "Intel chip shares rise", "two.example")]))
        self.assertEqual(len(base["discoveries"]), 1)
        # Same issuer and an otherwise compatible event class, but the
        # concrete cloud subject is not the chip pivot.
        output = engine.process_tick(chunk(c, [record(3, c, "Intel cloud factory investment expands", "three.example")]))
        self.assertEqual(output["discoveries"], [])

    def test_product_relationship_requires_shared_concrete_title_topic(self):
        cases = [
            ("Google launches an app", "Google users adopt the app"),
            ("Boeing launches a service", "Boeing customers use a different aircraft"),
        ]
        for number, (left_title, right_title) in enumerate(cases, start=1):
            engine = CodeAnglesV2()
            a = f"2024-01-03T{number:02d}:00:00Z"
            b = f"2024-01-03T{number:02d}:15:00Z"
            engine.process_tick(chunk(a, [record(number * 2 - 1, a, left_title)]))
            output = engine.process_tick(chunk(b, [record(number * 2, b, right_title, "two.example")]))
            self.assertEqual(output["discoveries"], [], (left_title, right_title))

        engine = CodeAnglesV2()
        a = "2024-01-03T03:00:00Z"
        b = "2024-01-03T03:15:00Z"
        engine.process_tick(chunk(a, [record(9, a, "Google launches Atlas browser")]))
        output = engine.process_tick(chunk(b, [record(10, b, "Google users adopt Atlas browser", "two.example")]))
        self.assertEqual(len(output["discoveries"]), 1)
        self.assertEqual(output["discoveries"][0]["relationship_kind"], "POSSIBLE_LINK")

    def test_inferred_context_keeps_explicit_core_angle_watch(self):
        engine = CodeAnglesV2()
        a = "2024-01-04T00:00:00Z"
        b = "2024-01-04T00:15:00Z"
        c = "2024-01-04T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel Falcon X1 chip reports revenue growth")]))
        engine.process_tick(chunk(b, [record(2, b, "Intel Falcon X1 chip revenue drives shares higher", "two.example")]))
        output = engine.process_tick(chunk(c, [record(3, c, "Intel Falcon X1 chip faces supply delays", "three.example")]))
        base_ids = {f"{1:064x}", f"{2:064x}"}
        items = [item for item in output["discoveries"] if base_ids.issubset(item["evidence_record_ids"])]
        self.assertTrue(items)
        item = items[0]
        self.assertEqual(item["relationship_kind"], "DIRECT_LINK")
        self.assertEqual(item["state"], "WATCH")
        self.assertGreaterEqual(len(item["evidence_groups"]), 3)

    def test_multi_event_pivot_adds_one_group_per_distinct_related_role(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        c = "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Gold prices fall sharply")]))
        engine.process_tick(chunk(b, [record(2, b, "Housewives buy more gold jewelry", "two.example")]))
        output = engine.process_tick(chunk(c, [record(3, c, "Retailers report higher gold jewelry sales", "three.example")]))
        self.assertTrue(output["discoveries"])
        item = output["discoveries"][0]
        self.assertGreaterEqual(len(item["evidence_groups"]), 2)
        self.assertLessEqual(len(item["evidence_groups"]), len(item["evidence_record_ids"]))
        roles = [group["role"] for group in item["evidence_groups"]]
        self.assertEqual(len(roles), len(set(roles)))
        self.assertIn(f"{3:064x}", item["evidence_record_ids"])
        self.assertEqual(len(item["evidence_record_ids"]), len(set(item["evidence_record_ids"])))
        schema_path = Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_output_schema_v2.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(output)

    def test_six_plus_coherent_event_roles_are_not_fixed_to_five_groups(self):
        engine = CodeAnglesV2()
        stamp = [f"2024-01-01T{minute // 60:02d}:{minute % 60:02d}:00Z" for minute in range(0, 135, 15)]
        titles = [
            "Intel Falcon X1 reports chip revenue growth",
            "Intel Falcon X1 chip shares rise",
            "Intel Falcon X1 faces chip supply delays",
            "Intel Falcon X1 customers increase chip orders",
            "Intel Falcon X1 expands chip factory investment",
            "Intel launches the Falcon X1 chip",
            "Intel Falcon X1 competes with rivals in chips",
            "Intel Falcon X1 chip antitrust investigation",
            "Intel Falcon X1 chip division announces layoffs",
        ]
        for number, (when, title) in enumerate(zip(stamp, titles), start=1):
            output = engine.process_tick(chunk(when, [record(number, when, title, f"source{number}.example")]))
        candidates = [item for item in output["discoveries"] if len(item["evidence_groups"]) >= 6]
        self.assertTrue(candidates)
        item = candidates[0]
        roles = [group["role"] for group in item["evidence_groups"]]
        self.assertEqual(len(roles), len(set(roles)))
        all_group_ids = [record_id for group in item["evidence_groups"] for record_id in group["record_ids"]]
        self.assertEqual(set(all_group_ids), set(item["evidence_record_ids"]))
        self.assertEqual(item["evidence_record_ids"], sorted(item["evidence_record_ids"], key=lambda value: int(value, 16)))
        self.assertEqual(len(all_group_ids), len(set(all_group_ids)))

    def test_generic_same_issuer_chip_events_do_not_fill_named_product_context(self):
        engine = CodeAnglesV2()
        stamp = [f"2024-01-02T{minute // 60:02d}:{minute % 60:02d}:00Z" for minute in range(0, 150, 15)]
        titles = [
            "Intel Falcon X1 reports chip revenue growth",
            "Intel Falcon X1 chip shares rise",
            "Intel chip supply delays worsen",
            "Intel chip customers increase orders",
            "Intel chip factory investment expands",
            "Intel launches a different chip",
            "Intel chips face rival competition",
            "Intel chip privacy investigation grows",
            "Intel chip division announces layoffs",
            "Intel chip demand declines",
        ]
        base_output = None
        for number, (when, title) in enumerate(zip(stamp, titles), start=1):
            current = engine.process_tick(chunk(when, [record(number, when, title, f"generic{number}.example")]))
            if number == 2:
                base_output = current
        base_id = f"{1:064x}"
        peer_id = f"{2:064x}"
        base_items = [
            item for item in (base_output or {}).get("discoveries", [])
            if base_id in item["evidence_record_ids"] and peer_id in item["evidence_record_ids"]
        ]
        self.assertTrue(base_items)
        self.assertTrue(all(len(item["evidence_groups"]) == 2 for item in base_items))

    def test_cap_omission_does_not_mark_omitted_candidates_delivered(self):
        engine = CodeAnglesV2()
        stamp = "2024-01-01T00:00:00Z"
        records = []
        for number in range(129):
            ticker = "$" + chr(65 + number // 26) + chr(65 + number % 26)
            records.extend([
                record(number * 2 + 1, stamp, f"{ticker} revenue growth"),
                record(number * 2 + 2, stamp, f"{ticker} shares rise"),
            ])
        output = engine.process_tick(chunk(stamp, records))
        self.assertLessEqual(len(output["discoveries"]), 128)
        self.assertLess(len(output["discoveries"]), 129)
        self.assertGreaterEqual(engine.last_omitted_count, 1)
        self.assertEqual(len(engine._emitted), len(output["discoveries"]))

    def test_synthetic_output_matches_exact_v2_schema(self):
        engine = CodeAnglesV2()
        a = "2024-01-01T00:00:00Z"
        b = "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports revenue growth")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Intel upbeat forecast drives shares higher", "two.example")]))
        schema_path = Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_output_schema_v2.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(output)


if __name__ == "__main__":
    unittest.main()
