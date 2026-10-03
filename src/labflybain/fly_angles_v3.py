"""Fly angle discovery V3 for the raw headline arena.

V3 owns the complete raw-title frontend.  It does not consume a referee
matrix, Code output, an LLM hint, or a candidate pair list.  The only shared
implementation dependency is the frozen FlyWire V783 topology loader and
edge arithmetic from :mod:`fly_angles_v2`; the 127 pre-neuron / 1,177
synapse topology is checked by that module before it is used here.

The frontend makes bounded event objects from generic lexical rules, then
forms one nearest grounded bridge per compatible role pair.  A FlyWire
attention score controls relation state, ranking, and the emission threshold.
This is a development tuner, not a holdout runner.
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
from typing import Any, Mapping

from .fly_angles_v2 import _EDGES as _FROZEN_FLYWIRE_EDGES


_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_WORD = re.compile(r"[a-z][a-z0-9]*(?:['-][a-z0-9]+)?")
_TITLE_TOKEN = re.compile(r"[a-z0-9]+")
_CHUNK_KEYS = frozenset({"final_chunk", "observed_at_utc", "records", "tick_id"})
_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_STOP = frozenset(
    "a an and are as at be been being by for from has have he her his in into is it its of on or that the their this to was were will with how why what when where while after before amid over under than then today now more less most least back out off further ahead between among also very during since until next previous says said say".split()
)

# Generic rules are deliberately broad enough to work beyond the ten issuers
# in the LAB-001 source registry.  These names are vocabulary, not feed
# records or expected answers.
_ACTOR_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Alphabet", ("alphabet", "google")), ("Amazon", ("amazon",)),
    ("Apple", ("apple",)), ("Baidu", ("baidu",)), ("Boeing", ("boeing",)),
    ("Airbus", ("airbus",)), ("AMD", ("amd",)), ("Intel", ("intel",)),
    ("Nvidia", ("nvidia",)), ("Microsoft", ("microsoft",)), ("Meta", ("meta", "facebook")),
    ("Samsung", ("samsung",)), ("Xiaomi", ("xiaomi",)), ("Alibaba", ("alibaba",)),
    ("Walmart", ("walmart",)), ("Disney", ("disney",)), ("Netflix", ("netflix",)),
    ("Tesla", ("tesla",)), ("Visa", ("visa",)), ("Mastercard", ("mastercard",)),
    ("FedEx", ("fedex",)), ("Delta", ("delta",)), ("United Airlines", ("united airlines",)),
    ("Alaska Airlines", ("alaska airlines",)), ("Akasa Air", ("akasa",)),
    ("Avolon", ("avolon",)), ("Micron", ("micron",)), ("AT&T", ("at&t", "att")),
    ("Gilead", ("gilead",)), ("CFM", ("cfm",)), ("GE", ("ge", "general electric")),
    ("T-Mobile", ("t-mobile", "tmobile")), ("Uber", ("uber",)), ("Berkshire Hathaway", ("berkshire",)),
)
_ACTOR_TERMS = frozenset(alias for _, aliases in _ACTOR_ALIASES for alias in aliases)

_ROLE_TERMS: dict[str, frozenset[str]] = {
    "earnings": frozenset("earnings revenue profit profits loss losses sales forecast guidance results quarter quarterly beat beats miss missed margin margins outlook financial report reports".split()),
    "stock_reaction": frozenset("stock stocks shares share price prices rally rallies rose rises rising fell falls falling gain gains gained drop drops dropped slump slumps slumped plunge plunges surge surged tumble".split()),
    "regulation": frozenset("regulator regulators regulation antitrust lawsuit lawsuits probe probes inquiry investigation investigates ban banned approval approved clearance fines fine court agency authorities privacy compliance".split()),
    "consumer_response": frozenset("consumer consumers household households families shoppers shopping buyers demand adoption adopted users user spending purchases purchase behavior behaviour bookings passenger passengers travelers".split()),
    "production_constraint": frozenset("production factory factories supply shortage shortages constraint constrained capacity output manufacturing halted halt disruption disruptions bottleneck bottlenecks grounded grounding recall".split()),
    "orders": frozenset("orders order bookings deliveries delivery backlog shipments shipment customers customer demand".split()),
    "layoffs": frozenset("layoffs laid jobs job workforce workers employees employee restructuring cuts cutting".split()),
    "investment": frozenset("investment investments funding fund capital expansion expands spending spend capex".split()),
    "competition": frozenset("competition competitor competitors rival rivals rivalry challenge challenged marketshare behind race".split()),
    "product": frozenset("product products launch launches device devices app apps service services platform model models browser chrome phone smartphone aircraft airplane jet engine".split()),
    "adoption": frozenset("adoption adopted usage installs downloads subscribers subscription users".split()),
    "commodity_price": frozenset("gold bullion silver copper oil crude petroleum commodity commodities metal metals inflation".split()),
    "partnership": frozenset("partner partnership partners collaboration collaborates alliance joint deal agreement".split()),
    "pricing": frozenset("price pricing prices costs cost tariff tariffs fee fees discount discounts".split()),
    "transport_disruption": frozenset("flight flights airline airlines aviation airport aircraft grounded delays delay cancellation cancellations wheel takeoff".split()),
    "workforce": frozenset("workers employees labor labour union unions hiring jobs".split()),
}
_ROLE_ORDER = {role: index for index, role in enumerate(_ROLE_TERMS)}
_ROLE_LABELS = {
    "earnings": "ผลประกอบการ", "stock_reaction": "การตอบสนองของราคาหุ้น",
    "regulation": "การกำกับดูแล", "consumer_response": "การตอบสนองของผู้บริโภค",
    "production_constraint": "ข้อจำกัดการผลิต", "orders": "คำสั่งซื้อหรือการส่งมอบ",
    "layoffs": "การเลิกจ้าง", "investment": "การลงทุน", "competition": "การแข่งขัน",
    "product": "ผลิตภัณฑ์หรือบริการ", "adoption": "การนำไปใช้", "commodity_price": "ราคาสินค้าโภคภัณฑ์",
    "partnership": "ความร่วมมือ", "pricing": "ราคา", "transport_disruption": "การขนส่งสะดุด",
    "workforce": "แรงงาน",
}
_PREDICATES: dict[str, frozenset[str]] = {
    "stock_reaction": frozenset("rally rallies rose rises rising fell falls falling gain gains gained drop drops dropped slump slumps slumped plunge plunges surge surged tumble".split()),
    "regulation": frozenset("regulator regulators regulation antitrust lawsuit lawsuits probe probes inquiry investigation investigates ban banned approval approved clearance fines fine court agency authorities privacy compliance".split()),
    "consumer_response": frozenset("buy buys bought adopt adopted adoption reduce reduces reduced cut cuts increase increases grew grows decline declined spend spending purchases purchase behavior behaviour demand bookings passenger passengers travelers".split()),
    "production_constraint": frozenset("shortage shortages constrain constrained constraint capacity halted halt disruption disruptions restrict restricted bottleneck bottlenecks grounded grounding recall".split()),
    "investment": frozenset("invest invests invested investment funding funded finance finances financed capital expansion expands spending spend capex".split()),
    "layoffs": frozenset("layoffs laid job jobs workforce workers employees employee restructuring cuts cutting".split()),
    "partnership": frozenset("partner partnership partners collaboration collaborates alliance joint deal agreement".split()),
}
_SUBJECTS = {"consumer_response": frozenset("consumer consumers household households families shoppers shopping buyers users user passenger passengers travelers airlines".split())}
_FORBIDDEN = {
    "stock_reaction": frozenset("buy buying bought holdings holding portfolio advice considering think thinking".split()),
    "investment": frozenset("stock stocks share shares holding holdings portfolio advice".split()),
}
_PAIR_RULES: dict[frozenset[str], str] = {
    frozenset(("earnings", "stock_reaction")): "earnings and stock reaction",
    frozenset(("earnings", "orders")): "earnings and demand",
    frozenset(("regulation", "consumer_response")): "regulation and affected users",
    frozenset(("production_constraint", "orders")): "capacity and orders",
    frozenset(("production_constraint", "consumer_response")): "capacity and customer impact",
    frozenset(("layoffs", "investment")): "workforce and investment",
    frozenset(("layoffs", "competition")): "workforce and competition",
    frozenset(("product", "regulation")): "product and regulatory response",
    frozenset(("product", "adoption")): "product and adoption",
    frozenset(("product", "consumer_response")): "product and customers",
    frozenset(("product", "partnership")): "product and partnership",
    frozenset(("commodity_price", "consumer_response")): "commodity prices and consumers",
    frozenset(("commodity_price", "pricing")): "commodity prices and pricing",
    frozenset(("competition", "stock_reaction")): "competition and valuation",
    frozenset(("partnership", "adoption")): "partnership and adoption",
    frozenset(("transport_disruption", "orders")): "transport disruption and delivery",
    frozenset(("transport_disruption", "consumer_response")): "transport disruption and passengers",
    frozenset(("pricing", "consumer_response")): "pricing and customers",
    frozenset(("workforce", "consumer_response")): "workforce and customers",
}
_STRONG_CROSS_ACTOR = frozenset((
    frozenset(("production_constraint", "orders")), frozenset(("production_constraint", "consumer_response")),
    frozenset(("competition", "product")), frozenset(("partnership", "adoption")),
    frozenset(("transport_disruption", "orders")),
))
_OBJECT_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("737 MAX", ("737 max", "max 8", "max 9", "max 10")), ("aircraft", ("aircraft", "airplane", "jet", "flight")),
    ("chip", ("chip", "chips", "semiconductor", "processor", "cpu", "gpu")), ("AI", ("ai", "artificial intelligence")),
    ("browser", ("chrome", "browser")), ("phone", ("phone", "smartphone", "galaxy", "pixel")),
    ("engine", ("engine", "cfm leap", "leap")), ("cloud", ("cloud",)), ("streaming", ("streaming", "linear")),
    ("app", ("app", "apps", "application")), ("EV", ("ev", "electric vehicle", "electric car")),
    ("oil", ("oil", "crude", "petroleum")), ("gold", ("gold", "bullion")), ("silver", ("silver",)),
    ("copper", ("copper",)), ("semiconductor", ("semiconductor", "semiconductors")),
)
_BROAD_OBJECTS = frozenset({"AI", "aircraft", "app", "chip", "phone"})
_AFFECTED = {
    "consumer_response": "consumers and households", "orders": "customers and buyers",
    "production_constraint": "customers and downstream suppliers", "transport_disruption": "passengers and airlines",
    "layoffs": "workers and local communities", "investment": "investors and capital providers",
    "stock_reaction": "shareholders and investors", "regulation": "customers, regulators, and affected users",
    "adoption": "users and developers", "pricing": "customers and suppliers",
    "competition": "rivals and their customers", "partnership": "partners and end users",
    "earnings": "investors and customers", "product": "users and customers", "workforce": "workers and customers",
    "commodity_price": "buyers and producers",
}


@dataclass(frozen=True)
class FlyAnglesV3Config:
    global_excitatory_gain: float = 3.2
    global_inhibitory_gain: float = 0.65
    state_decay: float = 0.62
    normalization_constant: float = 1.25
    signal_threshold: float = 0.13
    watch_ratio: float = 0.48
    history_ticks: int = 8
    max_discoveries: int = 128
    bridge_window_ticks: int = 6
    # Compatibility field; V3 keeps all genuine context until transport
    # limits or event identity make it impossible to add more.
    max_context_groups: int = 3


@dataclass(frozen=True)
class _Event:
    record_id: str
    observed_at_utc: str
    observed_at: _dt.datetime
    source_key: str
    title: str
    fingerprint: str
    roles: tuple[str, ...]
    actors: tuple[str, ...]
    objects: tuple[str, ...]
    topics: frozenset[str]
    affected: tuple[str, ...]
    polarity: int
    explicit: bool
    tick: int
    sequence: int


@dataclass
class _Relation:
    key: str
    left_role: str
    right_role: str
    bridge_kind: str
    bridge_value: str
    left_events: list[_Event] = field(default_factory=list)
    right_events: list[_Event] = field(default_factory=list)
    context_events: list[_Event] = field(default_factory=list)
    state: float = 0.0
    emitted_level: int = 0
    emitted_support_ids: set[str] = field(default_factory=set)
    first_detected_at_utc: str | None = None
    n_by_tick: dict[int, int] = field(default_factory=dict)
    s_by_tick: dict[int, int] = field(default_factory=dict)


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _utc(value: object) -> _dt.datetime:
    if not isinstance(value, str):
        raise ValueError("timestamp_invalid")
    try:
        return _dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=_dt.timezone.utc)
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc


def _words(value: str) -> tuple[str, ...]:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    seen: dict[str, None] = {}
    for match in _WORD.finditer(normalized):
        token = match.group(0).strip("'-")
        if len(token) >= 3 and token not in _STOP:
            seen.setdefault(token, None)
    return tuple(seen)


def _source(value: str) -> str:
    candidate = value if "://" in value else "https://" + value
    try:
        host = urllib.parse.urlsplit(candidate).hostname or ""
    except ValueError:
        return ""
    host = host.casefold().rstrip(".")
    return host[4:] if host.startswith("www.") else host


def _title_fingerprint(title: str) -> str:
    return _sha(" ".join(_TITLE_TOKEN.findall(unicodedata.normalize("NFKC", title).casefold())))


def _stem(token: str) -> str:
    if token.endswith("ies") and len(token) > 5:
        return token[:-3] + "y"
    if token.endswith("s") and len(token) > 4 and not token.endswith("ss"):
        return token[:-1]
    return token


def _topic_terms(title: str) -> frozenset[str]:
    role_terms = set().union(*_ROLE_TERMS.values())
    issuer_terms = set(_ACTOR_TERMS)
    generic = set().union(*(set(aliases) for _, aliases in _OBJECT_ALIASES))
    terms = set()
    for token in _TITLE_TOKEN.findall(unicodedata.normalize("NFKC", title).casefold()):
        if token in _STOP or token in role_terms or token in issuer_terms or token in generic or token.isdigit():
            continue
        if len(token) >= 4:
            terms.add(_stem(token))
    return frozenset(terms)


def _near_copy(left: _Event, right: _Event) -> bool:
    first, second = set(left.topics), set(right.topics)
    if not first or not second:
        return False
    numbers_left = {t for t in _TITLE_TOKEN.findall(left.title.casefold()) if any(c.isdigit() for c in t)}
    numbers_right = {t for t in _TITLE_TOKEN.findall(right.title.casefold()) if any(c.isdigit() for c in t)}
    if numbers_left != numbers_right:
        return False
    return len(first & second) / max(1, len(first | second)) >= 0.72


def _actors(title: str) -> tuple[str, ...]:
    text = " " + unicodedata.normalize("NFKC", title).casefold() + " "
    found: list[str] = []
    for canonical, aliases in _ACTOR_ALIASES:
        for alias in aliases:
            pattern = r"(?<![a-z0-9])" + re.escape(alias.casefold()) + r"(?![a-z0-9])"
            if re.search(pattern, text):
                found.append(canonical)
                break
    return tuple(dict.fromkeys(found))


def _objects(title: str) -> tuple[str, ...]:
    text = " " + unicodedata.normalize("NFKC", title).casefold() + " "
    found: list[str] = []
    for canonical, aliases in _OBJECT_ALIASES:
        if any(re.search(r"(?<![a-z0-9])" + re.escape(alias.casefold()) + r"(?![a-z0-9])", text) for alias in aliases):
            found.append(canonical)
    return tuple(dict.fromkeys(found))


def _categorize(title: str, url: str = "") -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], frozenset[str], tuple[str, ...], int, bool]:
    words = set(_words(title))
    roles: list[str] = []
    for role, terms in _ROLE_TERMS.items():
        if not words.intersection(terms):
            continue
        predicates = _PREDICATES.get(role)
        if predicates is not None and not words.intersection(predicates):
            continue
        subjects = _SUBJECTS.get(role)
        if subjects is not None and not words.intersection(subjects):
            continue
        if words.intersection(_FORBIDDEN.get(role, frozenset())):
            continue
        roles.append(role)
    actors = _actors(title)
    objects = _objects(title)
    topics = _topic_terms(title)
    affected = tuple(sorted({party for role in roles if (party := _AFFECTED.get(role))}))
    positive = len(words.intersection(frozenset("rise rises rose rising gain gains gained surge surged boost boosts beat beats growth grew strong stronger adoption".split())))
    negative = len(words.intersection(frozenset("fall falls fell falling drop drops dropped slump slumped loss losses miss missed weak weaker decline declined cut cuts shortage constraint constrained layoffs lawsuit ban fine fines grounded disruption".split())))
    polarity = 1 if positive > negative else -1 if negative > positive else 0
    explicit = len(roles) >= 2 and bool(re.search(r"\b(?:as|after|amid|because|due to|following|in response to|while|drives?|leads?|boosts?|cuts?|over)\b", title.casefold()))
    return tuple(roles), actors, objects, topics, affected, polarity, explicit


def _pair_roles(left: _Event, right: _Event) -> tuple[str, str] | None:
    for left_role in left.roles:
        for right_role in right.roles:
            if left_role == right_role:
                continue
            if frozenset((left_role, right_role)) in _PAIR_RULES:
                return tuple(sorted((left_role, right_role), key=lambda role: _ROLE_ORDER[role]))
    return None


def _bridge(left: _Event, right: _Event, pair: tuple[str, str]) -> tuple[str, str] | None:
    common_actors = tuple(sorted(set(left.actors) & set(right.actors)))
    common_objects = tuple(sorted(set(left.objects) & set(right.objects)))
    common_topics = tuple(sorted(set(left.topics) & set(right.topics)))
    if common_actors:
        # Same actor alone is acceptable for strong market/report pairs, but
        # product/regulation and product/adoption need a concrete object/topic.
        if pair in {("product", "adoption"), ("product", "regulation"), ("product", "consumer_response")} and not (common_objects or common_topics):
            return None
        return "actor", common_actors[0]
    if common_objects:
        if common_objects[0] in _BROAD_OBJECTS and not common_topics:
            return None
        if pair in _STRONG_CROSS_ACTOR or left.actors or right.actors:
            return "object", common_objects[0]
    if common_topics and pair in _STRONG_CROSS_ACTOR:
        return "topic", common_topics[0]
    if ("commodity_price" in pair and "consumer_response" in pair) and ("gold" in left.objects + right.objects or "oil" in left.objects + right.objects):
        return "market", "commodity-to-consumer"
    return None


def _event_signature(event: _Event) -> str:
    """Compact semantic identity used to suppress renamed duplicate cards."""
    actors = ",".join(event.actors[:3])
    objects = ",".join(event.objects[:3])
    topics = ",".join(sorted(event.topics)[:5])
    return f"{actors}|{objects}|{topics}|{event.polarity}|{event.roles[0]}"


def _fact_clause(event: _Event) -> str:
    actor = ", ".join(event.actors[:3]) or "the named actor"
    objects = ", ".join(event.objects[:3])
    subject = f" about {objects}" if objects else ""
    return f"{actor}{subject}: ‘{event.title}’"


def _clip(value: str, limit: int) -> str:
    return value if len(value) <= limit else value[: max(0, limit - 1)] + "…"


class FlyAnglesV3:
    """Stateful raw-news angle generator with FlyWire-controlled attention."""

    def __init__(self, config: FlyAnglesV3Config | Mapping[str, Any] | None = None):
        if config is None:
            self.config = FlyAnglesV3Config()
        elif isinstance(config, FlyAnglesV3Config):
            self.config = config
        elif isinstance(config, Mapping):
            self.config = FlyAnglesV3Config(**dict(config))
        else:
            raise TypeError("angle_config_invalid")
        if not (0 < self.config.watch_ratio <= 1) or self.config.signal_threshold <= 0:
            raise ValueError("angle_config_invalid")
        if not (0 <= self.config.state_decay < 1) or self.config.normalization_constant <= 0:
            raise ValueError("angle_config_invalid")
        if not 1 <= self.config.max_discoveries <= 128 or not 1 <= self.config.bridge_window_ticks <= 16:
            raise ValueError("angle_config_invalid")
        self._relations: dict[str, _Relation] = {}
        self._events: list[_Event] = []
        self._buffer: list[Mapping[str, Any]] = []
        self._seen_record_ids: set[str] = set()
        self._seen_fingerprints: set[str] = set()
        self._active_tick_id: str | None = None
        self._last_tick_time: _dt.datetime | None = None
        self._tick_index = -1
        self._sequence = 0
        self._emitted_semantic_keys: set[str] = set()
        self.last_candidate_count = 0
        self.last_omitted_count = 0
        self.diagnostics: dict[str, Any] = {
            "accepted_events": 0,
            "exact_title_duplicates": 0,
            "near_copy_events_suppressed": 0,
            "relations_created": 0,
            "bridges_by_kind": {},
            "emitted_cards": 0,
            "circuit_scores": [],
        }

    @property
    def topology_edges(self) -> tuple[tuple[str, str, int], ...]:
        return _FROZEN_FLYWIRE_EDGES

    def process_tick(self, chunk: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(chunk, Mapping) or set(chunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        if type(chunk["final_chunk"]) is not bool:
            raise ValueError("chunk_final_invalid")
        tick_id, tick_raw = chunk["tick_id"], chunk["observed_at_utc"]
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
        discoveries = self._complete_tick(self._buffer, tick_id, self._tick_index)
        self._buffer = []
        self._active_tick_id = None
        self._last_tick_time = tick_time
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
        if _utc(record["observed_at_utc"]) > tick_time:
            raise ValueError("future_record")
        self._seen_record_ids.add(record_id)

    def _make_event(self, record: Mapping[str, Any], tick: int, pending: list[_Event]) -> _Event | None:
        roles, actors, objects, topics, affected, polarity, explicit = _categorize(record["title"], record["url"])
        if not roles:
            return None
        event = _Event(record["record_id"], record["observed_at_utc"], _utc(record["observed_at_utc"]), _source(record["source"]), record["title"], _title_fingerprint(record["title"]), roles, actors, objects, topics, affected, polarity, explicit, tick, self._sequence)
        self._sequence += 1
        if event.fingerprint in self._seen_fingerprints:
            self.diagnostics["exact_title_duplicates"] += 1
            return None
        for old in reversed([*self._events[-160:], *pending]):
            if tick - old.tick > self.config.bridge_window_ticks:
                break
            if _near_copy(event, old) and (set(event.actors).intersection(old.actors) or event.roles == old.roles):
                self.diagnostics["near_copy_events_suppressed"] += 1
                return None
        self._seen_fingerprints.add(event.fingerprint)
        self.diagnostics["accepted_events"] += 1
        return event

    def _complete_tick(self, records: list[Mapping[str, Any]], tick_id: str, tick: int) -> list[dict[str, Any]]:
        events: list[_Event] = []
        for record in records:
            event = self._make_event(record, tick, events)
            if event is not None:
                events.append(event)
        prior = list(self._events)
        self._events.extend(events)
        for event in events:
            # Keep one relation for each distinct grounded prior fact.  This
            # is causal event indexing rather than a nearest-tick horizon:
            # a later order can still connect to an earlier capacity fact.
            choices: dict[tuple[tuple[str, str], str, str, str], _Event] = {}
            for old in [*prior, *events]:
                if old is event or old.fingerprint == event.fingerprint or old.sequence >= event.sequence:
                    continue
                pair = _pair_roles(event, old)
                if pair is None:
                    continue
                bridge = _bridge(event, old, pair)
                if bridge is None:
                    continue
                key = (pair, bridge[0], bridge[1], _event_signature(old))
                choices[key] = old
            for (pair, kind, value, _), old in sorted(choices.items(), key=lambda item: (item[0][1], item[0][2], item[1].sequence)):
                self._add_relation(event, old, pair, kind, value, tick)
        self._add_context(events, prior, tick)
        return self._emit(tick_id, tick)

    def _add_relation(self, event: _Event, old: _Event, pair: tuple[str, str], bridge_kind: str, bridge_value: str, tick: int) -> None:
        left_role, right_role = pair
        left = event if left_role in event.roles else old
        right = old if left is event else event
        entity_key = ",".join(sorted(set(left.actors) | set(right.actors)))
        fact_key = "||".join(sorted((_event_signature(left), _event_signature(right))))
        key = _sha(f"v3|{left_role}|{right_role}|{bridge_kind}|{bridge_value}|{entity_key}|{fact_key}")
        relation = self._relations.get(key)
        if relation is None:
            relation = _Relation(key, left_role, right_role, bridge_kind, bridge_value)
            self._relations[key] = relation
            self.diagnostics["relations_created"] += 1
            bridge_counts = self.diagnostics["bridges_by_kind"]
            bridge_counts[bridge_kind] = bridge_counts.get(bridge_kind, 0) + 1
        if not any(item.fingerprint == left.fingerprint for item in relation.left_events):
            relation.left_events.append(left)
        if not any(item.fingerprint == right.fingerprint for item in relation.right_events):
            relation.right_events.append(right)

    def _add_context(self, events: list[_Event], prior: list[_Event], tick: int) -> None:
        for relation in self._relations.values():
            core = relation.left_events + relation.right_events
            if not core:
                continue
            core_topics = set().union(*(set(event.topics) for event in core))
            core_actors = set().union(*(set(event.actors) for event in core))
            candidates = [event for event in [*prior, *events] if event not in core]
            candidates.sort(key=lambda event: (-len(core_topics.intersection(event.topics)), event.sequence))
            for event in candidates:
                if event.fingerprint in {item.fingerprint for item in core + relation.context_events}:
                    continue
                if relation.bridge_kind == "actor" and not core_actors.intersection(event.actors):
                    continue
                if relation.bridge_kind != "actor" and relation.bridge_value not in event.objects and not core_topics.intersection(event.topics):
                    continue
                if not core_topics.intersection(event.topics) and not set(event.objects).intersection({relation.bridge_value}):
                    continue
                if event.roles[0] in {relation.left_role, relation.right_role}:
                    continue
                relation.context_events.append(event)

    def _circuit_attention(self, relation: _Relation, tick: int) -> float:
        unique = {event.fingerprint: event for event in relation.left_events + relation.right_events + relation.context_events}
        recent = [event for event in unique.values() if tick - event.tick <= self.config.history_ticks]
        n_now = len(recent)
        source_count = len({event.source_key for event in recent if event.source_key})
        prior_n = relation.n_by_tick.get(tick - 1, 0)
        prior_n2 = relation.n_by_tick.get(tick - 2, 0)
        prior_values = [relation.n_by_tick.get(index, 0) for index in range(max(0, tick - self.config.history_ticks), tick)]
        baseline = sum(prior_values) / max(1, len(prior_values))
        growth = max(0.0, n_now - prior_n) / (baseline + 1.0)
        acceleration = max(0.0, n_now - 2 * prior_n + prior_n2) / (baseline + 1.0)
        novelty = 1.0 / (1.0 + len(relation.context_events))
        amplitudes = (max(0.0, n_now - baseline) / (baseline + 1.0), source_count / (baseline + 1.0), growth, acceleration, novelty)
        pre_indices = [int(_sha(f"v3-input-{index}|{relation.key}"), 16) % len(_FROZEN_FLYWIRE_EDGES) for index in range(len(amplitudes))]
        posts: dict[str, float] = {}
        for index, amplitude in zip(pre_indices, amplitudes):
            _, post, weight = _FROZEN_FLYWIRE_EDGES[index]
            drive = max(0.0, self.config.global_excitatory_gain * amplitude)
            posts[post] = posts.get(post, 0.0) + drive * weight
        weighted = math.sqrt(sum(value * value for value in posts.values()))
        # 1,177 is the pinned total synapse count; changing topology weights
        # changes this drive, threshold crossing, ranking, and confidence.
        drive = weighted / 1177.0
        relation.n_by_tick[tick] = n_now
        relation.s_by_tick[tick] = source_count
        return relation.state * self.config.state_decay + drive / (self.config.normalization_constant + drive)

    def _evidence(self, relation: _Relation, tick: int) -> list[dict[str, Any]]:
        def newest(items: list[_Event]) -> _Event | None:
            return max(items, key=lambda item: (item.tick, item.sequence), default=None)
        left, right = newest(relation.left_events), newest(relation.right_events)
        if left is None or right is None or left.fingerprint == right.fingerprint:
            return []
        groups = [{"role": _ROLE_LABELS[relation.left_role], "summary": left.title, "record_ids": [left.record_id]}, {"role": _ROLE_LABELS[relation.right_role], "summary": right.title, "record_ids": [right.record_id]}]
        used = {left.fingerprint, right.fingerprint}
        for event in sorted(relation.context_events, key=lambda item: item.sequence):
            if event.fingerprint in used:
                continue
            groups.append({"role": f"context_{len(groups) + 1}", "summary": event.title, "record_ids": [event.record_id]})
            used.add(event.fingerprint)
        return groups

    @staticmethod
    def _explicit(relation: _Relation, evidence: list[dict[str, Any]]) -> bool:
        ids = {record_id for group in evidence for record_id in group["record_ids"]}
        return len(evidence) == 2 and any(event.explicit and event.record_id in ids for event in relation.left_events + relation.right_events)

    def _emit(self, tick_id: str, tick: int) -> list[dict[str, Any]]:
        candidates: list[tuple[float, _Relation, list[dict[str, Any]], bool]] = []
        for relation in self._relations.values():
            evidence = self._evidence(relation, tick)
            if not evidence or len({record_id for group in evidence for record_id in group["record_ids"]}) < 2:
                continue
            relation.state = self._circuit_attention(relation, tick)
            self.diagnostics["circuit_scores"].append(round(relation.state, 8))
            explicit = self._explicit(relation, evidence)
            level = 2 if explicit and relation.state >= self.config.signal_threshold else 1 if relation.state >= self.config.signal_threshold * self.config.watch_ratio else 0
            if level == 0:
                continue
            support_ids = {record_id for group in evidence for record_id in group["record_ids"]}
            if level < relation.emitted_level or (level == relation.emitted_level and not support_ids - relation.emitted_support_ids):
                continue
            candidates.append((relation.state, relation, evidence, explicit))
        candidates.sort(
            key=lambda item: (
                -min(0.99, item[0] / max(self.config.signal_threshold * 2.0, 1e-9)),
                _sha("fly-angle-v3|" + item[1].key),
            )
        )
        delivered: list[dict[str, Any]] = []
        for score, relation, evidence, explicit in candidates[: self.config.max_discoveries]:
            sequence_by_id = {
                event.record_id: event.sequence
                for event in relation.left_events + relation.right_events + relation.context_events
            }
            support_ids = sorted(
                (record_id for group in evidence for record_id in group["record_ids"]),
                key=lambda record_id: sequence_by_id.get(record_id, 10**12),
            )
            first = relation.first_detected_at_utc or tick_id
            kind = "DIRECT_LINK" if explicit and score >= self.config.signal_threshold else "POSSIBLE_LINK"
            state = "SIGNAL" if explicit and score >= self.config.signal_threshold else "WATCH"
            left_event = max(relation.left_events, key=lambda event: (event.tick, event.sequence))
            right_event = max(relation.right_events, key=lambda event: (event.tick, event.sequence))
            affected = _AFFECTED.get(relation.right_role if relation.right_role != "stock_reaction" else relation.left_role, "affected users, workers, or investors")
            core_events = [left_event, right_event]
            actors = sorted({actor for event in core_events for actor in event.actors})
            objects = sorted({obj for event in core_events for obj in event.objects})
            subject = ", ".join(actors[:4] + objects[:3]) or relation.bridge_value
            facts = " ; ".join(f"‘{group['summary']}’" for group in evidence)
            left_label, right_label = _ROLE_LABELS[relation.left_role], _ROLE_LABELS[relation.right_role]
            bridge = f"{relation.bridge_kind}:{relation.bridge_value}"
            left_fact, right_fact = _fact_clause(left_event), _fact_clause(right_event)
            semantic_key = _sha(f"{left_label}|{right_label}|{bridge}|{_event_signature(left_event)}|{_event_signature(right_event)}|{affected}")
            if semantic_key in self._emitted_semantic_keys:
                continue
            question = _clip(
                f"ตรวจว่าการเปลี่ยนแปลงใน {left_fact} เกี่ยวข้องกับ {right_fact} หรือไม่ "
                f"โดยใช้ {bridge} เป็นสะพานตรวจสอบกลไก และตรวจว่า {affected} ได้รับผลอย่างไร; "
                "ผู้เขียนควรยืนยันลำดับเวลา ผู้กระทำ และสิ่งที่เปลี่ยนจริงก่อนสรุปเหตุเป็นผล",
                1000,
            )
            relation_text = _clip(f"{left_fact} อาจเชื่อมกับ {right_fact} ผ่าน {bridge}; ตรวจผลต่อ {affected}", 1000)
            item = {
                "state": state, "discovery_id": _sha("fly-angle-v3|" + relation.key),
                "label": _clip(f"{left_label} -> {right_label}: {left_fact} / {right_fact}", 500), "entities": list(dict.fromkeys(actors + objects + [affected])),
                "relation": relation_text, "evidence_record_ids": support_ids,
                "confidence": min(0.99, score / max(self.config.signal_threshold * 2.0, 1e-9)),
                "first_detected_at_utc": first, "angle": _clip(f"ตรวจว่า {left_fact} เชื่อมกับ {right_fact} ผ่าน {bridge} อย่างไร และกระทบ {affected} หรือไม่", 500),
                "relationship_kind": kind, "evidence_groups": evidence, "writer_question": question,
                "why_newsworthy": _clip(f"{left_fact} และ {right_fact} เป็นคนละเหตุการณ์ที่อาจเปลี่ยนความเสี่ยงหรือโอกาสของ {affected}; ต้องตรวจสะพาน {bridge} และไม่ฟันธงเหตุเป็นผลจากเวลาใกล้กัน", 1000),
                "signal_basis": f"flywire_attention={score:.8f}; bridge={bridge}; events={len(evidence)}; left_record={left_event.record_id}; right_record={right_event.record_id}; sources={relation.s_by_tick.get(tick, 0)}; explicit_relation={str(explicit).lower()}",
            }
            proposed = {"private_state": self._private_state(), "discoveries": [*delivered, item]}
            if len(json.dumps(proposed, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 256000:
                break
            old = (relation.emitted_level, set(relation.emitted_support_ids), relation.first_detected_at_utc)
            relation.emitted_level = max(relation.emitted_level, 2 if state == "SIGNAL" else 1)
            relation.emitted_support_ids.update(support_ids)
            relation.first_detected_at_utc = first
            self._emitted_semantic_keys.add(semantic_key)
            delivered.append(item)
            if len(json.dumps({"private_state": self._private_state(), "discoveries": delivered}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 256000:
                relation.emitted_level, relation.emitted_support_ids, relation.first_detected_at_utc = old[0], old[1], old[2]
                delivered.pop()
                break
        self.diagnostics["emitted_cards"] += len(delivered)
        self.last_candidate_count = len(candidates)
        self.last_omitted_count = max(0, len(candidates) - len(delivered))
        return delivered

    def _private_state(self) -> str:
        payload: dict[str, Any] = {"tick_index": self._tick_index, "relation_count": len(self._relations), "relations": []}
        for relation in sorted(self._relations.values(), key=lambda item: item.key):
            candidate = dict(payload)
            candidate["relations"] = [*payload["relations"], {"id": relation.key, "pair": [relation.left_role, relation.right_role], "bridge": [relation.bridge_kind, relation.bridge_value], "state": round(relation.state, 8), "level": relation.emitted_level, "first": relation.first_detected_at_utc, "n": relation.n_by_tick, "s": relation.s_by_tick, "left": [event.record_id for event in relation.left_events[-4:]], "right": [event.record_id for event in relation.right_events[-4:]], "context": [event.record_id for event in relation.context_events[-2:]]}]
            candidate["omitted_relations"] = max(0, len(self._relations) - len(candidate["relations"]))
            encoded = json.dumps(candidate, ensure_ascii=False, separators=(",", ":"))
            if len(encoded.encode("utf-8")) > 6000:
                payload["omitted_relations"] = len(self._relations) - len(payload["relations"])
                break
            payload = candidate
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

    def _output(self, discoveries: list[dict[str, Any]]) -> dict[str, Any]:
        output = {"private_state": self._private_state(), "discoveries": discoveries}
        while len(json.dumps(output, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 256000 and output["discoveries"]:
            output["discoveries"].pop()
        return output


__all__ = ["FlyAnglesV3", "FlyAnglesV3Config"]
