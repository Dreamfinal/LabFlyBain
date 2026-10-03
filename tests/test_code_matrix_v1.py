import json
import importlib.util
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from labflybain.code_matrix_v1 import CodeMatrixV1


def record(number, stamp, title, source="source.example"):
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


def matrix():
    return {
        "version": 1,
        "lenses": [{
            "lens_id": "boeing-supply",
            "row": "boeing",
            "column": "supply",
            "relationship_kind": "POSSIBLE_LINK",
            "writer_question": "Does the production restriction change airline delivery plans?",
            "fact_patterns": [
                {"role": "fact_1", "pattern": r"boeing.*production"},
                {"role": "fact_2", "pattern": r"airline.*(?:orders|delivery|wait)"},
            ],
        }],
    }


def matrix_two_lenses():
    config = matrix()
    # Put the higher-evidence lens first to prove runtime ordering is based on
    # rendered confidence rather than matrix declaration order.
    second = {
        "lens_id": "intel-market",
        "row": "intel",
        "column": "market",
        "relationship_kind": "POSSIBLE_LINK",
        "writer_question": "Does the revenue outlook explain the share movement?",
        "fact_patterns": [
            {"role": "fact_1", "pattern": r"intel.*revenue"},
            {"role": "fact_2", "pattern": r"intel.*shares"},
        ],
    }
    return {"version": 2, "lenses": [second, config["lenses"][0]]}


