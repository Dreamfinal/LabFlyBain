"""Focused offline checks for the final shared S60 verifier."""

import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "a5_s60"))
from a5_s60_benchmark_verify import (  # noqa: E402
    _legacy_row,
    _completion_check,
    _host_and_source_check,
    _registry_check,
    _require_repetition_quality_identity,
    _timing_check,
    _verify_rows,
    canonical,
)
from labflybain.a5_v1.fly import PN24  # noqa: E402
from labflybain.a5_v1.payload import encode  # noqa: E402


def _entry(data: bytes) -> dict:
    lines = data.splitlines(keepends=True)
    return {
        "legacy_file": "000.jsonl",
        "family": "F01",
        "run": 0,
        "member": "regular",
        "original": "host-only",
        "pin": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()},
        "tick_sha256": [hashlib.sha256(line).hexdigest() for line in lines],
    }


def _silence_stream():
    return b"".join(encode(k, "SILENCE", [0] * 24) for k in range(1024))


def _fly_rows(data: bytes):
    model = PN24()
    rows = []
    for k, line in enumerate(data.splitlines(keepends=True)):
        event = json.loads(line)
        before = model.state_hex()
        score, request = model.step(event, 0.2121474434060144)
        x = ["0x0.0p+0"] * 24
        rows.append({"k": k, "kind": "SILENCE", "guard": False,
                     "score": score.hex(), "r": score.hex(),
                     "w_before": before, "w_after": model.state_hex(), "x": x,
                     "request": False, "grant": False, "delivery": False,
                     "denied": False})
    return rows


class BenchmarkVerifierTests(unittest.TestCase):
    def test_legacy_projection_adds_file_and_drops_new_fields(self):
        row = {
            "k": 3, "kind": "OBS", "guard": False, "score": "0x1.0p+0",
            "r": "0x1.0p+0", "denied": False,
            "w_before": {"w": ["0x0.0p+0"] * 24},
            "w_after": {"w": ["0x0.0p+0"] * 24}, "x": ["0x0.0p+0"] * 24,
            "request": True, "grant": True, "delivery": True,
        }
        actual = _legacy_row(row, "Fly", "017.jsonl")
        self.assertEqual(actual["file"], "017.jsonl")
        self.assertNotIn("r", actual)
        self.assertNotIn("denied", actual)

    def test_timing_requires_raw_brackets_and_reset_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            ticks = [{
                "numeric_cpu_before_ns": 1, "numeric_cpu_after_ns": 2,
                "guard_cpu_before_ns": 3, "guard_cpu_after_ns": 4,
                "numeric_wall_before_ns": 5, "numeric_wall_after_ns": 6,
            }] * 1024
            value = {"ticks": [[k, True, 1, 2, 3, 4, 5, 6] for k in range(1024)],
                     "initialization": [1, 2, 3, 4], "full_run": [0, 10, 0, 10],
                     "warmup": {"discarded": True, "ticks": 1024, "initial_state_sha256": "x",
                                "reset_state_sha256": "x"},
                     "idle_memory": {"rss": 1, "peak_rss": 1},
                     "memory": {"rss": 2, "peak_rss": 2}}
            (stage / "out").mkdir()
            (stage / "out/timing.json").write_bytes(canonical(value))
            self.assertEqual(_timing_check(stage)["full_run"][3], 10)

    def test_wrong_score_is_rejected_during_frozen_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            (stage / "inputs").mkdir()
            (stage / "out").mkdir()
            data = _silence_stream()
            (stage / "inputs/input.jsonl").write_bytes(data)
            entry = _entry(data)
            rows = _fly_rows(data)
            rows[0]["score"] = "0x1.0p+0"
            with self.assertRaises(AssertionError):
                _verify_rows(stage, entry, "Fly", rows)

    def test_legacy_code_projection_rejects_hidden_file_identity(self):
        with self.assertRaises(AssertionError):
            _legacy_row({"file": "secret.jsonl", "k": 0, "kind": "OBS",
                         "guard": False, "score": "0x0.0p+0",
                         "before": {}, "after": {}, "request": False,
                         "grant": False, "delivery": False}, "Code", "000.jsonl")

    def test_registry_redirect_is_rejected_before_identity_mapping(self):
        with self.assertRaises(AssertionError):
            _registry_check({"frozen_registry": {
                "path": "C:/attacker/split-registry.json",
                "pin": {"bytes": 1, "sha256": "0" * 64},
            }}, [], 0)

    def test_full_verification_requires_completion_seal(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(AssertionError):
                _completion_check(Path(tmp), smoke=False, stream_count=336, launches=[])

    def test_missing_host_attestation_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(AssertionError):
                _host_and_source_check(Path(tmp), {}, [])

    def test_changed_repetition_quality_digest_is_rejected(self):
        with self.assertRaises(AssertionError):
            _require_repetition_quality_identity("a" * 64, "b" * 64)


if __name__ == "__main__":
    unittest.main()
