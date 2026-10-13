"""Executable S20 conformance checks against the frozen D124 bytes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import lab002_synthetic_s20 as s20
import lab002_s20 as s20_cli


def independent_witness(rows, family, group):
    """Test-side direct prefix scan, intentionally separate from production helper."""
    history = []
    for tick, row in enumerate(rows):
        intensity = row["group_intensity_milli"][group]
        count = row["group_count"][group]
        if family == 0 and count and len(history) >= 3:
            vals = [v for _, v in history[-3:]] + [intensity]
            if all(a < b for a, b in zip(vals, vals[1:])) and vals[-1]-vals[0] >= 240:
                return tick
        elif family == 1:
            active = [r["group_intensity_milli"][group] for r in rows[max(0, tick-15):tick+1]
                      if r["group_count"][group] > 0]
            if len(active) >= 4 and sum(v//80 for v in active) >= 8:
                return tick
        elif family == 2 and count and len(history) >= 4:
            baseline, first = history[-4:-1], history[-1]
            gap = first[0]-baseline[-1][0]-1
            median = sorted(value for _, value in baseline)[1]
            if (32 <= gap <= 96 and first[1] >= median+160 and intensity >= median+160
                    and abs(first[1]-intensity) <= 80):
                return tick
        elif family == 3 and count and intensity >= 700 and len(history) >= 3:
            if intensity-sorted(value for _, value in history[-3:])[1] >= 300:
                return tick
        elif family == 4 and count >= 3 and 1800 <= intensity <= 2160:
            return tick
        elif family == 5 and count:
            for j in range(len(history)-1, -1, -1):
                at, value = history[j]
                idle = at-(history[j-1][0] if j else -1)-1
                if 1 <= tick-at <= 4 and idle >= 5 and value >= 400 and intensity >= 400 and abs(value-intensity) <= 100:
                    return tick
        elif family == 6 and count >= 2 and intensity >= 1400:
            return tick
        if count:
            history.append((tick, intensity))
    return None

VECTORS = ROOT / "tests" / "synthetic_attention_d124" / "golden-vectors-d124.json"
FIXTURE = ROOT / "tests" / "synthetic_attention_d124" / "two-consumer-divergence.json"
FREEZE = ROOT / "experiments" / "LAB-002-social-news-radar" / "manifests" / "d125-owner-freeze-s20-open" / "lab002-synthetic-protocol-v1-freeze.json"


class S20ImplementationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vectors = json.loads(VECTORS.read_text(encoding="utf-8"))
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        from lab002_synthetic_isolation import IsolatedRunner
        cls.isolation_runner = IsolatedRunner()

    @classmethod
    def tearDownClass(cls):
        cls.isolation_runner.close()

    def test_addressed_splitmix64_and_bounded_vectors(self):
        master = int(self.vectors["prng"]["master_seed_hex"], 16)
        for item in self.vectors["prng"]["raw_vectors"]:
            self.assertEqual(s20.addressed(master, item["family"], item["slot"],
                                           item["stream"], item["ordinal"]),
                             int(item["raw_hex"], 16))
        for item in self.vectors["prng"]["bounded_vectors"]:
            value, retry, _ = s20.bounded(master, item["family"], item["slot"],
                                           item["stream"], item["ordinal"], item["n"])
            self.assertEqual((value, retry), (item["result"], item["rejection_attempt"]))

    def test_f1_recipe_group_start_and_identity_golden(self):
        v = self.vectors["representative_recipe"]
        m = int(self.vectors["prng"]["master_seed_hex"], 16)
        g = s20.bounded(m, 0, 0, 1, 0, 16)[0]
        start = 32 + s20.bounded(m, 0, 0, 1, 1, 161)[0]
        self.assertEqual((g, start), (v["candidate_group"], v["start_tick"]))
        pair = self.vectors["episode_identity_vectors"]["sample_pair"]
        self.assertEqual(s20.episode_id(m, 0, 0), pair["target_id"])
        self.assertEqual(s20.episode_id(m, 0, 16), pair["decoy_id"])
        self.assertNotEqual(pair["target_id"], pair["decoy_id"])

    def test_canonical_static_tape_hash_and_strict_wire_rejection(self):
        tape = b"".join(s20._json_line(row) for row in self.fixture["observations"])
        self.assertEqual(hashlib.sha256(tape).hexdigest(), self.fixture["expected_tape_sha256"])
        with self.assertRaisesRegex(ValueError, "TAPE_ROW_COUNT_OR_LF"):
            s20.decode_tape(tape)
        row = self.fixture["observations"][0]
        bad = dict(row, future=1)
        with self.assertRaisesRegex(ValueError, "OBSERVATION_FIELDS"):
            s20.validate_row(bad)
        duplicate = b'{"tick":0,"tick":0}\n'
        with self.assertRaisesRegex(ValueError, "DUPLICATE_JSON_KEY"):
            s20.decode_tape(duplicate * 256)
        crlf = b"".join(s20._json_line(row).replace(b"\n", b"\r\n") for row in self.fixture["observations"])
        with self.assertRaisesRegex(ValueError, "NONCANONICAL_TAPE"):
            s20.decode_tape(crlf)

    def test_all_seven_targets_have_exact_prefix_witnesses_and_pair_decoys_do_not(self):
        for family in range(7):
            target = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", family, 0)
            decoy = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", family, 16)
            truth = s20.evaluate_episode(target.tape, target.sidecar)
            self.assertIsNotNone(truth["first_sufficient_tick"])
            rows = s20.decode_tape(target.tape)
            group = target.sidecar["candidate_group"]
            witness = truth["first_sufficient_tick"]
            self.assertEqual(independent_witness(rows, family, group), witness)
            self.assertEqual(independent_witness(rows[:witness], family, group), None)
            self.assertEqual(independent_witness(rows[:witness+1], family, group), witness)
            self.assertIsNone(s20._witness(rows[:witness], family, group))
            self.assertEqual(s20._witness(rows[:witness+1], family, group), witness)
            self.assertIsNone(s20.evaluate_episode(decoy.tape, decoy.sidecar).get("first_sufficient_tick"))
            self.assertEqual(len(rows), 256)

    def test_f5_f7_match_tick_marginals_and_change_cooccurrence(self):
        for family in (4, 6):
            target = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", family, 0)
            decoy = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", family, 16)
            ta, da = target.sidecar["audit"], decoy.sidecar["audit"]
            self.assertEqual(ta["group_totals"], da["group_totals"])
            self.assertEqual(ta["tick_intensity_multisets"], da["tick_intensity_multisets"])
            self.assertEqual(ta["sorted_intensities"], da["sorted_intensities"])
            self.assertEqual(target.sidecar["background_fingerprint"], decoy.sidecar["background_fingerprint"])
            self.assertEqual(target.sidecar["candidate_group"], decoy.sidecar["candidate_group"])
            self.assertEqual(target.sidecar["start_tick"], decoy.sidecar["start_tick"])
            self.assertNotEqual(s20.evaluate_episode(target.tape, target.sidecar)["role"],
                                s20.evaluate_episode(decoy.tape, decoy.sidecar)["role"])

    def test_f6_mask_is_valid_and_witness_is_post_drop(self):
        target = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 5, 0)
        self.assertLessEqual(len(target.sidecar["dropped_recipe_indices"]), 3)
        witness = target.sidecar["target"]["first_sufficient_tick"]
        self.assertGreaterEqual(witness, target.sidecar["start_tick"] + 1)
        rows = s20.decode_tape(target.tape)
        self.assertEqual(s20._witness(rows, 5, target.sidecar["candidate_group"]), witness)

    def test_missingness_maps_sorted_opaque_mask_positions_to_ticks(self):
        for family in range(7):
            for episode_index in range(32):
                episode = s20.generate_episode(
                    s20.DEV_MASTER, "DEVELOPMENT", family, episode_index
                )
                slot = episode_index if episode_index < 16 else episode_index - 16
                group = episode.sidecar["candidate_group"]
                start = episode.sidecar["start_tick"]
                raw = s20._family_recipe(
                    family, group, start, s20.DEV_MASTER, slot,
                    decoy=(episode_index >= 16),
                )
                keys = [
                    f"{s20.addressed(s20.DEV_MASTER, family, slot, 3, k):016x}"
                    for k in range(len(raw))
                ]
                recipes = [
                    s20.Record(tick, grp, intensity, keys[i], i)
                    for i, (tick, grp, intensity) in enumerate(raw)
                ]
                sorted_recipes = sorted(recipes, key=lambda record: record.key)
                expected_missing = [0] * 256
                for index in episode.sidecar["dropped_recipe_indices"]:
                    expected_missing[sorted_recipes[index].tick] += 1

                rows = s20.decode_tape(episode.tape)
                self.assertEqual(
                    [row["missing_count"] for row in rows],
                    expected_missing,
                    (family, episode_index),
                )
                for tick, row in enumerate(rows):
                    received = sum(row["group_count"])
                    scheduled = received + expected_missing[tick]
                    expected_coverage = (
                        1000 if scheduled == 0 else (1000 * received) // scheduled
                    )
                    self.assertEqual(
                        row["coverage_milli"],
                        expected_coverage,
                        (family, episode_index, tick),
                    )

    def test_route_actions_are_scored_through_episode_local_eight_token_ledgers(self):
        trace = self.vectors["metric_action_trace"]["scored_population_example"]
        total = {key: 0 for key in ("requested", "delivered", "denied", "on_time_delivered_targets",
                                    "late_targets", "false_requests", "false_deliveries",
                                    "premature_requests", "duplicate_requests", "wrong_group_requests")}
        for episode in trace["episodes"]:
            actions = ["SKIP"] * 256
            for action in episode["actions"]:
                actions[action["tick"]] = action["requested_group"]
            raw_target = next(iter(episode["targets"].values()), None)
            truth = {"target": None if raw_target is None else {
                "target_id": next(iter(episode["targets"])),
                "target_group": raw_target["target_group"],
                "first_sufficient_tick": raw_target["first_sufficient_tick"],
                "deadline_tick": raw_target["deadline_tick"]}}
            result = s20.score_episode(actions, truth, quota=8)
            for key in total:
                total[key] += result[key]
        for key, value in trace["expected_derived_metrics"].items():
            if key in total:
                self.assertEqual(total[key], value, key)
        self.assertEqual(total["requested"], total["delivered"]+total["denied"])
        self.assertEqual(total["false_deliveries"], total["delivered"]-total["on_time_delivered_targets"])

    def test_episode_identity_addresses_are_unique_and_sidecar_join_is_bound(self):
        v = self.vectors["episode_identity_vectors"]
        master = int(v["master_seed_hex"], 16)
        ids = [s20.episode_id(master, f, e) for f in range(7) for e in range(64)]
        self.assertEqual(len(set(ids)), 448)
        self.assertEqual(hashlib.sha256(("\n".join(sorted(ids)) + "\n").encode()).hexdigest(),
                         v["sorted_id_sha256"])
        first = s20.generate_episode(master, "DEV", 0, 0)
        decoy = s20.generate_episode(master, "DEV", 0, 16)
        self.assertEqual(first.sidecar["recipe_slot"], decoy.sidecar["recipe_slot"])
        self.assertEqual(first.sidecar["pair_id"], decoy.sidecar["pair_id"])
        self.assertNotEqual(first.sidecar["episode_id"], decoy.sidecar["episode_id"])
        index = s20.build_sidecar_index("DEV", [first.sidecar, decoy.sidecar])
        self.assertIs(s20.join_sidecar(index, "DEV", first.sidecar["episode_id"], (0, 0)), index[("DEV", first.sidecar["episode_id"])])
        with self.assertRaisesRegex(ValueError, "IDENTITY_JOIN_INVALID"):
            s20.join_sidecar(index, "DEV", first.sidecar["episode_id"], (0, 16))
        with self.assertRaisesRegex(ValueError, "IDENTITY_JOIN_INVALID"):
            s20.build_sidecar_index("DEV", [first.sidecar, dict(first.sidecar)])
        malformed = dict(first.sidecar)
        malformed["target"] = dict(first.sidecar["target"], deadline_tick=255)
        with self.assertRaisesRegex(ValueError, "EVALUATOR_TARGET_MISMATCH"):
            s20.evaluate_episode(first.tape, malformed)

    def test_tape_regeneration_is_byte_deterministic_and_truth_is_sidecar_only(self):
        a = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 3, 0)
        b = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 3, 0)
        self.assertEqual(a.tape, b.tape)
        self.assertEqual(a.tape_sha256, hashlib.sha256(a.tape).hexdigest())
        row = json.loads(a.tape.splitlines()[0])
        self.assertEqual(set(row), s20.FIELDS)
        self.assertFalse(set(a.sidecar).intersection(row))
        self.assertNotIn("target_id", a.tape.decode("utf-8"))

    def test_two_consumers_get_identical_ordered_rows_with_private_quota_ledgers(self):
        tape = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 0, 0).tape
        scripts = (
            "calls=0\ndef consume(row):\n global calls\n calls += 1\n return 3 if calls <= 10 else 'SKIP'\n",
            "def consume(row):\n return 'SKIP'\n",
        )
        result = s20.replay_two(tape, scripts, quota=8,
                                isolation_runner=self.isolation_runner)
        self.assertTrue(result["byte_identical"])
        self.assertEqual(result["consumed_sha256"], [result["input_sha256"]] * 2)
        self.assertEqual(result["consumed_sha256"][0], result["consumed_sha256"][1])
        self.assertEqual(result["ledgers"][0], {"requested": 10, "delivered": 8, "denied": 2, "remaining": 0})
        self.assertEqual(result["ledgers"][1], {"requested": 0, "delivered": 0, "denied": 0, "remaining": 8})
        self.assertEqual(result["resources"][0]["identity"]["is_app_container"], True)
        self.assertEqual(result["resources"][0]["affinity_mask"], 1)

    def test_replay_resets_each_consumers_private_state_and_quota_per_episode(self):
        episode = s20.generate_episode(s20.DEV_MASTER, "DEVELOPMENT", 1, 32)
        scripts = ("calls=0\ndef consume(row):\n global calls\n calls += 1\n return 0\n",) * 2
        results = s20.replay_population([episode, episode], scripts,
                                        isolation_runner=self.isolation_runner)
        self.assertEqual(len(results), 2)
        for result in results:
            self.assertTrue(result["byte_identical"])
            self.assertEqual(result["ledgers"], [
                {"requested": 256, "delivered": 8, "denied": 248, "remaining": 0},
                {"requested": 256, "delivered": 8, "denied": 248, "remaining": 0}])
        self.assertEqual(results[0]["action_histories"], results[1]["action_histories"])
        self.assertEqual(results[0]["consumed_sha256"], [results[0]["input_sha256"]] * 2)
        self.assertEqual(results[1]["consumed_sha256"], [results[1]["input_sha256"]] * 2)

    def test_generation_rejects_invalid_address_key_collision_and_capacity_overflow(self):
        with self.assertRaisesRegex(ValueError, "INVALID_EPISODE_ADDRESS"):
            s20.generate_episode(s20.DEV_MASTER, "DEV", 7, 0)
        with self.assertRaisesRegex(ValueError, "CAPACITY_OVERFLOW"):
            s20._make_rows([s20.Record(0, 0, 1, f"{i:016x}") for i in range(5)])
        with self.assertRaisesRegex(ValueError, "OPAQUE_KEY_COLLISION"):
            s20._make_rows([s20.Record(0, 0, 1, "same"), s20.Record(1, 0, 1, "same")])

    def test_freeze_manifest_files_and_source_git_blobs_are_unchanged(self):
        manifest = json.loads(FREEZE.read_text(encoding="utf-8"))
        source = manifest["frozen_source"]["source_commit"]
        for item in manifest["pinned_files"]:
            data = subprocess.check_output(["git", "cat-file", "blob", f"{source}:{item['path']}"], cwd=ROOT)
            self.assertEqual(len(data), item["bytes"], item["path"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), item["sha256"], item["path"])
            pinned = subprocess.check_output(["git", "rev-parse", f"{source}:{item['path']}"], cwd=ROOT, text=True).strip()
            self.assertEqual(pinned, item["git_blob_sha1"], item["path"])



class ImplementationPinEOLTests(unittest.TestCase):
    def test_implementation_blob_pins_are_independent_of_checkout_eol(self):
        path = "tests/synthetic_attention_d128/test_isolation.py"
        raw = (ROOT / path).read_bytes()
        lf_bytes = raw.replace(b"\r\n", b"\n")
        crlf_bytes = lf_bytes.replace(b"\n", b"\r\n")
        self.assertNotEqual(lf_bytes, crlf_bytes)
        lf_blob, lf_id = s20_cli.git_blob_bytes(path, lf_bytes)
        crlf_blob, crlf_id = s20_cli.git_blob_bytes(path, crlf_bytes)
        self.assertEqual(lf_id, crlf_id)
        self.assertEqual(lf_blob, crlf_blob)
        self.assertEqual(hashlib.sha256(lf_blob).hexdigest(),
                         hashlib.sha256(crlf_blob).hexdigest())


if __name__ == "__main__":
    unittest.main()
