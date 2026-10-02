from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from labflybain.gold_runner_v4 import (  # noqa: E402
    GoldRunnerConfig,
    GoldRunnerError,
    load_complete_ticks,
    run_gold,
)
from labflybain.native_inference_v4 import (  # noqa: E402
    ArtifactPins,
    NativeInferenceConfig,
    NativeInferenceResult,
)


PROMPTS = ROOT / "experiments/LAB-001-market-loom/GOLD_PROMPTS_V4.md"
REVIEW_SCHEMA = ROOT / "experiments/LAB-001-market-loom/gold_review_schema_v4.json"
ADJ_SCHEMA = ROOT / "experiments/LAB-001-market-loom/gold_adjudication_schema_v4.json"
START = "2024-01-26T16:00:00Z"
END = "2024-01-26T16:30:00Z"


class _OfflineGoldCall:
    def __init__(self, records: list[dict[str, Any]]) -> None:
        self.records = records
        self.calls: list[tuple[dict[str, Any], NativeInferenceConfig]] = []

    def __call__(self, payload: dict[str, Any], config: NativeInferenceConfig) -> NativeInferenceResult:
        self.calls.append((payload, config))
        prompt = config.prompt_path.read_text(encoding="utf-8")
        is_adjudication = "fresh blind adjudicator" in prompt
        final_review = payload.get("consolidation") == "final_review"
        final_adjudication = payload.get("consolidation") == "final_adjudication"
        if is_adjudication:
            first = self._story(0, gold=True)
            ids = payload.get("proposal_ids_for_page", [])
            output = {
                "stories": [first],
                "adjudication_log": [
                    {"proposal_id": item, "decision": "merge", "final_gold_ids": ["g1"], "reason": "same supported development"}
                    for item in ids
                ],
                "review_notes": "offline adjudication",
                "private_state": "{}",
            }
        elif final_review:
            output = {"stories": [self._story(0), self._story(1)], "review_notes": "offline review", "private_state": "{}"}
        else:
            output = {"stories": [self._story(payload["page_index"])], "review_notes": "offline page", "private_state": "{}"}
        text = json.dumps(output, ensure_ascii=False, separators=(",", ":"))
        return NativeInferenceResult(
            text=text,
            usage={"inputTokens": 1, "outputTokens": 1, "totalTokens": 2},
            timing={"elapsed_perf_counter_ns": 1},
            config={"effective_model": "gpt-6-astra", "effective_effort": "high"},
            input_sha256="0" * 64,
            output_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            turn_start_sent=True,
            turn_started=True,
            attempted_model_call=True,
            report={"status": "COMPLETED"},
        )

    def _story(self, index: int, *, gold: bool = False) -> dict[str, Any]:
        record = self.records[index]
        story = {
            "description": f"development {index + 1}",
            "entities": ["Acme"],
            "relation": "announced development",
            "earliest_observable_utc": record["observed_at_utc"],
            "supporting_record_ids": [record["record_id"]],
            "last_support_utc": record["observed_at_utc"],
            "importance": "INVESTIGATE",
            "evidence_rationale": "the cited raw record supports this development",
        }
        if gold:
            story["gold_id"] = "g1"
        return story


