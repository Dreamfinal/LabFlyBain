import hashlib
import importlib.util
from pathlib import Path
import unittest

from labflybain.fly_matrix_v1 import FlyMatrixV1, FlyMatrixV1Config


def _rid(number: int) -> str:
    return hashlib.sha256(f"matrix-test-{number}".encode()).hexdigest()


def _record(number: int, title: str, stamp: str) -> dict:
    return {
        "record_id": _rid(number),
        "observed_at_utc": stamp,
        "source": f"source-{number}.example",
        "title": title,
        "url": f"https://source-{number}.example/story/{number}",
        "text": None,
    }


def _chunk(stamp: str, records: list[dict], final: bool = True) -> dict:
    return {"final_chunk": final, "observed_at_utc": stamp, "records": records, "tick_id": stamp}


def _matrix() -> dict:
    return {
        "version": 1,
        "lenses": [
            {
                "lens_id": "alpha-beta",
                "row": "alpha",
                "column": "beta",
                "relationship_kind": "POSSIBLE_LINK",
                "writer_question": "How does alpha affect beta?",
                "fact_patterns": [
                    {"role": "alpha_fact", "pattern": r"alpha event"},
                    {"role": "beta_fact", "pattern": r"beta event"},
                ],
            }
        ],
    }


class FlyMatrixV1Tests(unittest.TestCase):
    def test_v5_semantic_fields_roundtrip_and_old_fixture_fallback(self):
        matrix = _matrix()
        matrix["lenses"][0].update({
            "relationship_hypothesis": "Production limits could shift airline sourcing.",
            "affected_parties": ["airlines", "suppliers"],
            "why_newsworthy": "The supply constraint may alter delivery choices for airlines.",
        })
        fly = FlyMatrixV1(matrix)
        t0, t1 = "2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z"
        first = _record(35, "Alpha event", t0)
        second = _record(36, "Beta event", t1)
        fly.process_tick(_chunk(t0, [first]))
        item = fly.process_tick(_chunk(t1, [second]))["discoveries"][0]
        self.assertEqual(item["relation"], "Production limits could shift airline sourcing.")
        self.assertEqual(item["entities"], ["airlines", "suppliers"])
        self.assertEqual(item["why_newsworthy"], "The supply constraint may alter delivery choices for airlines.")
        self.assertIn("Production limits could shift airline sourcing.", item["angle"])

        fallback = FlyMatrixV1(_matrix())
        fallback.process_tick(_chunk(t0, [_record(37, "Alpha event", t0)]))
        old_item = fallback.process_tick(_chunk(t1, [_record(38, "Beta event", t1)]))["discoveries"][0]
        self.assertEqual(old_item["entities"], ["alpha", "beta"])

    def test_three_fact_families_wait_for_last_support_and_emit_all_groups(self):
        matrix = _matrix()
        matrix["lenses"][0]["fact_patterns"] = [
            {"role": "alpha_fact", "pattern": r"alpha event"},
            {"role": "beta_fact", "pattern": r"beta event"},
            {"role": "gamma_fact", "pattern": r"gamma event"},
        ]
        fly = FlyMatrixV1(matrix)
        t0, t1, t2 = "2026-01-01T00:00:00Z", "2026-01-01T00:01:00Z", "2026-01-01T00:02:00Z"
        self.assertEqual(fly.process_tick(_chunk(t0, [_record(50, "Alpha event", t0)]))["discoveries"], [])
        self.assertEqual(fly.process_tick(_chunk(t1, [_record(51, "Beta event", t1)]))["discoveries"], [])
        output = fly.process_tick(_chunk(t2, [_record(52, "Gamma event", t2)]))
        self.assertEqual(len(output["discoveries"]), 1)
        item = output["discoveries"][0]
        self.assertEqual(len(item["evidence_groups"]), 3)
        self.assertEqual(len(item["evidence_record_ids"]), 3)
        self.assertEqual([group["role"] for group in item["evidence_groups"]], ["alpha_fact", "beta_fact", "gamma_fact"])

    def test_two_lens_output_passes_shared_arena_validator(self):
        matrix = _matrix()
        matrix["lenses"].append({
            "lens_id": "gamma-delta",
            "row": "gamma",
            "column": "delta",
            "relationship_kind": "POSSIBLE_LINK",
            "writer_question": "How does gamma affect delta?",
            "fact_patterns": [
                {"role": "gamma_fact", "pattern": r"gamma event"},
                {"role": "delta_fact", "pattern": r"delta event"},
            ],
        })
        fly = FlyMatrixV1(matrix)
        stamp = "2026-01-01T00:00:00Z"
        records = [
            _record(40, "Alpha event", stamp), _record(41, "Beta event", stamp),
            _record(42, "Gamma event", stamp), _record(43, "Delta event", stamp),
        ]
        output = fly.process_tick(_chunk(stamp, records))
        arena_path = Path(__file__).resolve().parents[1] / "experiments" / "LAB-001-market-loom" / "angle_arena_v2.py"
        spec = importlib.util.spec_from_file_location("angle_arena_v2_matrix_test", arena_path)
        arena = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(arena)
        payload = _chunk(stamp, records)
        arena.validate(output, payload, {}, {})
        cards = output["discoveries"]
        self.assertGreaterEqual(len(cards), 2)
        self.assertEqual(cards, sorted(cards, key=lambda item: (-item["confidence"], item["discovery_id"])))

    def test_missing_family_waits_and_then_emits_with_exact_disjoint_evidence(self):
        fly = FlyMatrixV1(_matrix())
        first = _record(1, "Alpha event", "2026-01-01T00:00:00Z")
        self.assertEqual(fly.process_tick(_chunk(first["observed_at_utc"], [first]))["discoveries"], [])
        second = _record(2, "Beta event", "2026-01-01T00:01:00Z")
        result = fly.process_tick(_chunk(second["observed_at_utc"], [second]))
        self.assertEqual(len(result["discoveries"]), 1)
        item = result["discoveries"][0]
        self.assertEqual(item["state"], "WATCH")
        self.assertEqual(item["evidence_record_ids"], [first["record_id"], second["record_id"]])
        self.assertEqual([g["summary"] for g in item["evidence_groups"]], [first["title"], second["title"]])

    def test_same_headline_cannot_fill_two_fact_families(self):
        matrix = _matrix()
        matrix["lenses"][0]["fact_patterns"] = [
            {"role": "first", "pattern": r"same event"},
            {"role": "second", "pattern": r"same event"},
        ]
        fly = FlyMatrixV1(matrix)
        record = _record(3, "Same event", "2026-01-01T00:00:00Z")
        self.assertEqual(fly.process_tick(_chunk(record["observed_at_utc"], [record]))["discoveries"], [])

    def test_optional_exclude_pattern_blocks_compound_headline_duplication(self):
        matrix = _matrix()
        matrix["lenses"][0]["fact_patterns"] = [
            {"role": "first", "pattern": r"alpha event", "exclude_pattern": r"beta event", "event_family_id": "a"},
            {"role": "second", "pattern": r"beta event", "exclude_pattern": r"alpha event", "event_family_id": "b"},
        ]
        fly = FlyMatrixV1(matrix)
        record = _record(30, "Alpha event and beta event", "2026-01-01T00:00:00Z")
        self.assertEqual(fly.process_tick(_chunk(record["observed_at_utc"], [record]))["discoveries"], [])

    def test_future_record_is_rejected_before_matching(self):
        fly = FlyMatrixV1(_matrix())
        future = _record(4, "Alpha event", "2026-01-01T00:02:00Z")
        with self.assertRaisesRegex(ValueError, "future_record"):
            fly.process_tick(_chunk("2026-01-01T00:01:00Z", [future]))

    def test_lens_id_and_first_stamp_are_stable_on_support_update(self):
        fly = FlyMatrixV1(_matrix())
        first = _record(5, "Alpha event", "2026-01-01T00:00:00Z")
        second = _record(6, "Beta event", "2026-01-01T00:01:00Z")
        initial = fly.process_tick(_chunk(first["observed_at_utc"], [first]))
        self.assertEqual(initial["discoveries"], [])
        initial = fly.process_tick(_chunk(second["observed_at_utc"], [second]))["discoveries"][0]
        third = _record(7, "Beta event revised", "2026-01-01T00:02:00Z")
        updated = fly.process_tick(_chunk(third["observed_at_utc"], [third]))["discoveries"][0]
        self.assertEqual(updated["discovery_id"], initial["discovery_id"])
        self.assertEqual(updated["first_detected_at_utc"], initial["first_detected_at_utc"])

    def test_zero_circuit_gain_suppresses_candidate(self):
        fly = FlyMatrixV1(_matrix(), FlyMatrixV1Config(global_excitatory_gain=0.0))
        records = [_record(8, "Alpha event", "2026-01-01T00:00:00Z"), _record(9, "Beta event", "2026-01-01T00:01:00Z")]
        self.assertEqual(fly.process_tick(_chunk(records[0]["observed_at_utc"], [records[0]]))["discoveries"], [])
        self.assertEqual(fly.process_tick(_chunk(records[1]["observed_at_utc"], [records[1]]))["discoveries"], [])
        self.assertEqual(fly.last_circuit_scores["alpha-beta"], 0.0)

    def test_frozen_topology_shape(self):
        fly = FlyMatrixV1(_matrix())
        self.assertEqual(len(fly.topology_edges), 127)
        self.assertEqual(sum(edge[2] for edge in fly.topology_edges), 1177)


if __name__ == "__main__":
    unittest.main()
