"""Fly V4 raw-news angle engine.

Candidate semantics come from the same deterministic raw-title EventGraphV4
used by the Code baseline.  This is deliberate: a fly connectome is not
credited with language understanding.  The Fly path owns attention, temporal
state, ranking and thresholding over the candidate graph through the pinned
FlyWire LPLC2 -> DNp01 topology.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping

from .angle_graph_v4 import Candidate, EventGraphV4, render_candidate
from .fly_angles_v2 import _EDGES as _FROZEN_FLYWIRE_EDGES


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


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class FlyAnglesV4Config:
    global_excitatory_gain: float = 3.0
    state_decay: float = 0.52
    normalization_constant: float = 1.15
    watch_threshold: float = 0.012
    signal_ratio: float = 1.75
    max_discoveries: int = 128
    max_angles_per_event: int = 24


class FlyAnglesV4:
    """EventGraph candidate attention controlled by pinned FlyWire weights."""

    def __init__(self, config: FlyAnglesV4Config | Mapping[str, Any] | None = None) -> None:
        if config is None:
            self.config = FlyAnglesV4Config()
        elif isinstance(config, FlyAnglesV4Config):
            self.config = config
        elif isinstance(config, Mapping):
            self.config = FlyAnglesV4Config(**dict(config))
        else:
            raise TypeError("config_invalid")
        if self.config.global_excitatory_gain < 0 or not 0 <= self.config.state_decay < 1:
            raise ValueError("config_invalid")
        if self.config.normalization_constant <= 0 or self.config.watch_threshold <= 0:
            raise ValueError("config_invalid")
        if self.config.signal_ratio < 1 or not 1 <= self.config.max_discoveries <= 128:
            raise ValueError("config_invalid")
        if not 1 <= self.config.max_angles_per_event <= 128:
            raise ValueError("config_invalid")

        self.graph = EventGraphV4()
        self._states: dict[str, float] = {}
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
        self.last_circuit_scores: dict[str, float] = {}
        self.diagnostics: dict[str, Any] = {}

    @property
    def topology_edges(self) -> tuple[tuple[str, str, int], ...]:
        return _FROZEN_FLYWIRE_EDGES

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

    def _circuit(self, candidate: Candidate) -> float:
        f = candidate.quality_features
        amplitudes = (
            f.get("bridge_strength", 0.0),
            f.get("edge_score", 0.0),
            min(1.0, f.get("event_count", 2.0) / 3.0),
            min(1.0, f.get("role_diversity", 0.0) / 5.0),
            min(1.0, f.get("source_diversity", 0.0) / 3.0),
            1.0 if candidate.lens_family in {"system_chain", "stakeholder_chain", "contrast_chain"} else 0.45,
        )
        posts: dict[str, float] = {}
        channel_count = len(amplitudes)
        for index, amplitude in enumerate(amplitudes):
            # Sensory meaning must map to a stable circuit channel.  Earlier
            # V4 hashed the candidate identity into one arbitrary FlyWire edge,
            # which made otherwise equivalent evidence rank differently for
            # reasons unrelated to the observed signal.  Partition all pinned
            # LPLC2->DNp01 edges across the fixed feature channels instead.
            channel_edges = _FROZEN_FLYWIRE_EDGES[index::channel_count]
            drive = max(0.0, self.config.global_excitatory_gain * amplitude)
            scale = 1.0 / max(1, len(channel_edges))
            for _, post, weight in channel_edges:
                posts[post] = posts.get(post, 0.0) + drive * weight * scale
        weighted = math.sqrt(sum(value * value for value in posts.values())) / 1177.0
        drive = weighted / (self.config.normalization_constant + weighted) if weighted else 0.0
        prior = self._states.get(candidate.semantic_key, 0.0)
        state = self.config.state_decay * prior + drive
        self._states[candidate.semantic_key] = state
        return state

    def _emit(self, stamp: str) -> dict[str, Any]:
        pending = self.graph.pending()
        ranked: list[tuple[float, Candidate]] = []
        self.last_circuit_scores = {}
        for candidate in pending:
            score = self._circuit(candidate)
            self.last_circuit_scores[candidate.semantic_key] = score
            if score >= self.config.watch_threshold:
                ranked.append((score, candidate))
        ranked.sort(key=lambda row: (-row[0], row[1].discovery_id))
        self.last_candidate_count = len(ranked)

        output: list[dict[str, Any]] = []
        delivered_keys: list[str] = []
        suppressed_keys: list[str] = []
        budget_suppressed = 0
        for score, candidate in ranked:
            event_ids = tuple(event.record_id for event in candidate.events)
            if any(self._event_emission_counts.get(record_id, 0) >= self.config.max_angles_per_event for record_id in event_ids):
                suppressed_keys.append(candidate.semantic_key)
                budget_suppressed += 1
                continue
            if len(output) >= self.config.max_discoveries:
                break
            confidence = min(0.99, 0.50 + score / max(self.config.watch_threshold * 5.0, 1e-12))
            signal = (
                candidate.direct
                and len(candidate.events) == 2
                and score >= self.config.watch_threshold * self.config.signal_ratio
            )
            first_stamp = self._first.get(candidate.discovery_id, stamp)
            item = render_candidate(
                candidate,
                stamp=first_stamp,
                confidence=confidence,
                state="SIGNAL" if signal else "WATCH",
            )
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
        self.last_omitted_count = max(0, len(pending) - len(output) - budget_suppressed)
        self.diagnostics = self.graph.diagnostics() | {
            "tick_index": self._tick,
            "above_watch_threshold": len(ranked),
            "emitted_this_tick": len(output),
            "below_threshold_pending": max(0, len(pending) - len(ranked)),
            "diversity_budget_suppressed_this_tick": budget_suppressed,
            "max_event_reuse": max(self._event_emission_counts.values(), default=0),
            "event_reuse_cap": self.config.max_angles_per_event,
            "omitted_this_tick": self.last_omitted_count,
            "circuit_score_min": min(self.last_circuit_scores.values(), default=None),
            "circuit_score_max": max(self.last_circuit_scores.values(), default=None),
        }
        output.sort(key=lambda item: (-item["confidence"], item["discovery_id"]))
        return {"private_state": self._private_state(), "discoveries": output}

    def _private_state(self) -> str:
        payload = self.graph.diagnostics() | {
            "tick_index": self._tick,
            "fly_states": len(self._states),
            "event_reuse_cap": self.config.max_angles_per_event,
            "tracked_emitted_events": len(self._event_emission_counts),
            "max_event_reuse": max(self._event_emission_counts.values(), default=0),
        }
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    def _empty_output(self) -> dict[str, Any]:
        return {"private_state": self._private_state(), "discoveries": []}


__all__ = ["FlyAnglesV4", "FlyAnglesV4Config"]
