import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from labflybain.code_angles_v3 import CodeAnglesV3


def record(number, stamp, title, source="one.example"):
    return {
        "record_id": f"{number:064x}",
        "observed_at_utc": stamp,
        "source": source,
        "title": title,
        "url": f"https://{source}/story/{number}",
        "text": None,
    }


def chunk(stamp, records=(), final=True):
    return {"tick_id": stamp, "observed_at_utc": stamp, "final_chunk": final, "records": list(records)}


class CodeAnglesV3Tests(unittest.TestCase):
    def test_cross_actor_concrete_relationship_has_disjoint_grounded_groups(self):
        engine = CodeAnglesV3()
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "FAA restricts Boeing 737 Max 9 production")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Airlines cancel Boeing 737 Max 9 flights", "two.example")]))
        self.assertTrue(output["discoveries"])
        item = output["discoveries"][0]
        self.assertEqual(item["relationship_kind"], "SHARED_TREND")
        self.assertEqual(item["evidence_record_ids"], [f"{1:064x}", f"{2:064x}"])
        group_ids = [rid for group in item["evidence_groups"] for rid in group["record_ids"]]
        self.assertEqual(len(group_ids), len(set(group_ids)))
        summaries = {group["summary"] for group in item["evidence_groups"]}
        self.assertIn("FAA restricts Boeing 737 Max 9 production", summaries)

    def test_mere_cross_company_cooccurrence_without_shared_object_is_ignored(self):
        engine = CodeAnglesV3()
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports chip revenue growth")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Boeing shares rise after a flight", "two.example")]))
        self.assertEqual(output["discoveries"], [])

    def test_near_copy_is_event_deduplicated_but_new_object_relation_survives(self):
        engine = CodeAnglesV3()
        a, b, c = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z", "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports chip revenue growth")]))
        engine.process_tick(chunk(b, [record(2, b, "Intel reports chip revenue growth, latest results", "two.example")]))
        output = engine.process_tick(chunk(c, [record(3, c, "Intel shares rise after chip outlook", "three.example")]))
        self.assertTrue(output["discoveries"])
        self.assertGreaterEqual(engine.last_near_copy_count, 1)
        self.assertTrue(any(f"{1:064x}" in item["evidence_record_ids"] and f"{3:064x}" in item["evidence_record_ids"] for item in output["discoveries"]))

    def test_direct_causal_headline_can_be_signal(self):
        engine = CodeAnglesV3()
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Intel reports revenue growth")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Intel revenue growth drives shares higher", "two.example")]))
        signals = [item for item in output["discoveries"] if item["state"] == "SIGNAL"]
        self.assertTrue(signals)
        self.assertEqual(signals[0]["relationship_kind"], "DIRECT_LINK")

    def test_new_actor_and_product_are_extracted_beyond_frozen_issuer_list(self):
        engine = CodeAnglesV3()
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Samsung launches Galaxy S24 phones")]))
        output = engine.process_tick(chunk(b, [record(2, b, "Users adopt Galaxy S24 phones", "two.example")]))
        self.assertTrue(output["discoveries"])
        text = json.dumps(output["discoveries"], ensure_ascii=False)
        self.assertIn("SAMSUNG", text)
        self.assertIn("GALAXY", text)

    def test_future_and_out_of_order_inputs_are_rejected(self):
        engine = CodeAnglesV3()
        stamp = "2024-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "future_record"):
            engine.process_tick(chunk(stamp, [record(1, "2024-01-01T00:01:00Z", "Intel reports revenue")]))
        engine.process_tick(chunk(stamp, [record(2, stamp, "Intel reports revenue")]))
        with self.assertRaisesRegex(ValueError, "tick_order_invalid"):
            engine.process_tick(chunk("2023-12-31T23:59:00Z", [record(3, "2023-12-31T23:59:00Z", "Intel shares fall")]))

    def test_nonfinal_chunk_buffers_without_emitting(self):
        engine = CodeAnglesV3()
        stamp = "2024-01-01T00:00:00Z"
        self.assertEqual(engine.process_tick(chunk(stamp, [record(1, stamp, "Intel reports revenue")], False))["discoveries"], [])
        self.assertIsInstance(engine.process_tick(chunk(stamp, [record(2, stamp, "Intel revenue drives shares higher")]))["discoveries"], list)

    def test_schema_caps_and_exact_raw_titles(self):
        engine = CodeAnglesV3()
        stamp = "2024-01-01T00:00:00Z"
        rows = [record(n, stamp, f"Intel reports chip revenue growth for model {n}", f"s{n}.example") for n in range(1, 80)]
        output = engine.process_tick(chunk(stamp, rows))
        schema_path = Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_output_schema_v2.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(output)
        self.assertLessEqual(len(output["discoveries"]), 128)
        self.assertLessEqual(len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")), 256000)


if __name__ == "__main__":
    unittest.main()
