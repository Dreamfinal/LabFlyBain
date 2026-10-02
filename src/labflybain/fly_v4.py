"""Independent raw-news Fly V4 contestant.

The implementation deliberately owns its tokenizer, source normalization,
pattern histories, temporal statistics, and sensory routing.  It does not
import the Code baseline or any of its frontend helpers.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import re
import unicodedata
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from .gdelt_probe import ISSUERS


_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_TOKEN = re.compile(r"[a-z][a-z0-9]{2,}")
_STOPWORDS = frozenset(
    "a an and are as at be been being by for from has have been in into is it its "
    "of on or that the their this to was were will with www http https com html htm "
    "news index article articles story stories stock stocks share shares quote "
    "quotes market markets".split()
)
_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_CHUNK_KEYS = frozenset({"final_chunk", "observed_at_utc", "records", "tick_id"})

_TOPOLOGY_PATH = (
    Path(__file__).resolve().parents[2]
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "flywire-v783-lplc2-gf.json"
)

# These are the frozen pilot issuer names.  Only this static resource is
# shared; Fly still owns its independent character/entity matching path.
_COMPANY_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = tuple(
    (str(meta["legal_name"]), tuple(str(alias) for alias in (*meta["legal"], *meta["brand"])))
    for meta in ISSUERS.values()
)


@dataclass(frozen=True)
class FlyV4Config:
    """Frozen untuned round-1 defaults."""

    global_excitatory_gain: float = 4.0
    global_inhibitory_gain: float = 1.0
    state_decay: float = 0.5
    normalization_constant: float = 1.0
    signal_threshold: float = 0.05
    watch_ratio: float = 0.5

    @property
    def excitatory_gain(self) -> float:
        return self.global_excitatory_gain

    @property
    def inhibitory_gain(self) -> float:
        return self.global_inhibitory_gain

    @property
    def decay(self) -> float:
        return self.state_decay

    @property
    def normalization(self) -> float:
        return self.normalization_constant

    @property
    def EG(self) -> float:
        return self.global_excitatory_gain

    @property
    def IG(self) -> float:
        return self.global_inhibitory_gain


@dataclass
class _Observation:
    record_id: str
    observed_at_utc: str
    observed_at: _dt.datetime
    source_key: str
    title_fingerprint: str
    tick: int
    companies: tuple[str, ...]


@dataclass
class _Pattern:
    a: str
    b: str
    discovery_id: str
    observations: list[_Observation] = field(default_factory=list)
    n_by_tick: dict[int, int] = field(default_factory=dict)
    s_by_tick: dict[int, int] = field(default_factory=dict)
    state: float = 0.0
    emitted_level: int = 0
    first_detected_at_utc: str | None = None
    emitted_support_ids: set[str] = field(default_factory=set)


def _sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _display(value: str, limit: int) -> str:
    """Bound a contestant-visible string without changing internal features."""
    return value[:limit] or "?"


def _utc(value: object) -> _dt.datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp_invalid")
    try:
        parsed = _dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc
    return parsed.replace(tzinfo=_dt.timezone.utc)


def _source_key(raw: str) -> str:
    """Normalize one source domain using the shared v4 domain contract."""
    value = raw if "://" in raw else "https://" + raw
    try:
        host = urllib.parse.urlsplit(value).hostname
    except ValueError:
        return ""
    if not host:
        return ""
    host = host.casefold().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError:
        return ""


# Short compatibility name used by focused contestant tests; it remains Fly's
# own source-domain implementation.
_source = _source_key


def _url_path(url: str) -> str:
    value = url if "://" in url else "https://" + url
    try:
        path = urllib.parse.urlsplit(value).path
    except ValueError:
        path = ""
    return urllib.parse.unquote(path)


def _terms(title: str, url: str) -> tuple[str, ...]:
    """Return up to twelve unique usable terms in first-occurrence order."""
    normalized = unicodedata.normalize("NFKC", f"{title} {_url_path(url)}").casefold()
    found: dict[str, int] = {}
    for match in _TOKEN.finditer(normalized):
        term = match.group(0)
        if term in _STOPWORDS:
            continue
        found.setdefault(term, match.start())
    return tuple(sorted(found, key=lambda term: (found[term], term))[:12])


def _fingerprint(title: str, url: str) -> str:
    value = " ".join(unicodedata.normalize("NFKC", title).casefold().split()) if title else url
    return _sha256_text(value)


def _companies(title: str, url: str) -> tuple[str, ...]:
    normalized = re.sub(
        r"[^a-z0-9]+",
        " ",
        unicodedata.normalize("NFKC", f"{title} {_url_path(url)}").casefold(),
    )
    normalized = " ".join(normalized.split())
    matches: list[str] = []
    for canonical, aliases in _COMPANY_ALIASES:
        for alias in aliases:
            alias_norm = re.sub(r"[^a-z0-9]+", " ", alias.casefold()).strip()
            if re.search(r"(?<![a-z0-9])" + re.escape(alias_norm) + r"(?![a-z0-9])", normalized):
                matches.append(canonical)
                break
    return tuple(matches)


def _load_edges() -> tuple[tuple[str, str, int], ...]:
    try:
        manifest = json.loads(_TOPOLOGY_PATH.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("fly_topology_unavailable") from exc
    edges = manifest.get("edges")
    population = manifest.get("population", {})
    if not isinstance(edges, list) or len(edges) != 127:
        raise RuntimeError("fly_topology_edge_count")
    if population.get("dnp01_total") != 2 or population.get("total_signed_synapses") != 1177:
        raise RuntimeError("fly_topology_population")
    parsed: list[tuple[str, str, int]] = []
    for edge in edges:
        if not isinstance(edge, dict):
            raise RuntimeError("fly_topology_edge_invalid")
        pre = str(edge.get("pre_root_id", ""))
        post = str(edge.get("post_root_id", ""))
        try:
            weight = int(edge["signed_synapse_count"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("fly_topology_edge_invalid") from exc
        parsed.append((pre, post, weight))
    if len({pre for pre, _, _ in parsed}) != 127:
        raise RuntimeError("fly_topology_pre_population")
    if sum(weight for _, _, weight in parsed) != 1177:
        raise RuntimeError("fly_topology_synapse_sum")
    return tuple(sorted(parsed, key=lambda edge: int(edge[0])))


_EDGES = _load_edges()
_PRESYNAPTIC_INDEX = {pre: index for index, (pre, _, _) in enumerate(_EDGES)}


class FlyV4:
    """Stateful Fly V4 processor for chronological raw-news chunks."""

    def __init__(self, config: FlyV4Config | None = None):
        self.config = config or FlyV4Config()
        if self.config.watch_ratio <= 0 or self.config.watch_ratio > 1:
            raise ValueError("watch_ratio_invalid")
        if self.config.signal_threshold <= 0 or self.config.normalization_constant <= 0:
            raise ValueError("fly_config_invalid")
        self._patterns: dict[tuple[str, str], _Pattern] = {}
        self._buffer: list[Mapping[str, Any]] = []
        self._tick_index = -1
        self._active_tick_id: str | None = None
        self._last_tick_time: _dt.datetime | None = None
        self._seen_record_ids: set[str] = set()
        self.last_candidate_count = 0
        self.last_omitted_count = 0

    @property
    def topology_edges(self) -> tuple[tuple[str, str, int], ...]:
        """Return the pinned direct edge list for focused verification."""
        return _EDGES

    def process_tick(self, chunk: Mapping[str, Any]) -> dict[str, Any]:
        """Consume one administrative chunk and return common v4 output."""
        if not isinstance(chunk, Mapping) or set(chunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        if type(chunk["final_chunk"]) is not bool:
            raise ValueError("chunk_final_invalid")
        tick_id = chunk["tick_id"]
        tick_time_raw = chunk["observed_at_utc"]
        if not isinstance(tick_id, str) or tick_id != tick_time_raw:
            raise ValueError("chunk_tick_identity_invalid")
        tick_time = _utc(tick_time_raw)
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
        discoveries = self._process_complete_tick(self._buffer, tick_id, tick_time, self._tick_index)
        self._buffer = []
        self._last_tick_time = tick_time
        self._active_tick_id = None
        return self._output(discoveries)

    def _validate_record(self, record: Any, tick_time: _dt.datetime) -> None:
        if not isinstance(record, Mapping) or set(record) != _RAW_KEYS:
            raise ValueError("record_shape_invalid")
        if any(not isinstance(record.get(key), str) for key in _RAW_KEYS - {"text"}):
            raise ValueError("record_value_invalid")
        if record.get("text") is not None:
            raise ValueError("record_text_invalid")
        record_id = record["record_id"]
        if not _HEX64.fullmatch(record_id) or record_id in self._seen_record_ids:
            raise ValueError("record_id_invalid")
        record_time = _utc(record["observed_at_utc"])
        if record_time > tick_time:
            raise ValueError("future_record")
        self._seen_record_ids.add(record_id)

    def _process_complete_tick(
        self,
        records: list[Mapping[str, Any]],
        tick_id: str,
        tick_time: _dt.datetime,
        tick: int,
    ) -> list[dict[str, Any]]:
        for record in records:
            terms = _terms(record["title"], record["url"])
            if not terms:
                continue
            pairs = {(term, term) for term in terms} if len(terms) == 1 else {
                (left, right)
                for index, left in enumerate(terms)
                for right in terms[index + 1 :]
            }
            # Lexical order is part of the frozen pattern identity.
            for a, b in sorted((tuple(sorted(pair)) for pair in pairs)):
                key = (a, b)
                pattern = self._patterns.get(key)
                if pattern is None:
                    pattern = _Pattern(a=a, b=b, discovery_id=_sha256_text(f"fly-pair|{a}|{b}"))
                    self._patterns[key] = pattern
                observation = _Observation(
                    record_id=record["record_id"],
                    observed_at_utc=record["observed_at_utc"],
                    observed_at=_utc(record["observed_at_utc"]),
                    source_key=_source_key(record["source"]),
                    title_fingerprint=_fingerprint(record["title"], record["url"]),
                    tick=tick,
                    companies=_companies(record["title"], record["url"]),
                )
                pattern.observations.append(observation)

        candidates: list[tuple[_Pattern, float, int, tuple[str, ...], list[str]]] = []
        for key, pattern in self._patterns.items():
            trailing = [item for item in pattern.observations if tick - 3 <= item.tick <= tick]
            fingerprints = {item.title_fingerprint for item in trailing}
            sources = {item.source_key for item in trailing if item.source_key}
            n_now, s_now = len(fingerprints), len(sources)
            pattern.n_by_tick[tick] = n_now
            pattern.s_by_tick[tick] = s_now
            prior_ticks = range(max(0, tick - 8), tick)
            b_n = sum(pattern.n_by_tick.get(index, 0) for index in prior_ticks) / max(1, len(tuple(prior_ticks)))
            prior_ticks = range(max(0, tick - 8), tick)
            b_s = sum(pattern.s_by_tick.get(index, 0) for index in prior_ticks) / max(1, len(tuple(prior_ticks)))
            previous_n = pattern.n_by_tick.get(tick - 1, 0)
            previous_n2 = pattern.n_by_tick.get(tick - 2, 0)
            previous_s = pattern.s_by_tick.get(tick - 1, 0)
            z_n = max(0.0, (n_now - b_n) / (b_n + 1.0))
            z_s = max(0.0, (s_now - b_s) / (b_s + 1.0))
            growth = max(0.0, n_now - previous_n) / (b_n + 1.0)
            acceleration = max(0.0, n_now - 2 * previous_n + previous_n2) / (b_n + 1.0)
            contraction = (
                max(0.0, previous_n - n_now) / (b_n + 1.0)
                + max(0.0, previous_s - s_now) / (b_s + 1.0)
            )
            amplitudes = {
                "count": z_n,
                "source": z_s,
                "growth": growth,
                "accel": acceleration,
            }
            neuron_activity: dict[int, float] = {}
            for channel, amplitude in amplitudes.items():
                channel_name = f"{channel}|{pattern.a}|{pattern.b}"
                neuron = int(_sha256_text(channel_name), 16) % 127
                activity = max(0.0, self.config.global_excitatory_gain * amplitude - self.config.global_inhibitory_gain * contraction / 4.0)
                neuron_activity[neuron] = neuron_activity.get(neuron, 0.0) + activity

            target_sums: dict[str, float] = {}
            for neuron, activity in neuron_activity.items():
                _, post, weight = _EDGES[neuron]
                target_sums[post] = target_sums.get(post, 0.0) + activity * weight
            y_values = [value / 1177.0 for value in target_sums.values()]
            while len(y_values) < 2:
                y_values.append(0.0)
            x = math.sqrt(y_values[0] ** 2 + y_values[1] ** 2)
            drive = 0.0 if x == 0.0 else x / (self.config.normalization_constant + x)
            pattern.state = self.config.state_decay * pattern.state + drive
            level = 2 if n_now and pattern.state >= self.config.signal_threshold else 0
            if n_now and pattern.state >= self.config.watch_ratio * self.config.signal_threshold:
                level = max(level, 1)
            evidence = self._evidence(pattern, tick)
            evidence_ids = tuple(item[0] for item in evidence)
            new_evidence = bool(set(evidence_ids) - pattern.emitted_support_ids)
            if level < pattern.emitted_level:
                continue
            if level > pattern.emitted_level or (level and new_evidence):
                confidence = min(1.0, pattern.state / (2.0 * self.config.signal_threshold))
                candidates.append((pattern, confidence, level, evidence_ids, [item[1] for item in evidence]))

        candidates.sort(key=lambda item: (-item[1], item[0].discovery_id))
        delivered: list[dict[str, Any]] = []
        for pattern, confidence, level, evidence_ids, companies in candidates[:32]:
            if not evidence_ids:
                continue
            selected_companies: list[str] = []
            for company_group in companies:
                for company in company_group:
                    if company not in selected_companies:
                        selected_companies.append(company)
            entities = [_display(value, 128) for value in selected_companies[:16]]
            for term in (pattern.a, pattern.b):
                display_term = _display(term, 128)
                if display_term not in entities and len(entities) < 16:
                    entities.append(display_term)
            if len(entities) < 1:
                entities = [_display(pattern.a, 128)] if pattern.a == pattern.b else [_display(pattern.a, 128), _display(pattern.b, 128)]
            first = pattern.first_detected_at_utc or tick_id
            state_name = "SIGNAL" if level == 2 else "WATCH"
            relation = f"{pattern.a} co-occurs with {pattern.b}"
            item = {
                    "state": state_name,
                    "discovery_id": pattern.discovery_id,
                    "label": _display(relation, 256),
                    "entities": entities,
                    "relation": _display(relation, 1024),
                    "evidence_record_ids": list(evidence_ids),
                    "confidence": confidence,
                    "first_detected_at_utc": first,
                }
            proposed = json.dumps(delivered + [item], ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            if len(proposed) + 1 > 32000:
                break
            delivered.append(item)
            pattern.emitted_level = max(pattern.emitted_level, level)
            if pattern.first_detected_at_utc is None:
                pattern.first_detected_at_utc = tick_id
            pattern.emitted_support_ids.update(evidence_ids)
        self.last_candidate_count = len(candidates)
        self.last_omitted_count = len(candidates) - len(delivered)
        return delivered

    @staticmethod
    def _evidence(pattern: _Pattern, tick: int) -> list[tuple[str, tuple[str, ...]]]:
        trailing = [item for item in pattern.observations if tick - 3 <= item.tick <= tick]
        representatives: dict[str, _Observation] = {}
        for item in trailing:
            prior = representatives.get(item.title_fingerprint)
            if prior is None or (item.observed_at, item.record_id) < (prior.observed_at, prior.record_id):
                representatives[item.title_fingerprint] = item
        recent = sorted(representatives.values(), key=lambda item: (-item.observed_at.timestamp(), item.record_id))[:64]
        recent.sort(key=lambda item: (item.observed_at, item.record_id))
        return [(item.record_id, item.companies) for item in recent]

    def _output(self, discoveries: list[dict[str, Any]]) -> dict[str, Any]:
        return {"private_state": self._private_state(), "discoveries": discoveries}

    def _private_state(self) -> str:
        summary: dict[str, Any] = {"tick_index": self._tick_index, "pattern_count": len(self._patterns), "patterns": []}
        for pattern in sorted(self._patterns.values(), key=lambda item: item.discovery_id):
            summary["patterns"].append(
                {
                    "id": pattern.discovery_id,
                    "u": round(pattern.state, 10),
                    "level": pattern.emitted_level,
                    "first": pattern.first_detected_at_utc,
                }
            )
        encoded = json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
        if len(encoded.encode("utf-8")) <= 6000:
            return encoded
        # The live object owns the complete histories; this bounded summary is
        # only the replay-visible private-state field required by the schema.
        summary["patterns"] = summary["patterns"][: max(0, len(summary["patterns"]) // 4)]
        encoded = json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
        while len(encoded.encode("utf-8")) > 6000 and summary["patterns"]:
            summary["patterns"].pop()
            encoded = json.dumps(summary, ensure_ascii=False, separators=(",", ":"))
        return encoded


__all__ = ["FlyV4", "FlyV4Config"]
