"""Fly angle discovery for raw headlines.

This contestant owns its event extraction, relationship memory, evidence
selection, and circuit routing.  It is intentionally a small deterministic
editorial triage system: the circuit supplies temporal salience, while the
frontend supplies a bounded set of generic event roles.  It does not import
the Code contestant's tokenizer, matrices, or statistics.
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
_CHUNK_KEYS = frozenset({"final_chunk", "observed_at_utc", "records", "tick_id"})
_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_WORD = re.compile(r"[a-z][a-z0-9]*(?:['-][a-z0-9]+)?")
_TITLE_TOKEN = re.compile(r"[a-z0-9]+")
_TOPOLOGY_PATH = (
    Path(__file__).resolve().parents[2]
    / "experiments"
    / "LAB-001-market-loom"
    / "manifests"
    / "flywire-v783-lplc2-gf.json"
)
_TOPOLOGY_SHA256 = "551dfb3d91a861afbbf795e699b22e25cae9f4aaec1cbf9675418dc06a0ae7ab"
_EXPECTED_POST_ROOTS = frozenset({"720575940622838154", "720575940632499757"})
_EXPECTED_POST_INDEX = {"720575940622838154": 57521, "720575940632499757": 109258}
_EXPECTED_POST_SYNapses = {"720575940622838154": 495, "720575940632499757": 682}
_EXPECTED_SOURCE_REFERENCE = {
    "commit": "26672e06427c12c61536ce1bd93dae7442944681",
    "connectome_bin_sha256": "778138556a1fb0c78c76bd46861f582fb5598c63465940c4ff8b6f5f31cd531e",
    "documented_primary_source": "https://codex.flywire.ai/api/download",
    "meta_json_sha256": "0125797a27e4f682a0cf2115248e855c74c83b1c68b34e93426b251dc7ccb1e6",
    "neurons_bin_sha256": "ec7c654f9119f4df62bc7ac7fbbbae1abcb8e70afa838ada1e0acffb17275dbd",
    "repository": "https://github.com/vaibhavkedarisetti/fruit-fly-lab",
}

_STOPWORDS = frozenset(
    "a an and are as at be been being by for from has have he her his in into is it its of on or that the their this to was were will with"
    .split()
)
_BRIDGE_STOPWORDS = frozenset(
    "over under about than then today now more less most least back out off further behind ahead between among also very during since until after before here how what why when where while which whether again next previous"
    .split()
)

# This is a generic vocabulary, not a list of dataset-derived relationships.
# Each rule requires two distinct event roles and is used only to make a
# bounded editorial hypothesis from raw headline text.
_ROLE_TERMS: dict[str, frozenset[str]] = {
    "earnings": frozenset("earnings revenue profit profits loss losses sales forecast guidance results quarter quarterly beat beats miss missed margin margins".split()),
    "stock_reaction": frozenset("stock stocks shares share price prices rally rallies rose rises rising fell falls falling gain gains gained drop drops dropped slump slumps slumped plunge plunges surge surged".split()),
    "regulation": frozenset("regulator regulators regulation regulators antitrust lawsuit lawsuits probe probes investigation investigates ban banned approval approved fines fine court agency authorities privacy".split()),
    "consumer_response": frozenset("consumer consumers household households housewives families shoppers shopping buyers demand adoption adopted users user spending purchases purchase behavior behaviour".split()),
    "production_constraint": frozenset("production factory factories supply shortage shortages constraint constrained capacity output manufacturing halted halt disruption disruptions".split()),
    "orders": frozenset("orders order bookings deliveries delivery backlog shipments shipment customers customer demand".split()),
    "layoffs": frozenset("layoffs laid jobs job workforce workers employees employee restructuring".split()),
    "investment": frozenset("investment investments funding fund capital expansion expands spending spend capex".split()),
    "competition": frozenset("competition competitor competitors rival rivals rivalry challenge challenged marketshare".split()),
    "product": frozenset("product products launch launches device devices app apps service services platform model models".split()),
    "adoption": frozenset("adoption adopted users user usage installs downloads subscribers subscription".split()),
    "commodity_price": frozenset("gold bullion silver copper oil commodity commodities metal metals".split()),
}

_ENTITY_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = tuple(
    (str(meta["legal_name"]), tuple(str(alias) for alias in (*meta["legal"], *meta["brand"])))
    for meta in ISSUERS.values()
)
_GENERIC_ENTITIES: dict[str, frozenset[str]] = {
    "gold": frozenset("gold bullion".split()),
    "oil": frozenset("oil crude petroleum".split()),
    "silver": frozenset("silver".split()),
    "copper": frozenset("copper".split()),
    "consumers": frozenset("consumer consumers household households housewives families shoppers buyers".split()),
}

_RELATION_CUES = frozenset(
    "after amid as because due following drives driven leads led response responds prompting prompts pressures pressure boosts boost cuts cutting hurts hurt raises raise lowers lower tied tie while".split()
)
_POSITIVE = frozenset("rise rises rose rising gain gains gained surge surged boost boosts beat beats growth grew strong stronger adoption".split())
_NEGATIVE = frozenset("fall falls fell falling drop drops dropped slump slumped loss losses miss missed weak weaker decline declined cut cuts shortage constraint constrained layoffs lawsuit ban fine fines".split())
_ROLE_ORDER = {name: index for index, name in enumerate(_ROLE_TERMS)}
_ROLE_LABELS = {
    "earnings": "ผลประกอบการ",
    "stock_reaction": "การตอบสนองของราคาหุ้น",
    "regulation": "กฎระเบียบหรือการกำกับดูแล",
    "consumer_response": "การตอบสนองของผู้บริโภค",
    "production_constraint": "ข้อจำกัดการผลิต",
    "orders": "คำสั่งซื้อหรือการส่งมอบ",
    "layoffs": "การเลิกจ้าง",
    "investment": "การลงทุน",
    "competition": "การแข่งขัน",
    "product": "ผลิตภัณฑ์หรือบริการ",
    "adoption": "การนำไปใช้",
    "commodity_price": "ราคาสินค้าโภคภัณฑ์",
}
_ROLE_PREDICATES: dict[str, frozenset[str]] = {
    "stock_reaction": frozenset("rally rallies rose rises rising fell falls falling gain gains gained drop drops dropped slump slumps slumped plunge plunges surge surged".split()),
    "regulation": frozenset("regulator regulators regulates regulation antitrust lawsuit lawsuits probes probe investigation investigates ban banned approval approved fines fine court agency authorities privacy".split()),
    "consumer_response": frozenset("buy buys bought adopt adopted adoption reduce reduces reduced cut cuts increase increases grew grows decline declined spend spending purchases purchase behavior behaviour demand".split()),
    "production_constraint": frozenset("shortage shortages constrain constrained constraint capacity halted halt disruption disruptions restrict restricted bottleneck bottlenecks".split()),
    "investment": frozenset("invest invests invested investment funding funded finance finances financed capital expansion expands spending spend capex".split()),
    "layoffs": frozenset("layoffs laid job jobs workforce workers employees employee restructuring".split()),
}
_ROLE_SUBJECTS: dict[str, frozenset[str]] = {
    "consumer_response": frozenset("consumer consumers household households housewives families shoppers shopping buyers users user".split()),
}
_ROLE_FORBIDDEN: dict[str, frozenset[str]] = {
    "stock_reaction": frozenset("buy buying bought holdings holding portfolio advice considering think thinking".split()),
    "investment": frozenset("stock stocks share shares holding holdings portfolio advice".split()),
}
_CHAIN_CONTEXT: dict[frozenset[str], frozenset[str]] = {
    frozenset(("production_constraint", "orders")): frozenset(("earnings", "investment", "product")),
    frozenset(("product", "regulation")): frozenset(("consumer_response", "adoption")),
    frozenset(("product", "adoption")): frozenset(("consumer_response", "regulation")),
    frozenset(("commodity_price", "consumer_response")): frozenset(("earnings", "orders")),
    frozenset(("earnings", "stock_reaction")): frozenset(("regulation", "competition", "investment")),
}
_TOPIC_STRICT_PAIRS = frozenset({
    frozenset(("product", "consumer_response")),
    frozenset(("product", "regulation")),
    frozenset(("product", "adoption")),
})


@dataclass(frozen=True)
class FlyAnglesV2Config:
    """Global circuit settings tuned on synthetic multi-event fixtures."""

    global_excitatory_gain: float = 2.75
    global_inhibitory_gain: float = 0.70
    state_decay: float = 0.68
    normalization_constant: float = 1.40
    signal_threshold: float = 0.08
    watch_ratio: float = 0.55
    history_ticks: int = 8
    max_discoveries: int = 128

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


@dataclass(frozen=True)
class _Event:
    record_id: str
    observed_at_utc: str
    observed_at: _dt.datetime
    source_key: str
    title: str
    title_fingerprint: str
    roles: tuple[str, ...]
    entities: tuple[str, ...]
    polarity: int
    explicit_relation: bool
    tick: int
    sequence: int


@dataclass
class _Relation:
    key: str
    left_role: str
    right_role: str
    left_events: list[_Event] = field(default_factory=list)
    right_events: list[_Event] = field(default_factory=list)
    context_events: list[_Event] = field(default_factory=list)
    state: float = 0.0
    emitted_level: int = 0
    first_detected_at_utc: str | None = None
    emitted_support_ids: set[str] = field(default_factory=set)
    n_by_tick: dict[int, int] = field(default_factory=dict)
    s_by_tick: dict[int, int] = field(default_factory=dict)
    last_signal_explicit: bool = False


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _utc(value: object) -> _dt.datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp_invalid")
    try:
        parsed = _dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc
    return parsed.replace(tzinfo=_dt.timezone.utc)


def _source(value: str) -> str:
    candidate = value if "://" in value else "https://" + value
    try:
        host = urllib.parse.urlsplit(candidate).hostname or ""
    except ValueError:
        return ""
    host = host.casefold().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    try:
        return host.encode("idna").decode("ascii")
    except UnicodeError:
        return ""


def _words(title: str, url: str) -> tuple[str, ...]:
    path = urllib.parse.unquote(urllib.parse.urlsplit(url if "://" in url else "https://" + url).path)
    normalized = unicodedata.normalize("NFKC", f"{title} {path}").casefold()
    seen: dict[str, None] = {}
    for match in _WORD.finditer(normalized):
        word = match.group(0).strip("'-")
        if len(word) >= 3 and word not in _STOPWORDS:
            seen.setdefault(word, None)
    return tuple(seen)


def _fingerprint(title: str) -> str:
    normalized_title = unicodedata.normalize("NFKC", title).casefold()
    normalized = " ".join(_TITLE_TOKEN.findall(normalized_title))
    return _sha(normalized)


def _match_entities(title: str, url: str, words: tuple[str, ...]) -> tuple[str, ...]:
    normalized = " " + " ".join(words) + " "
    found: list[str] = []
    for canonical, aliases in _ENTITY_ALIASES:
        for alias in aliases:
            alias_words = tuple(_WORD.findall(unicodedata.normalize("NFKC", alias).casefold()))
            if alias_words and " " + " ".join(alias_words) + " " in normalized:
                found.append(canonical)
                break
    for canonical, aliases in _GENERIC_ENTITIES.items():
        if any(word in aliases for word in words):
            found.append(canonical)
    return tuple(dict.fromkeys(found))


def _categorize(title: str, url: str) -> tuple[tuple[str, ...], tuple[str, ...], int, bool]:
    title_words = _words(title, "")
    words = _words(title, url)
    wordset = set(title_words)
    roles: list[str] = []
    for role, terms in _ROLE_TERMS.items():
        if not wordset & terms:
            continue
        predicates = _ROLE_PREDICATES.get(role)
        if predicates is not None and not wordset & predicates:
            continue
        subjects = _ROLE_SUBJECTS.get(role)
        if subjects is not None and not wordset & subjects:
            continue
        if wordset & _ROLE_FORBIDDEN.get(role, frozenset()):
            continue
        roles.append(role)
    entities = _match_entities(title, url, words)
    positive = len(wordset & _POSITIVE)
    negative = len(wordset & _NEGATIVE)
    polarity = 1 if positive > negative else -1 if negative > positive else 0
    explicit = len(roles) >= 2 and bool(
        re.search(r"\b(?:as|after|amid|because|due to|following|in response to|while|drives?|leads?|boosts?|cuts?)\b", title.casefold())
    )
    return roles, entities, polarity, explicit


def _fact_signature(event: _Event) -> str:
    """Keep separate concrete facts under one issuer/role relationship."""
    terms = _words(event.title, "")
    # Preserve the headline's factual nouns/verbs and polarity.  This keeps
    # "earnings beat" separate from "earnings loss" under one issuer while
    # the exact title fingerprint still suppresses duplicate copies.
    return f"{event.polarity}|{' '.join(terms[:8])}" or event.title_fingerprint[:16]


def _shared_anchor(left: _Event, right: _Event, left_role: str, right_role: str, *, same_event: bool) -> bool:
    if same_event or left.title_fingerprint == right.title_fingerprint:
        return True
    shared_entities = set(left.entities) & set(right.entities)
    if shared_entities and frozenset((left_role, right_role)) in _TOPIC_STRICT_PAIRS:
        return bool(_title_terms(left).intersection(_title_terms(right)))
    if shared_entities:
        return True
    # The owner-approved commodity/consumer example is a generic but
    # meaningful bridge: it still requires both a commodity and an affected
    # consumer group in the two headlines.
    commodity = "commodity_price" in left.roles or "commodity_price" in right.roles
    consumers = "consumer_response" in left.roles or "consumer_response" in right.roles
    if commodity and consumers and ("consumers" in left.entities or "consumers" in right.entities):
        return True
    return False


def _title_terms(event: _Event) -> set[str]:
    role_terms = set().union(*(terms for terms in _ROLE_TERMS.values()))
    generic_terms = set().union(*(terms for terms in _GENERIC_ENTITIES.values()))
    issuer_terms = set().union(*(_words(alias, "") for _, aliases in _ENTITY_ALIASES for alias in aliases))
    terms: set[str] = set()
    for token in _TITLE_TOKEN.findall(unicodedata.normalize("NFKC", event.title).casefold()):
        if token in _STOPWORDS or token in _BRIDGE_STOPWORDS or token in role_terms or token in generic_terms or token in issuer_terms:
            continue
        if token.isdigit() and 1900 <= int(token) <= 2100:
            continue
        # Headline morphology makes singular/plural variants comparable,
        # while mixed numeric product identifiers remain exact.
        stem = token[:-3] if token.endswith("ies") and len(token) > 5 else token[:-1] if token.endswith("s") and len(token) > 4 else token
        terms.add(stem)
    return terms


def _near_copy(left: _Event, right: _Event) -> bool:
    first, second = _title_terms(left), _title_terms(right)
    if not first or not second:
        return False
    first_numeric = {token for token in _TITLE_TOKEN.findall(left.title.casefold()) if any(char.isdigit() for char in token)}
    second_numeric = {token for token in _TITLE_TOKEN.findall(right.title.casefold()) if any(char.isdigit() for char in token)}
    if first_numeric or second_numeric:
        if first_numeric != second_numeric:
            return False
    return len(first & second) / max(1, len(first | second)) >= 0.7


def _load_edges(path: Path | None = None) -> tuple[tuple[str, str, int], ...]:
    topology_path = path or _TOPOLOGY_PATH
    try:
        raw = topology_path.read_bytes()
        payload = json.loads(raw.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("fly_topology_unavailable") from exc
    if path is None and hashlib.sha256(raw).hexdigest() != _TOPOLOGY_SHA256:
        raise RuntimeError("fly_topology_manifest_hash")
    if payload.get("dataset") != "FlyWire FAFB v783" or payload.get("kind") != "flywire_v783_lplc2_to_dnp01_manifest":
        raise RuntimeError("fly_topology_manifest_identity")
    if payload.get("source_reference") != _EXPECTED_SOURCE_REFERENCE:
        raise RuntimeError("fly_topology_source_reference")
    edges = payload.get("edges")
    population = payload.get("population", {})
    if not isinstance(edges, list) or len(edges) != 127:
        raise RuntimeError("fly_topology_edge_count")
    if population != {
        "all_direct_edges_excitatory": True,
        "direct_edges": 127,
        "dnp01_total": 2,
        "lplc2_direct_to_dnp01": 127,
        "lplc2_total": 210,
        "total_signed_synapses": 1177,
    }:
        raise RuntimeError("fly_topology_population")
    dnp01 = payload.get("dnp01")
    if not isinstance(dnp01, dict) or set(dnp01) != _EXPECTED_POST_ROOTS:
        raise RuntimeError("fly_topology_post_population")
    for post_root, expected_index in _EXPECTED_POST_INDEX.items():
        row = dnp01.get(post_root)
        if not isinstance(row, dict) or row.get("index") != expected_index or row.get("signed_synapses") != _EXPECTED_POST_SYNapses[post_root]:
            raise RuntimeError("fly_topology_post_metadata")
    parsed = []
    post_sums = {post_root: 0 for post_root in _EXPECTED_POST_ROOTS}
    for edge in edges:
        try:
            pre = str(edge["pre_root_id"])
            post = str(edge["post_root_id"])
            post_index = int(edge["post_index"])
            weight = int(edge["signed_synapse_count"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("fly_topology_edge_invalid") from exc
        if post not in _EXPECTED_POST_ROOTS or post_index != _EXPECTED_POST_INDEX[post] or weight <= 0:
            raise RuntimeError("fly_topology_edge_direction")
        post_sums[post] += weight
        parsed.append((pre, post, weight))
    if len({item[0] for item in parsed}) != 127 or sum(item[2] for item in parsed) != 1177:
        raise RuntimeError("fly_topology_invalid")
    if post_sums != _EXPECTED_POST_SYNapses:
        raise RuntimeError("fly_topology_post_weights")
    return tuple(sorted(parsed, key=lambda item: int(item[0])))


_EDGES = _load_edges()


class FlyAnglesV2:
    """Stateful raw-news relationship brief generator."""

    def __init__(self, config: FlyAnglesV2Config | Mapping[str, Any] | None = None):
        if config is None:
            self.config = FlyAnglesV2Config()
        elif isinstance(config, FlyAnglesV2Config):
            self.config = config
        elif isinstance(config, Mapping):
            self.config = FlyAnglesV2Config(**dict(config))
        else:
            raise TypeError("config_invalid")
        if not 0 < self.config.watch_ratio <= 1 or self.config.signal_threshold <= 0:
            raise ValueError("angle_config_invalid")
        if self.config.normalization_constant <= 0 or not 0 <= self.config.state_decay < 1:
            raise ValueError("angle_config_invalid")
        if self.config.max_discoveries < 1 or self.config.max_discoveries > 128:
            raise ValueError("max_discoveries_invalid")
        self._relations: dict[str, _Relation] = {}
        self._buffer: list[Mapping[str, Any]] = []
        self._tick_index = -1
        self._active_tick_id: str | None = None
        self._last_tick_time: _dt.datetime | None = None
        self._seen_record_ids: set[str] = set()
        self._seen_title_fingerprints: set[str] = set()
        self._events: list[_Event] = []
        self._ingest_sequence = 0
        self.last_candidate_count = 0
        self.last_omitted_count = 0

    @property
    def topology_edges(self) -> tuple[tuple[str, str, int], ...]:
        return _EDGES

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
        discoveries = self._process_complete_tick(self._buffer, tick_id, self._tick_index)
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

    def _event(self, record: Mapping[str, Any], tick: int, pending: list[_Event] | None = None) -> _Event | None:
        sequence = self._ingest_sequence
        self._ingest_sequence += 1
        roles, entities, polarity, explicit = _categorize(record["title"], record["url"])
        if not roles:
            return None
        fingerprint = _fingerprint(record["title"])
        if fingerprint in self._seen_title_fingerprints:
            return None
        candidate = _Event(
            record_id=record["record_id"], observed_at_utc=record["observed_at_utc"],
            observed_at=_utc(record["observed_at_utc"]), source_key=_source(record["source"]),
            title=record["title"], title_fingerprint=fingerprint, roles=roles,
            entities=entities, polarity=polarity, explicit_relation=explicit,
            tick=tick,
            sequence=sequence,
        )
        previous_events = [*self._events[-128:], *(pending or [])]
        for previous in reversed(previous_events):
            if tick - previous.tick > 3:
                break
            if candidate.roles != previous.roles or candidate.polarity != previous.polarity:
                continue
            if candidate.entities and previous.entities and not set(candidate.entities).intersection(previous.entities):
                continue
            if _near_copy(candidate, previous):
                return None
        self._seen_title_fingerprints.add(fingerprint)
        return candidate

    @staticmethod
    def _rule(left: str, right: str) -> str | None:
        pair = frozenset((left, right))
        rules = {
            frozenset(("earnings", "stock_reaction")): "earnings and stock reaction",
            frozenset(("regulation", "consumer_response")): "regulation and consumer response",
            frozenset(("production_constraint", "orders")): "production constraint and orders",
            frozenset(("layoffs", "investment")): "layoffs and investment",
            frozenset(("layoffs", "competition")): "layoffs and competition",
            frozenset(("product", "privacy")): "product and privacy",
            frozenset(("product", "adoption")): "product and adoption",
            frozenset(("commodity_price", "consumer_response")): "commodity prices and consumer behavior",
        }
        # privacy is represented by the regulation role in the frontend.
        if pair == frozenset(("product", "regulation")):
            return "product and privacy or regulation response"
        return rules.get(pair)

    def _process_complete_tick(self, records: list[Mapping[str, Any]], tick_id: str, tick: int) -> list[dict[str, Any]]:
        events: list[_Event] = []
        for record in records:
            event = self._event(record, tick, events)
            if event is not None:
                events.append(event)
        prior_events = list(self._events)
        self._events.extend(events)
        for event in events:
            for left_index, left_role in enumerate(event.roles):
                for right_role in event.roles[left_index + 1:]:
                    rule_name = self._rule(left_role, right_role)
                    if rule_name is not None:
                        self._add_relation(event, event, left_role, right_role, tick, same_event=True)
            prior = [item for item in prior_events if item.title_fingerprint != event.title_fingerprint and tick - 3 <= self._tick_of(item) <= tick]
            for left_role in event.roles:
                for right_role in sorted({role for other in prior for role in other.roles}):
                    if left_role == right_role or self._rule(left_role, right_role) is None:
                        continue
                    matches = [
                        other for other in prior
                        if right_role in other.roles
                        and _shared_anchor(event, other, left_role, right_role, same_event=False)
                    ]
                    if matches:
                        # Connect an event to the nearest causal fact.  This
                        # prevents one new headline from cross-producting all
                        # earlier facts for the same issuer.
                        other = max(matches, key=lambda value: (value.tick, value.observed_at, value.record_id))
                        self._add_relation(event, other, left_role, right_role, tick)
        # Preserve a small chain of additional facts on the same concrete
        # subject.  These become context_3+ evidence groups instead of
        # multiplying unrelated pairwise angles.
        for relation in self._relations.values():
            pair = frozenset((relation.left_role, relation.right_role))
            allowed_roles = _CHAIN_CONTEXT.get(pair, frozenset())
            pair_events = relation.left_events + relation.right_events
            subject_entities = set().union(*(event.entities for event in pair_events)) if pair_events else set()
            if not allowed_roles or not subject_entities:
                continue
            for event in events + prior_events:
                if event.title_fingerprint in {item.title_fingerprint for item in pair_events + relation.context_events}:
                    continue
                if not subject_entities.intersection(event.entities) or event.tick < tick - 3:
                    continue
                if not allowed_roles.intersection(event.roles):
                    continue
                if any(_near_copy(event, existing) for existing in pair_events + relation.context_events):
                    continue
                if not any(_title_terms(event).intersection(_title_terms(existing)) for existing in pair_events):
                    continue
                if not any(item.title_fingerprint == event.title_fingerprint for item in relation.context_events):
                    relation.context_events.append(event)
        candidates: list[tuple[_Relation, float, int, list[dict[str, Any]], bool]] = []
        for relation in self._relations.values():
            self._score_relation(relation, tick)
            evidence = self._evidence_groups(relation, tick)
            if not evidence or len({record_id for group in evidence for record_id in group["record_ids"]}) < 2:
                continue
            explicit = self._is_explicit(relation, evidence)
            level = 2 if explicit and relation.state >= self.config.signal_threshold else 1 if relation.state >= self.config.watch_ratio * self.config.signal_threshold else 0
            if level == 2 and not explicit:
                level = 1
            support_ids = {record_id for group in evidence for record_id in group["record_ids"]}
            if level == 0 or level < relation.emitted_level or (level == relation.emitted_level and not support_ids - relation.emitted_support_ids):
                continue
            confidence = min(0.99, relation.state / max(self.config.signal_threshold * 2.0, 1e-9))
            candidates.append((relation, confidence, level, evidence, explicit))
        candidates.sort(key=lambda item: (-item[1], item[0].key))
        delivered: list[dict[str, Any]] = []
        for relation, confidence, level, evidence, explicit in candidates[: self.config.max_discoveries]:
            support_ids = self._ordered_support_ids(relation, evidence)
            angle = self._angle(relation, evidence)
            first = relation.first_detected_at_utc or tick_id
            relation_kind = self._relationship_kind(relation, evidence)
            state = "SIGNAL" if level == 2 else "WATCH"
            item = {
                "state": state,
                "discovery_id": _sha("fly-angle-v2|" + relation.key),
                "label": angle,
                "entities": list(self._entities(relation)),
                "relation": angle,
                "evidence_record_ids": support_ids,
                "confidence": confidence,
                "first_detected_at_utc": first,
                "angle": angle,
                "relationship_kind": relation_kind,
                "evidence_groups": evidence,
                "writer_question": self._writer_question(relation, relation_kind, evidence),
                "why_newsworthy": self._why_newsworthy(relation, relation_kind, evidence),
                "signal_basis": self._signal_basis(relation, explicit, tick),
            }
            proposed = json.dumps(
                {"private_state": self._private_state(), "discoveries": delivered + [item]},
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
            if len(proposed) > 256000:
                break
            old_level = relation.emitted_level
            old_support = set(relation.emitted_support_ids)
            old_first = relation.first_detected_at_utc
            relation.emitted_level = max(relation.emitted_level, level)
            relation.emitted_support_ids.update(support_ids)
            if relation.first_detected_at_utc is None:
                relation.first_detected_at_utc = tick_id
            delivered.append(item)
            serialized = json.dumps(
                {"private_state": self._private_state(), "discoveries": delivered},
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
            if len(serialized) > 256000:
                relation.emitted_level = old_level
                relation.emitted_support_ids = old_support
                relation.first_detected_at_utc = old_first
                delivered.pop()
                break
        self.last_candidate_count = len(candidates)
        self.last_omitted_count = max(0, len(candidates) - len(delivered))
        return delivered

    def _add_relation(self, left: _Event, right: _Event, left_role: str, right_role: str, tick: int, *, same_event: bool = False) -> None:
        rule = self._rule(left_role, right_role)
        if rule is None:
            return
        if not _shared_anchor(left, right, left_role, right_role, same_event=same_event):
            return
        if _ROLE_ORDER.get(left_role, 999) > _ROLE_ORDER.get(right_role, 999):
            left_role, right_role = right_role, left_role
            left, right = right, left
        entities = ",".join(sorted(set(left.entities) | set(right.entities))) or "general"
        key = _sha(f"{left_role}|{right_role}|{entities}|{rule}|{_fact_signature(left)}|{_fact_signature(right)}")
        relation = self._relations.get(key)
        if relation is None:
            relation = _Relation(key=key, left_role=left_role, right_role=right_role)
            self._relations[key] = relation
        if not any(event.title_fingerprint == left.title_fingerprint for event in relation.left_events):
            relation.left_events.append(left)
        if not any(event.title_fingerprint == right.title_fingerprint for event in relation.right_events):
            relation.right_events.append(right)
        relation.last_signal_explicit = relation.last_signal_explicit or (left.explicit_relation or right.explicit_relation)

    @staticmethod
    def _tick_of(event: _Event) -> int:
        return event.tick

    def _score_relation(self, relation: _Relation, tick: int) -> None:
        events = {event.title_fingerprint: event for event in relation.left_events + relation.right_events + relation.context_events}
        recent = [event for event in events.values() if tick - 8 <= self._tick_of(event) <= tick]
        fingerprints = {event.title_fingerprint for event in recent}
        sources = {event.source_key for event in recent if event.source_key}
        n_now, s_now = len(fingerprints), len(sources)
        relation.n_by_tick[tick] = n_now
        relation.s_by_tick[tick] = s_now
        prior = [relation.n_by_tick.get(index, 0) for index in range(max(0, tick - self.config.history_ticks), tick)]
        prior_sources = [relation.s_by_tick.get(index, 0) for index in range(max(0, tick - self.config.history_ticks), tick)]
        baseline_n = sum(prior) / max(1, len(prior))
        baseline_s = sum(prior_sources) / max(1, len(prior_sources))
        previous_n = relation.n_by_tick.get(tick - 1, 0)
        previous_n2 = relation.n_by_tick.get(tick - 2, 0)
        z_n = max(0.0, (n_now - baseline_n) / (baseline_n + 1.0))
        z_s = max(0.0, (s_now - baseline_s) / (baseline_s + 1.0))
        growth = max(0.0, n_now - previous_n) / (baseline_n + 1.0)
        acceleration = max(0.0, n_now - 2 * previous_n + previous_n2) / (baseline_n + 1.0)
        contraction = max(0.0, previous_n - n_now) / (baseline_n + 1.0)
        amplitudes = {"count": z_n, "source": z_s, "growth": growth, "accel": acceleration}
        neuron_activity: dict[int, float] = {}
        for channel, amplitude in amplitudes.items():
            neuron = int(_sha(f"{channel}|{relation.key}"), 16) % 127
            activity = max(0.0, self.config.global_excitatory_gain * amplitude - self.config.global_inhibitory_gain * contraction / 4)
            neuron_activity[neuron] = neuron_activity.get(neuron, 0.0) + activity
        target_sums: dict[str, float] = {}
        for neuron, activity in neuron_activity.items():
            _, post, weight = _EDGES[neuron]
            target_sums[post] = target_sums.get(post, 0.0) + activity * weight
        ys = list(target_sums.values())[:2]
        ys.extend([0.0] * (2 - len(ys)))
        x = math.sqrt(ys[0] ** 2 + ys[1] ** 2) / 1177.0
        drive = x / (self.config.normalization_constant + x) if x else 0.0
        relation.state = self.config.state_decay * relation.state + drive

    def _evidence_groups(self, relation: _Relation, tick: int) -> list[dict[str, Any]]:
        def pick(events: list[_Event]) -> list[_Event]:
            unique: dict[str, _Event] = {}
            for event in events:
                if tick - 8 <= event.tick <= tick:
                    unique.setdefault(event.title_fingerprint, event)
            return list(unique.values())[:4]
        left, right = pick(relation.left_events), pick(relation.right_events)
        if relation.left_role == relation.right_role:
            return []
        if not left or not right:
            return []
        # A same headline may carry both roles, but it cannot prove a
        # relationship on its own.  Pick two distinct headlines first, then
        # retain only disjoint IDs in each support group.
        selected_left = left[0]
        selected_right = next((event for event in right if event.title_fingerprint != selected_left.title_fingerprint), None)
        if selected_right is None:
            selected_right = right[0]
            selected_left = next((event for event in left if event.title_fingerprint != selected_right.title_fingerprint), None)
        if selected_left is None or selected_left.title_fingerprint == selected_right.title_fingerprint:
            return []
        groups = [
            {"role": "left", "summary": selected_left.title, "record_ids": [selected_left.record_id]},
            {"role": "right", "summary": selected_right.title, "record_ids": [selected_right.record_id]},
        ]
        used = {selected_left.title_fingerprint, selected_right.title_fingerprint}
        for event in sorted(relation.context_events, key=lambda value: value.sequence):
            if event.title_fingerprint in used:
                continue
            groups.append(
                {"role": f"context_{len(groups) + 1}", "summary": event.title, "record_ids": [event.record_id]}
            )
            used.add(event.title_fingerprint)
        return groups

    @staticmethod
    def _ordered_support_ids(relation: _Relation, evidence: list[dict[str, Any]]) -> list[str]:
        wanted = {record_id for group in evidence for record_id in group["record_ids"]}
        events = sorted(
            (event for event in relation.left_events + relation.right_events + relation.context_events if event.record_id in wanted),
            key=lambda event: event.sequence,
        )
        return list(dict.fromkeys(event.record_id for event in events))

    @staticmethod
    def _is_explicit(relation: _Relation, evidence: list[dict[str, Any]]) -> bool:
        # Context groups are inferred composition.  The core headline may be
        # explicit, but the complete multi-event angle is not a reported
        # direct link and must remain WATCH/POSSIBLE_LINK.
        if len(evidence) > 2:
            return False
        ids = {record_id for group in evidence for record_id in group["record_ids"]}
        return any(
            event.explicit_relation
            and event.record_id in ids
            and relation.left_role in event.roles
            and relation.right_role in event.roles
            for event in relation.left_events + relation.right_events + relation.context_events
        )

    def _relationship_kind(self, relation: _Relation, evidence: list[dict[str, Any]]) -> str:
        if len(evidence) > 2:
            return "POSSIBLE_LINK"
        if self._is_explicit(relation, evidence):
            return "DIRECT_LINK"
        left = next((event for event in relation.left_events if event.title == evidence[0]["summary"]), None)
        right = next((event for event in relation.right_events if event.title == evidence[1]["summary"]), None)
        if left and right and left.polarity and right.polarity and left.polarity != right.polarity:
            return "CONTRAST"
        if left and right and left.polarity and left.polarity == right.polarity:
            return "SHARED_TREND"
        return "POSSIBLE_LINK"

    @staticmethod
    def _clip(value: str, limit: int) -> str:
        return value if len(value) <= limit else value[: max(0, limit - 1)] + "…"

    @staticmethod
    def _angle(relation: _Relation, evidence: list[dict[str, Any]]) -> str:
        left = _ROLE_LABELS.get(relation.left_role, relation.left_role)
        right = _ROLE_LABELS.get(relation.right_role, relation.right_role)
        summaries = " / ".join(group["summary"] for group in evidence)
        text = f"{left} -> {right}: {summaries}"
        return FlyAnglesV2._clip(text, 500)

    @staticmethod
    def _entities(relation: _Relation) -> tuple[str, ...]:
        return tuple(dict.fromkeys(event_entity for event in relation.left_events + relation.right_events + relation.context_events for event_entity in event.entities))[:16]

    @staticmethod
    def _writer_question(relation: _Relation, kind: str, evidence: list[dict[str, Any]]) -> str:
        entities = FlyAnglesV2._entities(relation)
        subject = ", ".join(entities) if entities else "หัวข้อที่ระบุในข่าว"
        left = _ROLE_LABELS.get(relation.left_role, relation.left_role)
        right = _ROLE_LABELS.get(relation.right_role, relation.right_role)
        facts = " ; ".join(f"‘{group['summary']}’" for group in evidence)
        return FlyAnglesV2._clip(
            f"ผู้เขียนควรตรวจสอบว่า {subject} เชื่อม {left} กับ {right} อย่างไร จากหัวข่าว {facts} และผลต่อผู้ได้รับผลกระทบหรืออุปสงค์คืออะไร ({kind})",
            1000,
        )

    @staticmethod
    def _why_newsworthy(relation: _Relation, kind: str, evidence: list[dict[str, Any]]) -> str:
        entities = ", ".join(FlyAnglesV2._entities(relation)) or "หัวข้อร่วม"
        left = _ROLE_LABELS.get(relation.left_role, relation.left_role)
        right = _ROLE_LABELS.get(relation.right_role, relation.right_role)
        facts = " ; ".join(f"‘{group['summary']}’" for group in evidence)
        return FlyAnglesV2._clip(
            f"หัวข่าวหลายเหตุการณ์เกี่ยวกับ {entities} ชี้ความเชื่อมโยงระหว่าง {left} กับ {right} ซึ่งอาจเปลี่ยนความเข้าใจเรื่องผู้ได้รับผลกระทบ อุปสงค์ หรือการแข่งขัน: {facts} ({kind})",
            1000,
        )

    @staticmethod
    def _signal_basis(relation: _Relation, explicit: bool, tick: int) -> str:
        return f"causal_history=count:{relation.n_by_tick.get(tick, 0)},sources:{relation.s_by_tick.get(tick, 0)},explicit_relation:{str(explicit).lower()}"

    def _private_state(self) -> str:
        # The common transport contract bounds private state at 6 KB.  Keep
        # the full relation count and causal counters, then include as many
        # deterministic summaries as fit without repeatedly re-serializing a
        # shrinking JSON document.
        base = {
            "tick_index": self._tick_index,
            "relation_count": len(self._relations),
            "relations": [],
        }
        encoded = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
        for relation in sorted(self._relations.values(), key=lambda value: value.key):
            summary = {
                "id": relation.key,
                "left_role": relation.left_role,
                "right_role": relation.right_role,
                "state": round(relation.state, 10),
                "level": relation.emitted_level,
                "first": relation.first_detected_at_utc,
                "n_by_tick": relation.n_by_tick,
                "s_by_tick": relation.s_by_tick,
                "left_record_ids": [event.record_id for event in relation.left_events],
                "right_record_ids": [event.record_id for event in relation.right_events],
                "context_record_ids": [event.record_id for event in relation.context_events],
            }
            candidate = dict(base)
            candidate["relations"] = [*base["relations"], summary]
            candidate["omitted_relations"] = max(0, len(self._relations) - len(candidate["relations"]))
            candidate_encoded = json.dumps(candidate, ensure_ascii=False, separators=(",", ":"))
            if len(candidate_encoded.encode("utf-8")) > 6000:
                base["omitted_relations"] = len(self._relations) - len(base["relations"])
                encoded = json.dumps(base, ensure_ascii=False, separators=(",", ":"))
                break
            base = candidate
            encoded = candidate_encoded
        return encoded

    def _output(self, discoveries: list[dict[str, Any]]) -> dict[str, Any]:
        private_state = self._private_state()
        output = {"private_state": private_state, "discoveries": discoveries}
        while len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 256000 and output["discoveries"]:
            output["discoveries"].pop()
        return output


__all__ = ["FlyAnglesV2", "FlyAnglesV2Config"]
