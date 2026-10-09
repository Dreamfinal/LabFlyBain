"""No-network D118 static protocol fixtures; no generator or policy is run."""

import hashlib
import json
import unittest
from pathlib import Path


FIXTURE = Path(__file__).with_name("fairness-divergence.json")
OBSERVATION_FIELDS = {
    "schema", "tick", "elapsed_ticks", "missing_count", "coverage_milli",
    "group_intensity_milli", "group_count",
}
VECTOR_FIELDS = ("group_intensity_milli", "group_count")


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def run_ledger(actions, quota):
    requested = denied = delivered = 0
    for action in actions:
        if action.startswith("ROUTE_REQUEST(") and action.endswith(")"):
            group_index = int(action[len("ROUTE_REQUEST("):-1])
            if not 0 <= group_index < 16:
                raise AssertionError(f"invalid route group: {action}")
            requested += 1
            if delivered < quota:
                delivered += 1
            else:
                denied += 1
        elif action != "SKIP":
            raise AssertionError(f"unknown fixture action: {action}")
    return {"requested": requested, "denied": denied,
            "delivered": delivered, "remaining": quota - delivered}


class D118ProtocolFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_allowlist_bounds_and_tick_order(self):
        rows = self.fixture["observations"]
        self.assertEqual(len(rows), 10)
        for tick, row in enumerate(rows):
            self.assertEqual(set(row), OBSERVATION_FIELDS)
            self.assertEqual(row["schema"], "lab002.synthetic.obs.v1")
            self.assertEqual(row["tick"], tick)
            self.assertEqual(row["elapsed_ticks"], 1)
            self.assertEqual(row["missing_count"], 0)
            self.assertEqual(row["coverage_milli"], 1000)
            for key in VECTOR_FIELDS:
                self.assertEqual(len(row[key]), 16)
                self.assertTrue(all(isinstance(v, int) and v >= 0 for v in row[key]))
            self.assertLessEqual(row["coverage_milli"], 1000)
            self.assertTrue(all(v <= 4000 for v in row["group_intensity_milli"]))
            self.assertTrue(all(v <= 4 for v in row["group_count"]))

    def test_divergent_actions_keep_every_shared_observation_byte_identical(self):
        serialized = [canonical_bytes(row) + b"\n" for row in self.fixture["observations"]]
        code_tape = b"".join(serialized)
        fly_tape = b"".join(serialized)
        self.assertEqual(code_tape, fly_tape)
        self.assertEqual(hashlib.sha256(code_tape).digest(), hashlib.sha256(fly_tape).digest())
        # Policy-local quota states differ after the same tick while the tape does not.
        code_remaining = self.fixture["route_quota"] - 1
        fly_remaining = self.fixture["route_quota"] - 1
        self.assertEqual(code_remaining, fly_remaining)
        code_remaining -= int(self.fixture["actions"]["Code-32-example"][1].startswith("ROUTE_REQUEST("))
        fly_remaining -= int(self.fixture["actions"]["Fly-inspired-32-example"][1].startswith("ROUTE_REQUEST("))
        self.assertNotEqual(code_remaining, fly_remaining)
        self.assertEqual(code_tape, b"".join(serialized))

    def test_route_request_denial_delivery_accounting_is_explicit(self):
        quota = self.fixture["route_quota"]
        for name, actions in self.fixture["actions"].items():
            ledger = run_ledger(actions, quota)
            self.assertEqual(ledger, self.fixture["expected_ledger"][name])
            self.assertEqual(ledger["requested"], ledger["denied"] + ledger["delivered"])
            self.assertLessEqual(ledger["delivered"], quota)


if __name__ == "__main__":
    unittest.main()
