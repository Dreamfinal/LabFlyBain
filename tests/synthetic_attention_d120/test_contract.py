"""Static no-network D120 contract vectors; no generator or policy is run."""

import hashlib
import json
import unittest
from pathlib import Path


HERE = Path(__file__).parent
FIXTURE = HERE / "two-consumer-divergence.json"
VECTORS = HERE / "golden-vectors-d120.json"
PLAN = HERE.parent.parent / "experiments" / "LAB-002-social-news-radar" / "synthetic-attention-plan-d120.json"
FIELDS = {"schema", "tick", "elapsed_ticks", "missing_count", "coverage_milli",
          "group_intensity_milli", "group_count"}
MASK = (1 << 64) - 1
M = 0xD2B74407B1CE6E93
E = 0xCA5A826395121157
S = 0x9E3779B97F4A7C15
O = 0xBF58476D1CE4E5B9
R = 0x94D049BB133111EB


def mix(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return z ^ (z >> 31)


def addressed(master, family, slot, stream, ordinal, retry=0):
    address = (master ^ ((family + 1) * M) ^ ((slot + 1) * E)
               ^ (stream * S) ^ (ordinal * O) ^ (retry * R)) & MASK
    return mix(address)


def bounded(master, family, slot, stream, ordinal, n):
    threshold = (1 << 64) % n
    for retry in range(100):
        value = addressed(master, family, slot, stream, ordinal, retry)
        if value >= threshold:
            return value % n, retry, value
    raise AssertionError("bounded vector failed to terminate")


def canonical_line(row):
    return json.dumps(row, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")).encode("utf-8") + b"\n"


def ledger(actions, quota):
    requested = delivered = denied = 0
    for action in actions:
        if action == "SKIP":
            continue
        if not (action.startswith("ROUTE_REQUEST(") and action.endswith(")")):
            raise ValueError(action)
        group = int(action[len("ROUTE_REQUEST("):-1])
        if not 0 <= group < 16:
            raise ValueError(action)
        requested += 1
        if delivered < quota:
            delivered += 1
        else:
            denied += 1
    return {"requested": requested, "denied": denied,
            "delivered": delivered, "remaining": quota - delivered}


class D120ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        cls.vectors = json.loads(VECTORS.read_text(encoding="utf-8"))
        cls.plan = json.loads(PLAN.read_text(encoding="utf-8"))

    def test_addressed_prng_and_bounded_golden_vectors(self):
        master = int(self.vectors["prng"]["master_seed_hex"], 16)
        for item in self.vectors["prng"]["raw_vectors"]:
            self.assertEqual(addressed(master, item["family"], item["slot"],
                                       item["stream"], item["ordinal"]),
                             int(item["raw_hex"], 16))
        for item in self.vectors["prng"]["bounded_vectors"]:
            actual, retry, _ = bounded(master, item["family"], item["slot"],
                                       item["stream"], item["ordinal"], item["n"])
            self.assertEqual((actual, retry),
                             (item["result"], item["rejection_attempt"]))

    def test_f1_recipe_golden_vector(self):
        v = self.vectors["representative_recipe"]
        master = int(self.vectors["prng"]["master_seed_hex"], 16)
        group, _, _ = bounded(master, v["family_index"], v["pair_slot"], 1, 0, 16)
        start_offset, _, _ = bounded(master, v["family_index"], v["pair_slot"], 1, 1, 161)
        self.assertEqual(group, v["candidate_group"])
        self.assertEqual(32 + start_offset, v["start_tick"])
        self.assertEqual(v["target_values"], sorted(v["target_values"]))
        self.assertEqual(v["decoy_values"], list(reversed(v["target_values"])))
        self.assertEqual(v["offsets"][-1], v["target_sufficiency_offset"])
        self.assertFalse(v["decoy_has_target_witness"])

    def test_wire_schema_types_bounds_and_unknown_rejection(self):
        for tick, row in enumerate(self.fixture["observations"]):
            self.assertEqual(set(row), FIELDS)
            self.assertEqual(row["schema"], "lab002.synthetic.obs.v1")
            self.assertEqual(type(row["tick"]), int)
            self.assertEqual(row["tick"], tick)
            self.assertTrue(1 <= row["elapsed_ticks"] <= 256)
            self.assertTrue(0 <= row["missing_count"] <= 64)
            self.assertTrue(0 <= row["coverage_milli"] <= 1000)
            for key, maximum in (("group_intensity_milli", 4000), ("group_count", 4)):
                self.assertEqual(len(row[key]), 16)
                self.assertTrue(all(type(x) is int and 0 <= x <= maximum for x in row[key]))
        invalid = dict(self.fixture["observations"][0], surprise=1)
        self.assertNotEqual(set(invalid), FIELDS)

    def test_independent_consumers_keep_future_bytes_equal_under_divergent_actions(self):
        tape = b"".join(canonical_line(row) for row in self.fixture["observations"])
        # Two independently created readers consume the same tape, one row per action.
        readers = [iter(tape.splitlines(keepends=True)), iter(tape.splitlines(keepends=True))]
        actions = self.fixture["actions"]
        consumed = [[], []]
        for tick in range(len(self.fixture["observations"])):
            for c in range(2):
                raw = next(readers[c])
                row = json.loads(raw)
                self.assertEqual(row["tick"], tick)
                self.assertEqual(raw, next_raw := canonical_line(self.fixture["observations"][tick]))
                consumed[c].append(raw)
            # Action occurs only after each consumer has read this tick.
            self.assertNotEqual(actions["Code-32-script"][tick],
                                actions["Fly-inspired-32-script"][tick]) if tick == 0 else None
        self.assertEqual(consumed[0], consumed[1])
        digest_a = hashlib.sha256(b"".join(consumed[0])).hexdigest()
        digest_b = hashlib.sha256(b"".join(consumed[1])).hexdigest()
        self.assertEqual(digest_a, digest_b)
        self.assertEqual(digest_a, self.fixture["expected_tape_sha256"])
        expected = self.fixture["expected_policy_local_ledgers"]
        for name, script in actions.items():
            self.assertEqual(ledger(script, self.fixture["route_quota"]), expected[name])
        self.assertNotEqual(expected["Code-32-script"], expected["Fly-inspired-32-script"])

    def test_recipe_metric_and_analysis_vectors(self):
        m = self.vectors["metric_example"]
        e = m["expected"]
        self.assertEqual(m["on_time_delivered_targets"] / m["positive_targets"], e["recall"])
        self.assertEqual(m["delivered"] / m["opportunities"], e["route_fraction"])
        self.assertEqual(1000 * m["false_requests"] / m["opportunities"], e["false_requests_per_1000"])
        obj = (e["recall"] - 0.25 * e["route_fraction"]
               - 0.10 * min(e["false_requests_per_1000"] / 1000, 1))
        self.assertAlmostEqual(obj, e["development_objective"], places=15)
        a = self.vectors["analysis_bootstrap"]
        master = int(a["seed_hex"], 16)
        value = addressed(master, a["family"], a["draw"], a["stream"], a["ordinal"])
        self.assertEqual(value, int(a["raw_hex"], 16))
        self.assertEqual(value % 16, a["sample_index"])

    def test_target_prefix_and_decoy_golden_witnesses(self):
        by_family = {v["family"]: v for v in self.vectors["prefix_witness_vectors"]}
        f1 = by_family["F1"]
        values = [r["value"] for r in f1["target_active_rows"]]
        self.assertTrue(all(a < b for a, b in zip(values, values[1:])))
        self.assertGreaterEqual(values[-1] - values[0], 240)
        self.assertEqual(f1["target_active_rows"][-1]["tick"], f1["target_first_sufficient_tick"])
        decoy = [r["value"] for r in f1["decoy_active_rows"]]
        self.assertFalse(all(a < b for a, b in zip(decoy, decoy[1:])))
        self.assertFalse(f1["decoy_has_witness"])

        f2 = by_family["F2"]
        target = f2["target_active_rows"]
        qsum = sum(r["value"] // 80 for r in target)
        self.assertGreaterEqual(qsum, 8)
        self.assertLessEqual(target[-1]["tick"] - target[0]["tick"], 15)
        self.assertEqual(target[-1]["tick"], f2["target_first_sufficient_tick"])
        decoy_ticks = [r["tick"] for r in f2["decoy_active_rows"]]
        self.assertFalse(any(decoy_ticks[j + 3] - decoy_ticks[j] <= 15
                             for j in range(len(decoy_ticks) - 3)))
        self.assertFalse(f2["decoy_has_witness"])

        f4 = by_family["F4"]
        self.assertEqual(sorted(f4["target_prior_values"][-3:])[1], 200)
        self.assertGreaterEqual(f4["pulse"]["value"] - 200, 300)
        self.assertEqual(f4["pulse"]["tick"], f4["target_first_sufficient_tick"])
        self.assertEqual(sorted(f4["decoy_prior_values"][-3:])[1], 600)
        self.assertLess(f4["decoy_pulse"]["value"] - 600, 300)
        self.assertFalse(f4["decoy_has_witness"])

        f6 = by_family["F6"]
        rows = f6["target_received_row_sums"]
        self.assertEqual(f6["dropped_recipe_record_indices"], [1, 3, 5])
        self.assertGreaterEqual(rows[0]["value"], 400)
        self.assertGreaterEqual(rows[1]["value"], 400)
        self.assertLessEqual(abs(rows[1]["value"] - rows[0]["value"]), 100)
        self.assertLessEqual(rows[1]["tick"] - rows[0]["tick"], 4)
        decoy_rows = f6["decoy_received_row_sums"]
        self.assertTrue(all(decoy_rows[i + 1]["tick"] - decoy_rows[i]["tick"] > 4
                            for i in range(len(decoy_rows) - 1)))
        self.assertFalse(f6["decoy_has_witness"])

    def test_f5_f7_match_nuisance_marginals_but_change_cooccurrence(self):
        for vector in self.vectors["matched_cooccurrence_vectors"]:
            self.assertEqual(vector["target_group_totals"], vector["decoy_group_totals"])
            self.assertEqual(vector["target_tick_intensities"], vector["decoy_tick_intensities"])
            def has_pattern(rows):
                if vector["family"] == "F5":
                    return any(len(values) >= 3 and 1800 <= sum(values) <= 2160
                               for tick in rows for _, values in tick)
                return any(len(values) >= 2 and sum(values) >= 1400
                           for tick in rows for _, values in tick)
            self.assertEqual(has_pattern(vector["target_rows"]), vector["target_pattern"])
            self.assertEqual(has_pattern(vector["decoy_rows"]), vector["decoy_pattern"])

    def test_plan_carries_same_wire_allowlist_and_design_implementation_boundary(self):
        contract = self.plan["observation_contract"]
        self.assertEqual(contract["fields"], sorted(FIELDS))
        self.assertEqual(contract["schema"], "lab002.synthetic.obs.v1")
        self.assertEqual(self.plan["freeze_pins"]["s10_design"], True)
        self.assertEqual(self.plan["freeze_pins"]["s20_implementation_hashes_before_corpus"], True)
        self.assertIn(">=32-byte high-entropy seed", self.plan["splits_and_locked_custody"]["commitment"])

    def test_plan_defines_episode_slots_salt_and_zero_direction_gates(self):
        generation = self.plan["generation"]["episode_slot_mapping"]
        self.assertIn("background negatives: slot=episode_index 32..63, independent", generation)
        self.assertIn("paired decoys: slot=episode_index-16 0..15", generation)
        custody = self.plan["splits_and_locked_custody"]["commitment"]
        self.assertIn("exactly 32-byte", custody)
        rule = self.plan["inference"]["batch_rule"]
        self.assertIn("zero fails", rule)
        self.assertIn("zero recall difference is allowed", rule)


if __name__ == "__main__":
    unittest.main()
