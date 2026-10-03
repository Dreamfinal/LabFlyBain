"""Code V4 raw-news angle engine.

The D-062 matrix is intentionally absent.  Code V4 receives only chronological
raw records, builds EventGraphV4, ranks graph candidates with deterministic
rules, and emits bounded WATCH/SIGNAL cards.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any, Mapping

from .angle_graph_v4 import Candidate, EventGraphV4, render_candidate


_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_CHUNK_KEYS = frozenset({"tick_id", "observed_at_utc", "final_chunk", "records"})
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _utc(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("timestamp_invalid")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc


class CodeAnglesV4:
    """Stateful deterministic graph enumerator and quality ranker."""

    def __init__(self, max_discoveries: int = 128, max_angles_per_event: int = 24) -> None:
        if not 1 <= max_discoveries <= 128:
            raise ValueError("max_discoveries_invalid")
        if not 1 <= max_angles_per_event <= 128:
            raise ValueError("max_angles_per_event_invalid")
        self.max_discoveries = max_discoveries
        self.max_angles_per_event = max_angles_per_event
        self.graph = EventGraphV4()
        self._pending: list[dict[str, Any]] = []
        self._pending_ids: set[str] = set()
        self._pending_time: str | None = None
        self._previous_time: str | None = None
        self._tick = -1
        self._first: dict[str, str] = {}
        self._event_emission_counts: dict[str, int] = {}
        self.last_candidate_count = 0
        self.last_omitted_count = 0
        self.last_budget_suppressed = 0
        self.diagnostics: dict[str, Any] = {}

    def process_tick(self, chunk: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(chunk, Mapping) or set(chunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        stamp = chunk["observed_at_utc"]
        _utc(stamp)
        if chunk["tick_id"] != stamp or type(chunk["final_chunk"]) is not bool or not isinstance(chunk["records"], list):
            raise ValueError("chunk_invalid")
        if self._previous_time and stamp <= self._previous_time:
            raise ValueError("tick_order_invalid")
        if self._pending_time and stamp != self._pending_time:
            raise ValueError("unfinished_tick")
        for raw in chunk["records"]:
            self._validate_raw(raw, stamp)
            if raw["record_id"] in self._pending_ids:
                raise ValueError("duplicate_record_id")
            self._pending.append(dict(raw))
            self._pending_ids.add(raw["record_id"])
        self._pending_time = stamp
        if not chunk["final_chunk"]:
            return self._empty_output()

        self._tick += 1
        pending = self._pending
        self._pending, self._pending_ids, self._pending_time = [], set(), None
        self.graph.ingest(pending, tick=self._tick)
        self._previous_time = stamp
        return self._emit(stamp)

    @staticmethod
    def _validate_raw(raw: Any, tick_stamp: str) -> None:
        if not isinstance(raw, Mapping) or set(raw) != _RAW_KEYS:
            raise ValueError("record_shape_invalid")
        if any(not isinstance(raw.get(key), str) for key in _RAW_KEYS - {"text"}):
            raise ValueError("record_value_invalid")
        if raw.get("text") is not None:
            raise ValueError("record_text_invalid")
        if not _HEX64.fullmatch(raw["record_id"]):
            raise ValueError("record_id_invalid")
        if _utc(raw["observed_at_utc"]) > _utc(tick_stamp):
            raise ValueError("future_record")

    @staticmethod
    def _confidence(candidate: Candidate) -> float:
        f = candidate.quality_features
        value = (
            0.34
            + 0.30 * f.get("bridge_strength", 0.0)
            + 0.18 * f.get("edge_score", 0.0)
            + 0.035 * min(4.0, f.get("role_diversity", 0.0))
            + 0.025 * min(3.0, f.get("source_diversity", 0.0))
            + (0.045 if f.get("event_count", 2.0) >= 3.0 else 0.0)
        )
        return min(0.97, value)

    def _emit(self, stamp: str) -> dict[str, Any]:
        pending = self.graph.pending()
        ranked = sorted(
            ((self._confidence(candidate), candidate) for candidate in pending),
            key=lambda row: (-row[0], row[1].discovery_id),
        )
        self.last_candidate_count = len(ranked)
        output: list[dict[str, Any]] = []
        delivered_keys: list[str] = []
        suppressed_keys: list[str] = []
        budget_suppressed = 0
        for confidence, candidate in ranked:
            event_ids = tuple(event.record_id for event in candidate.events)
            if any(self._event_emission_counts.get(record_id, 0) >= self.max_angles_per_event for record_id in event_ids):
                suppressed_keys.append(candidate.semantic_key)
                budget_suppressed += 1
                continue
            if len(output) >= self.max_discoveries:
                break
            state = "SIGNAL" if candidate.direct and confidence >= 0.82 and len(candidate.events) == 2 else "WATCH"
            first_stamp = self._first.get(candidate.discovery_id, stamp)
            item = render_candidate(candidate, stamp=first_stamp, confidence=confidence, state=state)
            proposed = {"private_state": self._private_state(), "discoveries": [*output, item]}
            if len(json.dumps(proposed, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 250000:
                continue
            output.append(item)
            self._first.setdefault(candidate.discovery_id, stamp)
            delivered_keys.append(candidate.semantic_key)
            for record_id in event_ids:
                self._event_emission_counts[record_id] = self._event_emission_counts.get(record_id, 0) + 1
        self.graph.mark_emitted(delivered_keys)
        self.graph.mark_resolved(suppressed_keys)
        self.last_budget_suppressed = budget_suppressed
        self.last_omitted_count = max(0, len(ranked) - len(output) - budget_suppressed)
        self.diagnostics = self.graph.diagnostics() | {
            "tick_index": self._tick,
            "ranked_pending": len(ranked),
            "emitted_this_tick": len(output),
            "diversity_budget_suppressed_this_tick": budget_suppressed,
            "max_event_reuse": max(self._event_emission_counts.values(), default=0),
            "event_reuse_cap": self.max_angles_per_event,
            "omitted_this_tick": self.last_omitted_count,
        }
        output.sort(key=lambda item: (-item["confidence"], item["discovery_id"]))
        return {"private_state": self._private_state(), "discoveries": output}

    def _private_state(self) -> str:
        payload = self.graph.diagnostics() | {
            "tick_index": self._tick,
            "event_reuse_cap": self.max_angles_per_event,
            "tracked_emitted_events": len(self._event_emission_counts),
            "max_event_reuse": max(self._event_emission_counts.values(), default=0),
        }
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    def _empty_output(self) -> dict[str, Any]:
        return {"private_state": self._private_state(), "discoveries": []}


__all__ = ["CodeAnglesV4"]
