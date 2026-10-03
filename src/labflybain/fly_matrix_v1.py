"""Observed-prefix consumer for the shared development news matrix.

The matrix is an input supplied by the owner.  This module does not discover
new matrix rules or read the development feed; it only tests the supplied
regular expressions against records that have arrived in the current causal
prefix.  FlyWire's pinned LPLC2 -> DNP01 weights route the evidence features
and control whether an editorial lens is emitted.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Mapping

from .fly_angles_v2 import _EDGES as _FROZEN_FLYWIRE_EDGES


_CHUNK_KEYS = frozenset({"final_chunk", "observed_at_utc", "records", "tick_id"})
_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


def _utc(value: object) -> _dt.datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp_invalid")
    try:
        parsed = _dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc
    return parsed.replace(tzinfo=_dt.timezone.utc)


def _title_key(title: str) -> str:
    normalized = unicodedata.normalize("NFKC", title).casefold()
    return " ".join(re.findall(r"[\w]+", normalized, flags=re.UNICODE))


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class FlyMatrixV1Config:
    """Circuit controls; the topology itself is fixed and cannot be replaced."""

    global_excitatory_gain: float = 2.75
    global_inhibitory_gain: float = 0.70
    state_decay: float = 0.68
    normalization_constant: float = 1.40
    signal_threshold: float = 0.0015
    watch_ratio: float = 0.55
    max_discoveries: int = 128


@dataclass(frozen=True)
class _Pattern:
    role: str
    expression: str
    regex: re.Pattern[str]
    exclude_expression: str | None
    exclude_regex: re.Pattern[str] | None
    event_family_id: str | None


@dataclass(frozen=True)
class _Lens:
    lens_id: str
    row: str
    column: str
    question: str
    relationship_kind: str
    patterns: tuple[_Pattern, ...]
    relationship_hypothesis: str | None
    affected_parties: tuple[str, ...]
    why_newsworthy: str | None


@dataclass(frozen=True)
class _Record:
    record_id: str
    observed_at_utc: str
    source: str
    title: str
    url: str
    sequence: int
    tick: int


class FlyMatrixV1:
    """Stateful matrix lens adapter with strict causal-prefix evidence."""

    def __init__(self, matrixdict: Mapping[str, Any], config: FlyMatrixV1Config | Mapping[str, Any] | None = None):
        if not isinstance(matrixdict, Mapping):
            raise TypeError("matrix_invalid")
        if config is None:
            self.config = FlyMatrixV1Config()
        elif isinstance(config, FlyMatrixV1Config):
            self.config = config
        elif isinstance(config, Mapping):
            self.config = FlyMatrixV1Config(**dict(config))
        else:
            raise TypeError("config_invalid")
        if self.config.global_excitatory_gain < 0 or self.config.global_inhibitory_gain < 0:
            raise ValueError("matrix_config_invalid")
        if not 0 < self.config.watch_ratio <= 1 or self.config.signal_threshold <= 0:
            raise ValueError("matrix_config_invalid")
        if not 0 <= self.config.state_decay < 1 or self.config.normalization_constant <= 0:
            raise ValueError("matrix_config_invalid")
        if not 1 <= self.config.max_discoveries <= 128:
            raise ValueError("max_discoveries_invalid")

        self._lenses = self._validate_matrix(matrixdict)
        self._records: list[_Record] = []
        self._record_ids: set[str] = set()
        self._title_keys: set[str] = set()
        self._states: dict[str, float] = {lens.lens_id: 0.0 for lens in self._lenses}
        self._first: dict[str, str] = {}
        self._last_support: dict[str, tuple[str, ...]] = {}
        self._tick_index = -1
        self._active_tick_id: str | None = None
        self._last_tick_time: _dt.datetime | None = None
        self._buffer: list[Mapping[str, Any]] = []
        self._sequence = 0
        self.last_candidate_count = 0
        self.last_omitted_count = 0
        self.last_circuit_scores: dict[str, float] = {}

    @staticmethod
    def _validate_matrix(matrixdict: Mapping[str, Any]) -> tuple[_Lens, ...]:
        raw_lenses = matrixdict.get("lenses")
        if not isinstance(raw_lenses, list) or not raw_lenses:
            raise ValueError("matrix_lenses_invalid")
        lenses: list[_Lens] = []
        seen: set[str] = set()
        for raw in raw_lenses:
            if not isinstance(raw, Mapping):
                raise ValueError("matrix_lens_invalid")
            lens_id = raw.get("lens_id")
            row, column = raw.get("row"), raw.get("column")
            question = raw.get("writer_question")
            if not all(isinstance(v, str) and v.strip() for v in (lens_id, row, column, question)):
                raise ValueError("matrix_lens_fields_invalid")
            if lens_id in seen:
                raise ValueError("matrix_lens_id_duplicate")
            seen.add(lens_id)
            raw_patterns = raw.get("fact_patterns")
            if not isinstance(raw_patterns, list) or len(raw_patterns) < 2:
                raise ValueError("matrix_fact_patterns_invalid")
            patterns: list[_Pattern] = []
            roles: set[str] = set()
            for item in raw_patterns:
                if not isinstance(item, Mapping):
                    raise ValueError("matrix_fact_pattern_invalid")
                role, expression = item.get("role"), item.get("pattern")
                if not isinstance(role, str) or not role.strip() or role in roles:
                    raise ValueError("matrix_fact_role_invalid")
                if not isinstance(expression, str) or not expression.strip():
                    raise ValueError("matrix_fact_expression_invalid")
                try:
                    compiled = re.compile(expression, re.IGNORECASE)
                except re.error as exc:
                    raise ValueError("matrix_fact_expression_invalid") from exc
                exclude_expression = item.get("exclude_pattern")
                exclude_compiled = None
                if exclude_expression is not None:
                    if not isinstance(exclude_expression, str) or not exclude_expression.strip():
                        raise ValueError("matrix_exclude_expression_invalid")
                    try:
                        exclude_compiled = re.compile(exclude_expression, re.IGNORECASE)
                    except re.error as exc:
                        raise ValueError("matrix_exclude_expression_invalid") from exc
                event_family_id = item.get("event_family_id")
                if event_family_id is not None and (not isinstance(event_family_id, str) or not event_family_id.strip()):
                    raise ValueError("matrix_event_family_invalid")
                patterns.append(_Pattern(role=role, expression=expression, regex=compiled,
                                         exclude_expression=exclude_expression,
                                         exclude_regex=exclude_compiled,
                                         event_family_id=event_family_id))
                roles.add(role)
            kind = raw.get("relationship_kind")
            hypothesis = raw.get("relationship_hypothesis")
            if hypothesis is not None and (not isinstance(hypothesis, str) or not hypothesis.strip()):
                raise ValueError("matrix_relationship_hypothesis_invalid")
            parties = raw.get("affected_parties")
            if parties is None:
                normalized_parties: tuple[str, ...] = ()
            elif isinstance(parties, str) and parties.strip():
                normalized_parties = (parties.strip(),)
            elif isinstance(parties, (list, tuple)) and all(isinstance(item, str) and item.strip() for item in parties):
                normalized_parties = tuple(dict.fromkeys(item.strip() for item in parties))
            else:
                raise ValueError("matrix_affected_parties_invalid")
            why = raw.get("why_newsworthy")
            if why is not None and (not isinstance(why, str) or not why.strip()):
                raise ValueError("matrix_why_newsworthy_invalid")
            lenses.append(_Lens(lens_id, row, column, question, kind if isinstance(kind, str) else "POSSIBLE_LINK", tuple(patterns),
                                hypothesis.strip() if isinstance(hypothesis, str) else None,
                                normalized_parties, why.strip() if isinstance(why, str) else None))
        return tuple(lenses)

    @property
    def topology_edges(self) -> tuple[tuple[str, str, int], ...]:
        return _FROZEN_FLYWIRE_EDGES

    def process_tick(self, chunk: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(chunk, Mapping) or set(chunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        if type(chunk["final_chunk"]) is not bool:
            raise ValueError("chunk_final_invalid")
        tick_id = chunk["tick_id"]
        tick_raw = chunk["observed_at_utc"]
        if not isinstance(tick_id, str) or tick_id != tick_raw:
            raise ValueError("chunk_tick_identity_invalid")
        tick_time = _utc(tick_raw)
        if self._active_tick_id is None:
            if self._last_tick_time is not None and tick_time <= self._last_tick_time:
                raise ValueError("tick_order_invalid")
            self._active_tick_id = tick_id
        elif self._active_tick_id != tick_id:
            raise ValueError("tick_incomplete")
        records = chunk["records"]
        if not isinstance(records, list):
            raise ValueError("chunk_records_invalid")
        for record in records:
            self._validate_record(record, tick_time)
            self._buffer.append(record)
        if not chunk["final_chunk"]:
            return self._output([])
        self._tick_index += 1
        for raw in self._buffer:
            title = raw["title"]
            key = _title_key(title)
            if key in self._title_keys:
                continue
            self._title_keys.add(key)
            self._records.append(_Record(raw["record_id"], raw["observed_at_utc"], raw["source"], title, raw["url"], self._sequence, self._tick_index))
            self._sequence += 1
        self._buffer = []
        self._last_tick_time = tick_time
        self._active_tick_id = None
        discoveries = self._discover(tick_id)
        return self._output(discoveries)

    def _validate_record(self, record: Any, tick_time: _dt.datetime) -> None:
        if not isinstance(record, Mapping) or set(record) != _RAW_KEYS:
            raise ValueError("record_shape_invalid")
        if any(not isinstance(record.get(key), str) for key in _RAW_KEYS - {"text"}):
            raise ValueError("record_value_invalid")
        if record.get("text") is not None:
            raise ValueError("record_text_invalid")
        record_id = record["record_id"]
        if not _HEX64.fullmatch(record_id) or record_id in self._record_ids:
            raise ValueError("record_id_invalid")
        if _utc(record["observed_at_utc"]) > tick_time:
            raise ValueError("future_record")
        self._record_ids.add(record_id)

    def _assign(self, lens: _Lens) -> tuple[_Record, ...] | None:
        def matches(pattern: _Pattern, record: _Record) -> bool:
            return bool(pattern.regex.search(record.title)) and not (
                pattern.exclude_regex is not None and pattern.exclude_regex.search(record.title)
            )

        candidates = [[r for r in self._records if matches(pattern, r)] for pattern in lens.patterns]
        if any(not items for items in candidates):
            return None
        # Backtracking keeps one canonical, disjoint event per family.  The
        # sorted records make first support deterministic and avoid all-pairs.
        prior_ids = set(self._last_support.get(lens.lens_id, ()))
        # The first support is oldest-first for causal reproducibility.  Once
        # a lens has emitted, a genuinely new family witness is preferred so
        # the same stable lens ID can carry an evidence update.
        candidates = [
            sorted(items, key=lambda r: (r.record_id in prior_ids, r.sequence, r.record_id))
            for items in candidates
        ]
        selected: list[_Record] = []

        def visit(index: int) -> tuple[_Record, ...] | None:
            if index == len(candidates):
                return tuple(selected)
            for record in candidates[index]:
                key = _title_key(record.title)
                if any(record.record_id == old.record_id or key == _title_key(old.title) for old in selected):
                    continue
                selected.append(record)
                result = visit(index + 1)
                if result is not None:
                    return result
                selected.pop()
            return None

        return visit(0)

    def _circuit(self, lens: _Lens, support: tuple[_Record, ...]) -> float:
        sources = {r.source.casefold() for r in support if r.source}
        novelty = sum(1 for r in support if r.record_id not in self._last_support.get(lens.lens_id, ())) / max(1, len(support))
        amplitudes = (len(support) / max(2.0, len(lens.patterns)), len(sources) / max(1.0, len(support)), novelty)
        target_sums: dict[str, float] = {}
        for index, amplitude in enumerate(amplitudes):
            neuron = int(_sha(f"fly-matrix-v1|{lens.lens_id}|{index}"), 16) % len(_FROZEN_FLYWIRE_EDGES)
            activity = max(0.0, self.config.global_excitatory_gain * amplitude)
            if activity <= 0:
                continue
            _, post, weight = _FROZEN_FLYWIRE_EDGES[neuron]
            target_sums[post] = target_sums.get(post, 0.0) + activity * weight
        values = list(target_sums.values())[:2]
        values += [0.0] * (2 - len(values))
        routed = math.sqrt(values[0] ** 2 + values[1] ** 2) / 1177.0
        drive = routed / (self.config.normalization_constant + routed) if routed else 0.0
        state = self.config.state_decay * self._states[lens.lens_id] + drive
        self._states[lens.lens_id] = state
        return state

    def _discover(self, tick_id: str) -> list[dict[str, Any]]:
        candidates: list[tuple[_Lens, tuple[_Record, ...], float]] = []
        self.last_circuit_scores = {}
        for lens in self._lenses:
            support = self._assign(lens)
            if support is None:
                continue
            score = self._circuit(lens, support)
            self.last_circuit_scores[lens.lens_id] = score
            if score < self.config.watch_ratio * self.config.signal_threshold:
                continue
            ids = tuple(r.record_id for r in sorted(support, key=lambda r: r.sequence))
            if self._last_support.get(lens.lens_id) == ids:
                continue
            candidates.append((lens, support, score))
        rendered: list[tuple[dict[str, Any], _Lens, tuple[_Record, ...]]] = []
        for lens, support, score in candidates:
            ordered = sorted(support, key=lambda r: r.sequence)
            ids = tuple(r.record_id for r in ordered)
            first = self._first.setdefault(lens.lens_id, tick_id)
            groups = [{"role": pattern.role, "summary": record.title, "record_ids": [record.record_id]} for pattern, record in zip(lens.patterns, support)]
            # Render before ranking: the arena compares the serialized
            # confidence value, so sorting on an internal circuit float can
            # disagree at rounding ties.
            confidence = round(min(0.99, score / max(self.config.signal_threshold * 2.0, 1e-12)), 6)
            relationship = lens.relationship_hypothesis or f"{lens.row} ↔ {lens.column}"
            parties = list(lens.affected_parties) or [lens.row, lens.column]
            why_newsworthy = lens.why_newsworthy or (
                f"Observed fact families for {lens.row} and {lens.column} support a review of the affected parties and timing."
            )
            item = {
                "state": "WATCH",
                "discovery_id": _sha("fly-matrix-v1|" + lens.lens_id),
                "label": f"{relationship}: {lens.question}",
                "entities": parties,
                "relation": relationship,
                "evidence_record_ids": list(ids),
                "confidence": confidence,
                "first_detected_at_utc": first,
                "angle": f"{relationship}: {lens.question}",
                "relationship_kind": "POSSIBLE_LINK",
                "evidence_groups": groups,
                "writer_question": lens.question,
                "why_newsworthy": why_newsworthy,
                "signal_basis": f"flywire_attention={score:.8f};lens_id={lens.lens_id};observed_families={len(groups)};causal_prefix=true",
            }
            rendered.append((item, lens, ordered))
        rendered.sort(key=lambda item: (-item[0]["confidence"], item[0]["discovery_id"]))
        delivered: list[dict[str, Any]] = []
        for item, lens, ordered in rendered[: self.config.max_discoveries]:
            ids = tuple(r.record_id for r in ordered)
            delivered.append(item)
            self._last_support[lens.lens_id] = ids
        self.last_candidate_count = len(candidates)
        self.last_omitted_count = max(0, len(candidates) - len(delivered))
        return delivered

    def _private_state(self) -> str:
        data = {
            "tick_index": self._tick_index,
            "observed_records": len(self._records),
            "lens_states": {key: round(self._states[key], 10) for key in sorted(self._states)},
            "first": self._first,
            "last_support": self._last_support,
        }
        encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        if len(encoded.encode("utf-8")) <= 6000:
            return encoded
        # Keep this a valid JSON string even if an owner supplied matrix has
        # many more lenses than the prototype.  Drop deterministic tail rows
        # until the transport bound is satisfied.
        first_items = list(sorted(self._first.items()))
        support_items = list(sorted(self._last_support.items()))
        while first_items or support_items:
            data["first"] = dict(first_items)
            data["last_support"] = dict(support_items)
            encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
            if len(encoded.encode("utf-8")) <= 6000:
                return encoded
            if len(first_items) >= len(support_items) and first_items:
                first_items.pop()
            elif support_items:
                support_items.pop()
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))

    def _output(self, discoveries: list[dict[str, Any]]) -> dict[str, Any]:
        output = {"private_state": self._private_state(), "discoveries": discoveries[:128]}
        while len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 256000 and output["discoveries"]:
            output["discoveries"].pop()
        return output


__all__ = ["FlyMatrixV1", "FlyMatrixV1Config"]