class GoldRunnerV4Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.records = [
            {"record_id": f"{index + 1:064x}", "observed_at_utc": stamp, "source": "wire",
             "title": f"title {index + 1} " + "evidence " * 60, "url": f"https://example.test/{index + 1}", "text": None}
            for index, stamp in enumerate(("2024-01-26T16:15:00Z", "2024-01-26T16:30:00Z"))
        ]
        self.ticks = [
            {"final_chunk": True, "observed_at_utc": record["observed_at_utc"], "records": [record], "tick_id": record["observed_at_utc"]}
            for record in self.records
        ]

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_frozen_raw_text_is_null_and_article_text_is_rejected(self):
        self.assertIsNone(load_complete_ticks(self._feed(self.ticks))[0]["records"][0]["text"])
        self.ticks[0]["records"][0]["text"] = "unfrozen article body"
        with self.assertRaisesRegex(GoldRunnerError, "feed_record_value_invalid"):
            load_complete_ticks(self._feed(self.ticks))
        with self.assertRaisesRegex(GoldRunnerError, "record_shape_invalid"):
            run_gold(self.ticks, self._config(), invoke_fn=_OfflineGoldCall(self.records))

    def _feed(self, chunks: list[dict[str, Any]]) -> Path:
        path = self.root / "feed.jsonl"
        path.write_bytes(b"".join(json.dumps(item, separators=(",", ":")).encode() + b"\n" for item in chunks))
        return path

    def _config(self, output_dir: Path | None = None, *, holdout: bool = False, gate_path: Path | None = None) -> GoldRunnerConfig:
        native = NativeInferenceConfig(
            model="gpt-6-astra", native_binary=self.root / "codex.exe", profile_dir=self.root / "profile",
            catalog_path=self.root / "catalog.json", prompt_path=self.root / "prompt.md", schema_path=REVIEW_SCHEMA,
            rpc_template_path=self.root / "rpc.jsonl", empty_cwd=self.root / "empty", pins=ArtifactPins("0" * 64, "1" * 64, "2" * 64, "3" * 64, "4" * 64),
        )
        return GoldRunnerConfig(native=native, prompts_path=PROMPTS, review_schema_path=REVIEW_SCHEMA,
                                adjudication_schema_path=ADJ_SCHEMA, split="development", scored_start_utc=START,
                                scored_end_utc=END, page_limit_bytes=13_000, output_dir=output_dir,
                                holdout=holdout, gate_path=gate_path)

    def test_load_complete_ticks_reassembles_only_complete_chronological_ticks(self):
        feed = self._feed([
            {"final_chunk": False, "observed_at_utc": self.ticks[0]["observed_at_utc"], "records": [self.records[0]], "tick_id": self.ticks[0]["tick_id"]},
            {"final_chunk": True, "observed_at_utc": self.ticks[0]["observed_at_utc"], "records": [], "tick_id": self.ticks[0]["tick_id"]},
            self.ticks[1],
        ])
        loaded = load_complete_ticks(feed)
        self.assertEqual([item["tick_id"] for item in loaded], [item["tick_id"] for item in self.ticks])
        self.assertEqual(loaded[0]["records"], [self.records[0]])

        broken = self._feed([{**self.ticks[0], "final_chunk": False}])
        with self.assertRaisesRegex(GoldRunnerError, "feed_tick_incomplete"):
            load_complete_ticks(broken)

        future = dict(self.records[0]); future["observed_at_utc"] = END
        bad = self._feed([{**self.ticks[0], "records": [future]}])
        with self.assertRaisesRegex(GoldRunnerError, "feed_future_record"):
            load_complete_ticks(bad)

    def test_review_pages_are_independent_and_final_union_is_adjudicated(self):
        output_dir = self.root / "out"
        fake = _OfflineGoldCall(self.records)
        result = run_gold(self.ticks, self._config(output_dir), invoke_fn=fake)
        self.assertEqual(result.report["status"], "PASS_GOLD_REFERENCE")
        self.assertEqual(result.report["page_count"], 2)
        self.assertEqual(result.report["proposal_count"], 4)
        self.assertEqual(len(fake.calls), 9)  # A pages+consolidation, B pages+consolidation, adjudicator pages+consolidation.
        review_calls = [payload for payload, _ in fake.calls if payload.get("reviewer") in {"A", "B"}]
        self.assertEqual([payload["page_index"] for payload in review_calls], [0, 1, 2, 0, 1, 2])
        self.assertEqual(review_calls[0]["ticks"], review_calls[3]["ticks"])
        self.assertEqual(review_calls[2]["consolidation"], "final_review")
        adjudication_calls = [payload for payload, _ in fake.calls if payload.get("consolidation") == "final_adjudication" or payload.get("proposal_ids_for_page") is not None]
        self.assertEqual([len(payload["proposal_ids_for_page"]) for payload in adjudication_calls], [2, 4, 4])
        self.assertEqual(len(result.adjudication["adjudication_log"]), 4)
        self.assertEqual(sorted(entry["proposal_id"] for entry in result.adjudication["adjudication_log"]),
                         sorted(item["proposal_id"] for item in result.adjudication_pages[-1]["adjudication_log"] if item in result.adjudication["adjudication_log"]))
        self.assertTrue((output_dir / "adjudication.json").is_file())

    def test_holdout_gate_exposes_only_booleans_and_hashes_and_blocks_false(self):
        gate = self.root / "gate.json"
        gate.write_text(json.dumps({"valid": False, "feed_sha256": "a" * 64}), encoding="utf-8")
        fake = _OfflineGoldCall(self.records)
        result = run_gold(self.ticks, self._config(self.root / "out", holdout=True, gate_path=gate), invoke_fn=fake)
        self.assertEqual(result.report, {"status": "BLOCKED_HOLDOUT_GATE", "split": "development", "gate": {"valid": False, "feed_sha256": "a" * 64}})
        self.assertEqual(fake.calls, [])

        gate.write_text(json.dumps({"valid": True, "story_count": 2}), encoding="utf-8")
        with self.assertRaisesRegex(GoldRunnerError, "holdout_gate_exposes_non_gate_data"):
            run_gold(self.ticks, self._config(self.root / "out-2", holdout=True, gate_path=gate), invoke_fn=fake)


if __name__ == "__main__":
    unittest.main()