class CodeMatrixV1Tests(unittest.TestCase):
    def test_future_record_is_rejected(self):
        engine = CodeMatrixV1(matrix())
        stamp = "2024-01-01T00:00:00Z"
        with self.assertRaisesRegex(ValueError, "future_record"):
            engine.process_tick(chunk(stamp, [record(1, "2024-01-01T00:01:00Z", "Boeing production is restricted")]))

    def test_nonfinal_chunk_buffers_and_missing_family_has_no_edge(self):
        engine = CodeMatrixV1(matrix())
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        self.assertEqual(engine.process_tick(chunk(a, [record(1, a, "Boeing production is restricted")], False))["discoveries"], [])
        self.assertEqual(engine.process_tick(chunk(a, [record(2, a, "Boeing factory production is restricted")]))["discoveries"], [])
        self.assertEqual(engine.process_tick(chunk(b, [record(3, b, "Intel shares rise")]))["discoveries"], [])

    def test_duplicate_headline_does_not_supply_two_facts(self):
        engine = CodeMatrixV1(matrix())
        stamp = "2024-01-01T00:00:00Z"
        output = engine.process_tick(chunk(stamp, [
            record(1, stamp, "Boeing production is restricted", "one.example"),
            record(2, stamp, "Boeing production is restricted", "two.example"),
            record(3, stamp, "Airlines wait for Boeing delivery", "three.example"),
        ]))
        self.assertEqual(len(output["discoveries"]), 1)
        item = output["discoveries"][0]
        self.assertEqual(len(item["evidence_groups"]), 2)
        self.assertEqual(len(item["evidence_groups"][0]["record_ids"]), 1)

    def test_exclude_pattern_blocks_one_compound_headline_from_faking_both_families(self):
        config = matrix()
        config["lenses"][0]["fact_patterns"][0]["exclude_pattern"] = r"airlines.*delivery"
        config["lenses"][0]["fact_patterns"][0]["event_family_id"] = "supply-restriction"
        engine = CodeMatrixV1(config)
        stamp = "2024-01-01T00:00:00Z"
        ambiguous = "Boeing production is restricted while airlines wait for Boeing delivery"
        output = engine.process_tick(chunk(stamp, [record(1, stamp, ambiguous)]))
        self.assertEqual(output["discoveries"], [])

    def test_copied_source_after_emission_has_no_extra_emission(self):
        engine = CodeMatrixV1(matrix())
        a, b = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Boeing production is restricted")]))
        first = engine.process_tick(chunk(b, [record(2, b, "Airlines wait for Boeing delivery")]))
        self.assertEqual(len(first["discoveries"]), 1)
        copied = engine.process_tick(chunk("2024-01-01T00:30:00Z", [record(3, "2024-01-01T00:30:00Z", "Airlines wait for Boeing delivery", "copy.example")]))
        self.assertEqual(copied["discoveries"], [])

    def test_first_stamp_and_lens_id_are_stable_on_evidence_update(self):
        engine = CodeMatrixV1(matrix())
        a, b, c = "2024-01-01T00:00:00Z", "2024-01-01T00:15:00Z", "2024-01-01T00:30:00Z"
        engine.process_tick(chunk(a, [record(1, a, "Boeing production is restricted")]))
        first = engine.process_tick(chunk(b, [record(2, b, "Airlines wait for Boeing delivery")]))["discoveries"][0]
        update = engine.process_tick(chunk(c, [record(3, c, "Boeing production remains restricted")]))["discoveries"][0]
        self.assertEqual(update["discovery_id"], first["discovery_id"])
        self.assertEqual(update["first_detected_at_utc"], first["first_detected_at_utc"])
        self.assertGreater(len(update["evidence_record_ids"]), len(first["evidence_record_ids"]))

    def test_output_matches_v2_schema_and_diagnostics_are_explicit(self):
        engine = CodeMatrixV1(matrix())
        stamp = "2024-01-01T00:00:00Z"
        output = engine.process_tick(chunk(stamp, [record(1, stamp, "Boeing production is restricted"), record(2, stamp, "Airlines wait for Boeing delivery")]))
        schema_path = Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_output_schema_v2.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema, format_checker=FormatChecker()).validate(output)
        self.assertIn("matched_lenses", engine.last_diagnostics)
        self.assertLessEqual(len(output["private_state"].encode("utf-8")), 6000)
        self.assertLessEqual(len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")), 256000)

    def test_two_lens_output_uses_shared_validator_and_confidence_order(self):
        engine = CodeMatrixV1(matrix_two_lenses())
        stamp = "2024-01-01T00:00:00Z"
        rows = [
            record(1, stamp, "Boeing production is restricted"),
            record(2, stamp, "Airlines wait for Boeing delivery"),
            record(3, stamp, "Intel revenue outlook improves"),
            record(4, stamp, "Intel shares fall"),
            record(5, stamp, "Intel reports revenue growth", "two.example"),
        ]
        output = engine.process_tick(chunk(stamp, rows))
        self.assertEqual(len(output["discoveries"]), 2)
        self.assertGreater(output["discoveries"][0]["confidence"], output["discoveries"][1]["confidence"])
        self.assertEqual(output["discoveries"], sorted(output["discoveries"], key=lambda item: (-item["confidence"], item["discovery_id"])) )
        spec = importlib.util.spec_from_file_location("angle_arena_for_matrix_test", Path(__file__).parents[1] / "experiments" / "LAB-001-market-loom" / "angle_arena_v2.py")
        arena = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(arena)
        arena.validate(output, {"observed_at_utc": stamp, "final_chunk": True, "records": rows}, {}, {})

    def test_curated_semantic_fields_roundtrip_exactly(self):
        config = matrix()
        lens = config["lenses"][0]
        lens["relationship_hypothesis"] = "Curated hypothesis: production limits may alter delivery choices; causality remains unverified."
        lens["affected_parties"] = "airlines and fleet planners"
        lens["why_newsworthy"] = "Curated rationale: delivery decisions and fleet alternatives may affect operating plans."
        engine = CodeMatrixV1(config)
        stamp = "2024-01-01T00:00:00Z"
        output = engine.process_tick(chunk(stamp, [record(1, stamp, "Boeing production is restricted"), record(2, stamp, "Airlines wait for Boeing delivery")]))
        item = output["discoveries"][0]
        self.assertEqual(item["relation"], lens["relationship_hypothesis"])
        self.assertEqual(item["why_newsworthy"], lens["why_newsworthy"])
        self.assertIn(lens["affected_parties"], item["entities"])


if __name__ == "__main__":
    unittest.main()
