"""Small runtime consumer for the owner-authorized development news matrix.

The matrix is a semantic search aid prepared from the development corpus.  At
runtime this module only matches its regular-expression fact patterns against
raw titles that have arrived in the current chronological prefix.  Matrix
record IDs are deliberately ignored: they are preparation metadata, not
runtime evidence.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping


_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_CHUNK_KEYS = frozenset({"tick_id", "observed_at_utc", "final_chunk", "records"})
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_WORD = re.compile(r"[a-z0-9]+")
_VALID_RELATIONSHIPS = {"DIRECT_LINK", "POSSIBLE_LINK", "CONTRAST", "SHARED_TREND"}


def _utc(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("timestamp_invalid")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc


def _normal(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value or "")).casefold()
    value = value.replace("’", "'")
    return " ".join(re.findall(r"[a-z0-9]+", value))


def _tokens(value: str) -> frozenset[str]:
    return frozenset(token for token in _WORD.findall(_normal(value)) if len(token) > 1)


def _similar(left: str, right: str) -> float:
    a, b = _tokens(left), _tokens(right)
    return len(a & b) / max(1, len(a | b))


@dataclass(frozen=True)
class _Record:
    raw: dict[str, Any]
    order: int
    title_key: str


@dataclass(frozen=True)
class _Pattern:
    role: str
    source: str
    regex: re.Pattern[str]
    exclude: re.Pattern[str] | None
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
    affected_parties: str | None
    why_newsworthy: str | None


class CodeMatrixV1:
    """Chronological title matcher over a prepared matrix dictionary."""

    def __init__(self, matrixdict: Mapping[str, Any]) -> None:
        if not isinstance(matrixdict, Mapping):
            raise ValueError("matrix_invalid")
        raw_lenses = matrixdict.get("lenses")
        if not isinstance(raw_lenses, list) or not raw_lenses:
            raise ValueError("matrix_lenses_invalid")
        self._lenses = self._compile_lenses(raw_lenses)
        self._seen_ids: set[str] = set()
        self._seen_title_keys: set[str] = set()
        self._records: list[_Record] = []
        self._record_order: dict[str, int] = {}
        self._pending: list[dict[str, Any]] = []
        self._pending_ids: set[str] = set()
        self._pending_time: str | None = None
        self._previous_time: str | None = None
        self._tick = -1
        # discovery_id -> (state, evidence IDs, first timestamp)
        self._emitted: dict[str, tuple[str, frozenset[str], str]] = {}
        self.last_diagnostics: dict[str, Any] = {}
        self.last_candidate_count = 0
        self.last_omitted_count = 0

    @staticmethod
    def _compile_lenses(raw_lenses: list[Any]) -> tuple[_Lens, ...]:
        output: list[_Lens] = []
        seen: set[str] = set()
        for raw in raw_lenses:
            if not isinstance(raw, Mapping):
                raise ValueError("lens_invalid")
            lens_id = raw.get("lens_id")
            row = raw.get("row")
            column = raw.get("column")
            question = raw.get("writer_question")
            if not all(isinstance(value, str) and value for value in (lens_id, row, column, question)):
                raise ValueError("lens_identity_invalid")
            if lens_id in seen:
                raise ValueError("duplicate_lens_id")
            seen.add(lens_id)
            relation = raw.get("relationship_kind", "POSSIBLE_LINK")
            if relation not in _VALID_RELATIONSHIPS:
                relation = "POSSIBLE_LINK"
            hypothesis = raw.get("relationship_hypothesis")
            affected = raw.get("affected_parties")
            why_newsworthy = raw.get("why_newsworthy")
            for optional in (hypothesis, affected, why_newsworthy):
                if optional is not None and (not isinstance(optional, str) or not optional):
                    raise ValueError("lens_semantic_field_invalid")
            raw_patterns = raw.get("fact_patterns")
            if not isinstance(raw_patterns, list) or len(raw_patterns) < 2:
                raise ValueError("lens_patterns_invalid")
            patterns: list[_Pattern] = []
            roles: set[str] = set()
            for item in raw_patterns:
                if not isinstance(item, Mapping) or not isinstance(item.get("role"), str) or not item["role"] or not isinstance(item.get("pattern"), str) or not item["pattern"]:
                    raise ValueError("fact_pattern_invalid")
                role = item["role"]
                if role in roles:
                    raise ValueError("duplicate_fact_role")
                try:
                    compiled = re.compile(item["pattern"], re.IGNORECASE)
                except re.error as exc:
                    raise ValueError("fact_pattern_regex_invalid") from exc
                exclude_source = item.get("exclude_pattern")
                excluded = None
                if exclude_source is not None:
                    if not isinstance(exclude_source, str) or not exclude_source:
                        raise ValueError("exclude_pattern_invalid")
                    try:
                        excluded = re.compile(exclude_source, re.IGNORECASE)
                    except re.error as exc:
                        raise ValueError("exclude_pattern_regex_invalid") from exc
                roles.add(role)
                family_id = item.get("event_family_id")
                if family_id is not None and (not isinstance(family_id, str) or not family_id):
                    raise ValueError("event_family_id_invalid")
                patterns.append(_Pattern(role=role, source=item["pattern"], regex=compiled,
                                         exclude=excluded, event_family_id=family_id))
            output.append(_Lens(lens_id=lens_id, row=row, column=column, question=question,
                                relationship_kind=relation, patterns=tuple(patterns),
                                relationship_hypothesis=hypothesis, affected_parties=affected,
                                why_newsworthy=why_newsworthy))
        return tuple(output)

    def process_tick(self, originalrawchunk: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(originalrawchunk, Mapping) or set(originalrawchunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        stamp = originalrawchunk["observed_at_utc"]
        _utc(stamp)
        if originalrawchunk["tick_id"] != stamp or type(originalrawchunk["final_chunk"]) is not bool or not isinstance(originalrawchunk["records"], list):
            raise ValueError("chunk_invalid")
        if self._previous_time and stamp <= self._previous_time:
            raise ValueError("tick_order_invalid")
        if self._pending_time and stamp != self._pending_time:
            raise ValueError("unfinished_tick")
        for raw in originalrawchunk["records"]:
            self._validate_raw(raw, stamp)
            if raw["record_id"] in self._seen_ids or raw["record_id"] in self._pending_ids:
                raise ValueError("duplicate_record_id")
            self._pending.append(dict(raw))
            self._pending_ids.add(raw["record_id"])
        self._pending_time = stamp
        if not originalrawchunk["final_chunk"]:
            self.last_diagnostics = self._diagnostics(0, 0)
            return self._empty_output()
        self._tick += 1
        pending = self._pending
        self._pending, self._pending_ids, self._pending_time = [], set(), None
        for raw in pending:
            self._seen_ids.add(raw["record_id"])
            record = _Record(raw=raw, order=len(self._records), title_key=_normal(raw["title"]))
            self._records.append(record)
            self._record_order[raw["record_id"]] = record.order
            self._seen_title_keys.add(record.title_key)
        self._previous_time = stamp
        return self._output(stamp)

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

    def _matches(self, pattern: _Pattern) -> list[_Record]:
        return [record for record in self._records
                if pattern.regex.search(record.raw["title"])
                and not (pattern.exclude and pattern.exclude.search(record.raw["title"]))]

    @staticmethod
    def _select_role_evidence(matches: list[_Record], used_ids: set[str], used_titles: list[str]) -> list[_Record]:
        selected: list[_Record] = []
        for record in matches:
            if record.raw["record_id"] in used_ids or record.title_key in used_titles:
                continue
            if any(_similar(record.raw["title"], title) >= 0.86 for title in used_titles):
                continue
            selected.append(record)
            used_ids.add(record.raw["record_id"])
            used_titles.append(record.raw["title"])
        return selected

    def _lens_evidence(self, lens: _Lens) -> tuple[list[tuple[str, list[_Record]]], int]:
        used_ids: set[str] = set()
        used_titles: list[str] = []
        groups: list[tuple[str, list[_Record]]] = []
        near_copy_suppressed = 0
        for pattern in lens.patterns:
            matches = self._matches(pattern)
            before = len(used_ids)
            selected = self._select_role_evidence(matches, used_ids, used_titles)
            near_copy_suppressed += max(0, len(matches) - (len(selected) + before))
            if not selected:
                return [], near_copy_suppressed
            groups.append((pattern.role, selected))
        if len(used_ids) < 2:
            return [], near_copy_suppressed
        return groups, near_copy_suppressed

    def _render(self, lens: _Lens, groups: list[tuple[str, list[_Record]]], stamp: str) -> dict[str, Any]:
        flat = sorted((record for _, events in groups for record in events), key=lambda record: record.order)
        evidence_ids = [record.raw["record_id"] for record in flat]
        evidence_groups = [{"role": role, "summary": events[0].raw["title"], "record_ids": [record.raw["record_id"] for record in events]} for role, events in groups]
        discovery_id = "matrix-v1-" + hashlib.sha256(lens.lens_id.encode("utf-8")).hexdigest()[:32]
        previous = self._emitted.get(discovery_id)
        first = previous[2] if previous else stamp
        entities = [lens.row, lens.column]
        if lens.affected_parties:
            entities.append(lens.affected_parties)
        titles = "; ".join(record.raw["title"] for record in flat[:4])
        relation = lens.relationship_hypothesis or f"Observed title evidence for roles {', '.join(role for role, _ in groups)} supports an editorial question about {lens.row}/{lens.column}; it does not establish causality."
        basis = f"Observed raw-title matches for {lens.row}/{lens.column}: {titles}. Matrix patterns are search cues; primary-source verification remains required."
        why = lens.why_newsworthy or f"The question may affect stakeholders connected to {lens.row} and {lens.column}; a writer should verify the separate events and their materiality."
        return {
            "state": "WATCH", "discovery_id": discovery_id, "label": "shared matrix editorial lens",
            "entities": entities, "relation": relation[:2000], "evidence_record_ids": evidence_ids,
            "confidence": round(min(0.9, 0.52 + 0.04 * min(8, len(evidence_ids))), 6),
            "first_detected_at_utc": first, "angle": f"{lens.row}/{lens.column}: {lens.question}"[:1000],
            "relationship_kind": lens.relationship_kind, "evidence_groups": evidence_groups,
            "writer_question": lens.question[:1500], "why_newsworthy": why[:1500],
            "signal_basis": basis[:1500],
        }

    def _output(self, stamp: str) -> dict[str, Any]:
        rendered: list[tuple[str, dict[str, Any], frozenset[str]]] = []
        near_copy_suppressed = 0
        for lens in self._lenses:
            groups, suppressed = self._lens_evidence(lens)
            near_copy_suppressed += suppressed
            if not groups:
                continue
            item = self._render(lens, groups, stamp)
            key = item["discovery_id"]
            ids = frozenset(item["evidence_record_ids"])
            previous = self._emitted.get(key)
            if previous and previous[0] == item["state"] and not (ids - previous[1]):
                continue
            rendered.append((key, item, ids))
        # The shared arena orders cards by rendered confidence, with the
        # stable lens ID as the deterministic tie-breaker.  Sort after
        # rendering because confidence depends on the observed evidence count.
        rendered.sort(key=lambda row: (-float(row[1]["confidence"]), row[0]))
        output: list[dict[str, Any]] = []
        for _, item, _ in rendered:
            if len(output) >= 128:
                break
            encoded = json.dumps({"private_state": self._private_state(), "discoveries": output + [item]}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            if len(encoded) > 256000:
                continue
            output.append(item)
        for item in output:
            key = item["discovery_id"]
            previous = self._emitted.get(key)
            self._emitted[key] = (item["state"], frozenset(item["evidence_record_ids"]), previous[2] if previous else item["first_detected_at_utc"])
        self.last_candidate_count = len(rendered)
        self.last_omitted_count = len(rendered) - len(output)
        self.last_diagnostics = self._diagnostics(len(rendered), near_copy_suppressed)
        return {"private_state": self._private_state(), "discoveries": output}

    def _diagnostics(self, matched: int, suppressed: int) -> dict[str, Any]:
        return {"observed_records": len(self._records), "observed_unique_titles": len({record.title_key for record in self._records}), "matched_lenses": matched, "emitted_lenses": len(self._emitted), "near_copy_suppressed": suppressed, "matrix_lenses": len(self._lenses), "tick_index": self._tick}

    def _private_state(self) -> str:
        return json.dumps(self._diagnostics(self.last_candidate_count, 0), ensure_ascii=False, separators=(",", ":"))

    def _empty_output(self) -> dict[str, Any]:
        return {"private_state": self._private_state(), "discoveries": []}


__all__ = ["CodeMatrixV1"]
