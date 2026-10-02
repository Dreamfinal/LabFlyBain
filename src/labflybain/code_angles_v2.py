"""Title-grounded editorial relationship frontend for the exploratory round 2 Code.

This module intentionally stops at evidence-backed angle candidates.  It does not
try to write a causal conclusion, infer prices from counts, or use an LLM.  The
only semantic resources are the frozen issuer aliases and small, generic event
vocabularies below.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping
from urllib.parse import unquote, urlsplit

from .gdelt_probe import ISSUERS


_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_CHUNK_KEYS = frozenset({"tick_id", "observed_at_utc", "final_chunk", "records"})
_HEX64 = re.compile(r"^[a-f0-9]{64}$")
_TOKEN = re.compile(r"[a-z][a-z0-9]{1,}")
_CAUSAL_MARKERS = (
    "causes", "caused", "cause", "leads to", "led to", "lead to",
    "drives", "driven by", "drive", "boosts", "boosted", "boost",
    "hurts", "hurt", "weighs on", "prompted", "triggers", "triggered",
    "results in", "resulted in", "spurs", "spurred", "pushes", "pushed",
)
_CUSTOMER_BEHAVIOR = frozenset({
    "adoption", "demand", "orders", "order", "bookings", "booking", "buy",
    "buys", "buying", "purchase", "purchases", "usage", "use", "uses",
    "adopt", "adopts", "adopted",
    "downloads", "download", "churn", "switch", "switches", "increase",
    "increases", "increased", "decline", "declines", "declined", "grow",
    "grows", "growth", "sales", "response", "responds", "returns",
})
_MARKET_REACTION = frozenset({
    "rose", "rises", "rise", "gained", "gain", "fell", "falls", "fall",
    "dropped", "drop", "down", "up", "soars", "soared", "climbs", "climb",
    "declines", "decline", "retreats", "retreated", "slump", "slumps", "plunge", "plunges", "increase", "increased",
    "climb", "climbs", "soar", "soars", "drives", "driven", "boosts", "boosted",
})
_MARKET_SUBJECT = frozenset({
    "shares", "share", "stock", "stocks", "price", "prices",
    "market cap", "ticker", "tickers",
})
_GENERIC_ANCHORS = frozenset({"RETAIL CONSUMERS", "USERS", "INVESTORS"})
_SPECIFIC_ANCHORS = frozenset({
    "GOLD", "OIL", "COPPER", "CHIPS", "AIRCRAFT", "SMARTPHONES",
    "CLOUD", "ADVERTISING", "BROWSER", "RETAIL",
})
_MAX_DISCOVERIES = 128
_MAX_PAYLOAD_BYTES = 256000


def _utc(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", value):
        raise ValueError("timestamp_invalid")
    try:
        return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as exc:
        raise ValueError("timestamp_invalid") from exc


def _normal(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value or "")).casefold()
    return " ".join(re.findall(r"[a-z0-9]+", value))


def _source(value: str) -> str:
    try:
        host = (urlsplit(value if "://" in value else "https://" + value).hostname or "")
        host = host.casefold().rstrip(".")
        if host.startswith("www."):
            host = host[4:]
        return host.encode("idna").decode("ascii") if host else ""
    except (ValueError, UnicodeError):
        return ""


def _contains(text: str, phrase: str) -> bool:
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text))


# These aliases are copied into a private immutable representation at import
# time.  The classifier does not depend on the Code V4 frontend.
_ISSUER_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = tuple(
    (str(meta["legal_name"]), tuple(str(alias) for alias in (*meta["legal"], *meta["brand"])))
    for meta in ISSUERS.values()
)

# Generic concepts are deliberately broad and title-grounded.  They are labels,
# not assertions that a story has investment impact.
_ANCHOR_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("GOLD", ("gold", "bullion")),
    ("OIL", ("oil", "crude")),
    ("COPPER", ("copper",)),
    ("RETAIL CONSUMERS", ("consumer", "consumers", "household", "households", "families", "family", "housewives", "shoppers", "retail shoppers")),
    ("USERS", ("user", "users", "customers", "customer", "subscribers", "subscriber")),
    ("INVESTORS", ("investor", "investors", "shareholder", "shareholders")),
    ("CHIPS", ("chip", "chips", "semiconductor", "semiconductors", "processor", "processors")),
    ("AIRCRAFT", ("aircraft", "airplane", "airplanes", "plane", "planes", "jet", "jets")),
    ("SMARTPHONES", ("smartphone", "smartphones", "phone", "phones", "android", "iphone")),
    ("CLOUD", ("cloud", "clouds")),
    ("ADVERTISING", ("advertising", "advertisement", "ads", "ad")),
    ("BROWSER", ("browser", "browsers", "chrome")),
    ("RETAIL", ("retail", "shopping", "shopper", "shoppers")),
)

_EVENT_TERMS: dict[str, tuple[str, ...]] = {
    "earnings": ("earnings", "revenue", "profit", "profits", "quarter", "quarterly", "financial", "guidance", "outlook", "forecast", "results", "sales"),
    "market": ("shares", "share", "stock", "stocks", "price", "prices", "market cap", "ticker", "tickers", "rose", "rises", "rise", "gained", "gain", "fell", "falls", "fall", "dropped", "drop", "down", "upbeat", "increase", "increased", "decline", "declined", "climb", "climbs", "soar", "soars", "slump", "slumps", "plunge", "plunges", "drives", "driven", "boosts", "boosted"),
    "regulation": ("regulator", "regulators", "regulation", "regulations", "antitrust", "privacy", "lawsuit", "lawsuits", "sued", "probe", "probes", "investigation", "ban", "banned", "rule", "rules", "complaint", "complaints"),
    "customer": ("customer", "customers", "consumer", "consumers", "household", "households", "families", "family", "housewives", "user", "users", "subscriber", "subscribers", "adoption", "adopt", "adopts", "adopted", "demand", "orders", "order", "bookings", "booking", "buy", "buys", "buying", "purchase", "purchases", "usage", "use", "uses", "downloads", "download", "churn", "switch", "switches", "increase", "increases", "increased", "decline", "declines", "declined", "grow", "grows", "growth", "sales", "response", "responds", "returns"),
    "constraint": ("shortage", "shortages", "supply constraint", "supply constraints", "constrained", "constraint", "production cut", "production cuts", "delay", "delays", "recall", "recalls", "grounded", "grounding", "halt", "halted"),
    "investment": ("investment", "investments", "invests", "investing", "expand", "expands", "expansion", "factory", "factories", "plant", "capacity", "spending", "capex", "hiring"),
    "layoffs": ("layoff", "layoffs", "job cut", "job cuts", "workforce", "furlough", "furloughs", "staff cuts"),
    "product": ("launch", "launched", "launches", "unveil", "unveiled", "unveils", "update", "updates", "release", "released", "releases", "product", "chip", "processor", "aircraft", "phone", "smartphone", "browser", "app", "service"),
    "competition": ("rival", "rivals", "compete", "competition", "competitor", "competitors", "challenger", "market share"),
    "demand": ("demand", "demands", "orders", "order", "sales", "bookings", "booking", "adoption", "adopt", "adopts", "adopted", "users", "customers", "buy", "buys", "buying", "purchase", "purchases", "increase", "increases", "increased", "decline", "declines", "declined", "grow", "grows", "growth"),
}
_PRODUCT_PREDICATES = frozenset({
    "launch", "launched", "launches", "unveil", "unveiled", "unveils",
    "update", "updates", "release", "released", "releases",
})
_PRODUCT_SUBJECTS = frozenset({
    "product", "chip", "chips", "processor", "processors", "aircraft",
    "phone", "phones", "smartphone", "smartphones", "browser", "browsers",
    "app", "service",
})
_EARNINGS_FINANCIAL = frozenset({
    "earnings", "revenue", "profit", "profits", "quarter", "quarterly",
    "financial", "guidance", "outlook", "forecast", "sales",
})
_INVESTMENT_PREDICATES = frozenset({
    "investment", "investments", "invests", "investing", "expand", "expands",
    "expansion", "spending", "capex", "hiring",
})
_RELATION_RULES: tuple[tuple[str, str, str], ...] = (
    ("earnings_market", "earnings", "market"),
    ("regulation_customer", "regulation", "customer"),
    ("regulation_demand", "regulation", "demand"),
    ("constraint_demand", "constraint", "demand"),
    ("layoffs_investment", "layoffs", "investment"),
    ("layoffs_competition", "layoffs", "competition"),
    ("product_privacy", "product", "regulation"),
    ("product_customer", "product", "customer"),
    ("product_demand", "product", "demand"),
    ("commodity_demand", "commodity", "demand"),
    ("commodity_market", "commodity", "market"),
)
_TOPIC_REQUIRED_RULES = frozenset({
    "regulation_customer", "regulation_demand", "product_privacy",
    "product_customer", "product_demand",
})
_FACT_CANONICAL: dict[str, dict[str, str]] = {
    "market": {
        **dict.fromkeys(("rose", "rises", "rise", "gained", "gain", "up", "upbeat", "increase", "increased", "climb", "climbs", "soar", "soars", "drives", "driven", "boosts", "boosted"), "market_up"),
        **dict.fromkeys(("fell", "falls", "fall", "dropped", "drop", "down", "decline", "declined", "retreats", "retreated", "slump", "slumps", "plunge", "plunges"), "market_down"),
        **dict.fromkeys(("shares", "share", "stock", "stocks", "price", "prices", "market cap", "ticker", "tickers"), "market_quote"),
    },
    "earnings": {
        **dict.fromkeys(("earnings", "results", "quarterly"), "earnings_report"),
        **dict.fromkeys(("revenue", "profit", "profits", "sales"), "financial_result"),
        **dict.fromkeys(("guidance", "outlook", "forecast"), "guidance"),
    },
    "customer": {"adoption": "behavior_change", "adopt": "behavior_change", "adopts": "behavior_change", "adopted": "behavior_change", "demand": "behavior_change", "orders": "behavior_change", "order": "behavior_change", "buy": "behavior_change", "buys": "behavior_change", "buying": "behavior_change", "purchase": "behavior_change", "purchases": "behavior_change", "sales": "behavior_change", "increase": "behavior_change", "increased": "behavior_change", "growth": "behavior_change", "grows": "behavior_change", "grow": "behavior_change"},
    "demand": {"demand": "behavior_change", "demands": "behavior_change", "orders": "behavior_change", "order": "behavior_change", "sales": "behavior_change", "bookings": "behavior_change", "booking": "behavior_change", "adoption": "behavior_change", "adopt": "behavior_change", "adopts": "behavior_change", "adopted": "behavior_change", "buy": "behavior_change", "buys": "behavior_change", "buying": "behavior_change", "purchase": "behavior_change", "purchases": "behavior_change", "increase": "behavior_change", "increased": "behavior_change", "growth": "behavior_change", "grows": "behavior_change", "grow": "behavior_change"},
    "constraint": {"shortage": "supply_constraint", "shortages": "supply_constraint", "constrained": "supply_constraint", "constraint": "supply_constraint", "delay": "supply_delay", "delays": "supply_delay", "production cut": "production_cut", "production cuts": "production_cut", "halt": "production_halt", "halted": "production_halt", "recall": "recall", "recalls": "recall", "grounded": "grounding", "grounding": "grounding"},
    "investment": {"investment": "capacity_investment", "investments": "capacity_investment", "invests": "capacity_investment", "investing": "capacity_investment", "expand": "capacity_investment", "expands": "capacity_investment", "expansion": "capacity_investment", "factory": "capacity_investment", "factories": "capacity_investment", "plant": "capacity_investment", "capacity": "capacity_investment", "spending": "capacity_investment", "capex": "capacity_investment", "hiring": "hiring"},
    "layoffs": {"layoff": "workforce_cut", "layoffs": "workforce_cut", "job cut": "workforce_cut", "job cuts": "workforce_cut", "workforce": "workforce_cut", "furlough": "workforce_cut", "furloughs": "workforce_cut", "staff cuts": "workforce_cut"},
    "product": {"launch": "product_launch", "launched": "product_launch", "launches": "product_launch", "unveil": "product_launch", "unveiled": "product_launch", "unveils": "product_launch", "update": "product_update", "updates": "product_update", "release": "product_release", "released": "product_release", "releases": "product_release", "product": "product_fact", "chip": "product_chip", "processor": "product_chip", "aircraft": "product_aircraft", "phone": "product_phone", "smartphone": "product_phone", "browser": "product_browser", "app": "product_app", "service": "product_service"},
    "competition": {"rival": "competitive_pressure", "rivals": "competitive_pressure", "compete": "competitive_pressure", "competition": "competitive_pressure", "competitor": "competitive_pressure", "competitors": "competitive_pressure", "challenger": "competitive_pressure", "market share": "competitive_pressure"},
    "regulation": {term: "regulatory_action" for term in _EVENT_TERMS["regulation"]},
}

_POSITIVE = frozenset("rise rises rose up upbeat gain gains gained growth grew grows strong beats beat raises raised increase increased expand expands expansion invest invests investment demand adoption".split())
_NEGATIVE = frozenset("fall falls fell down drop drops dropped decline declined weak cuts cut shortage shortages delay delays constrained constraint layoffs layoff lawsuit ban banned warning warns slump slumps plunge plunges".split())


def _terms(text: str, phrases: tuple[str, ...]) -> frozenset[str]:
    return frozenset(phrase for phrase in phrases if _contains(text, phrase))


def _fact_signature(event: _Event, event_class: str) -> tuple[str, ...]:
    raw = tuple(fact for fact in event.facts if fact in _EVENT_TERMS.get(event_class, ()))
    canonical = tuple(dict.fromkeys(_FACT_CANONICAL.get(event_class, {}).get(fact, fact) for fact in raw))
    return canonical or (event_class,)


_FACT_NOISE = frozenset({
    "shares", "share", "stock", "stocks", "price", "prices", "market cap",
    "users", "user", "customers", "customer", "investors", "investor",
    "growth",
})


def _topic_tokens(title: str) -> tuple[str, ...]:
    """Return title-only topic tokens that distinguish real event variants.

    Event predicates, issuer aliases, broad anchors, and connective words are
    deliberately excluded.  This preserves a concrete product/model/topic
    bridge (and numeric distinction) without treating URL slugs or publisher
    names as evidence.
    """
    normalized = _normal(title)
    aliases = {
        token
        for _, values in _ISSUER_ALIASES
        for value in values
        for token in _TOKEN.findall(_normal(value))
    }
    aliases.update({
        token
        for _, values in _ANCHOR_ALIASES
        for value in values
        for token in _TOKEN.findall(_normal(value))
    })
    event_words = {
        token
        for phrases in _EVENT_TERMS.values()
        for phrase in phrases
        for token in _TOKEN.findall(_normal(phrase))
    }
    stopwords = aliases | event_words | {
        "about", "after", "against", "amid", "and", "announces", "company",
        "down", "faces", "for", "from", "higher", "into", "its", "low",
        "new", "of", "on", "raises", "reports", "shares", "than", "the",
        "their", "through", "to", "with", "year", "years",
    }
    # Keep lexical order from the headline, while collapsing inflectional
    # duplicates and bounding state/key size.  Numeric tokens remain useful
    # distinctions for model generations, percentages, and quarters.
    values: list[str] = []
    for token in re.findall(r"[a-z][a-z0-9]{1,}|\d+(?:\.\d+)?", normalized):
        if token in stopwords or len(token) < 3 or token in values:
            continue
        values.append(token)
        if len(values) >= 8:
            break
    return tuple(values)


def _event_identity(event: _Event, event_class: str) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    role_signature = _fact_signature(event, event_class)
    salient: list[str] = []
    for fact in event.facts:
        if fact in _FACT_NOISE:
            continue
        canonical = _FACT_CANONICAL.get(event_class, {}).get(fact, fact)
        if canonical not in salient:
            salient.append(canonical)
    return role_signature, tuple(salient[:6]) or role_signature, event.topic_tokens


def _anchors(title: str, url: str) -> tuple[str, ...]:
    try:
        path = unquote(urlsplit(url if "://" in url else "https://" + url).path)
    except ValueError:
        path = ""
    surface = _normal(title + " " + path)
    values: list[str] = []
    for canonical, aliases in _ISSUER_ALIASES:
        if any(_contains(surface, _normal(alias)) for alias in aliases):
            values.append(canonical)
    for canonical, aliases in _ANCHOR_ALIASES:
        if any(_contains(surface, _normal(alias)) for alias in aliases):
            values.append(canonical)
    # A dollar ticker is a useful title anchor for synthetic/non-frozen tests;
    # it is still taken only from the visible title or URL surface.
    for ticker in re.findall(r"\$([A-Z]{1,6})\b", title + " " + url):
        values.append("$" + ticker)
    return tuple(dict.fromkeys(values))


def _polarity(text: str) -> int:
    words = set(_TOKEN.findall(text))
    positive = len(words & _POSITIVE)
    negative = len(words & _NEGATIVE)
    return 1 if positive > negative else -1 if negative > positive else 0


def _causal_marker(text: str) -> str | None:
    return next((marker for marker in _CAUSAL_MARKERS if _contains(text, marker)), None)


@dataclass(frozen=True)
class _Event:
    raw: dict[str, Any]
    tick: int
    title_key: str
    anchors: tuple[str, ...]
    title_anchors: tuple[str, ...]
    topic_tokens: tuple[str, ...]
    classes: frozenset[str]
    facts: tuple[str, ...]
    polarity: int
    source: str
    explicit_causal: str | None
    order: int


@dataclass
class _Candidate:
    key: str
    rule: str
    kind: str
    left_class: str
    right_class: str
    left_anchor: str
    right_anchor: str
    left_facts: tuple[str, ...]
    right_facts: tuple[str, ...]
    direct_supported: bool = False
    left: list[_Event] = field(default_factory=list)
    right: list[_Event] = field(default_factory=list)
    context: list[_Event] = field(default_factory=list)
    context_roles: dict[str, str] = field(default_factory=dict)

    @property
    def all_events(self) -> list[_Event]:
        seen: set[str] = set()
        output: list[_Event] = []
        for event in self.left + self.right + self.context:
            if event.raw["record_id"] not in seen:
                seen.add(event.raw["record_id"])
                output.append(event)
        return output


def _event_class(event: _Event, preferred: tuple[str, ...]) -> str:
    return next((name for name in preferred if name in event.classes), sorted(event.classes)[0])


class CodeAnglesV2:
    """Stateful chronological processor returning relationship briefs."""

    def __init__(self) -> None:
        self._events: list[_Event] = []
        self._candidates: dict[str, _Candidate] = {}
        self._emitted: dict[str, dict[str, Any]] = {}
        self._paired_ids: set[tuple[str, str]] = set()
        self._seen_ids: set[str] = set()
        self._seen_titles: set[str] = set()
        self._pending: list[dict[str, Any]] = []
        self._pending_ids: set[str] = set()
        self._pending_time: str | None = None
        self._previous_time: str | None = None
        self._tick = -1
        self.last_candidate_count = 0
        self.last_omitted_count = 0

    def process_tick(self, originalrawchunk: Mapping[str, Any]) -> dict[str, Any]:
        if not isinstance(originalrawchunk, Mapping) or set(originalrawchunk) != _CHUNK_KEYS:
            raise ValueError("chunk_shape_invalid")
        stamp = originalrawchunk["observed_at_utc"]
        _utc(stamp)
        if originalrawchunk["tick_id"] != stamp or type(originalrawchunk["final_chunk"]) is not bool or not isinstance(originalrawchunk["records"], list):
            raise ValueError("chunk_invalid")
        if self._previous_time and stamp <= self._previous_time:
            raise ValueError("tick_order_invalid")
        if self._pending_time and self._pending_time != stamp:
            raise ValueError("unfinished_tick")
        for raw in originalrawchunk["records"]:
            self._validate_raw(raw, stamp)
            if raw["record_id"] in self._seen_ids or raw["record_id"] in self._pending_ids:
                raise ValueError("duplicate_record_id")
            self._pending.append(dict(raw))
            self._pending_ids.add(raw["record_id"])
        self._pending_time = stamp
        if not originalrawchunk["final_chunk"]:
            return self._output([])

        self._tick += 1
        pending = self._pending
        self._pending, self._pending_ids, self._pending_time = [], set(), None
        for raw in pending:
            self._seen_ids.add(raw["record_id"])
            self._ingest(raw)
        self._previous_time = stamp
        self._build_candidates()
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

    def _ingest(self, raw: dict[str, Any]) -> None:
        title_key = _normal(raw["title"])
        surface = _normal(raw["title"])
        matched = {name: _terms(surface, phrases) for name, phrases in _EVENT_TERMS.items()}
        class_names = {name for name, terms in matched.items() if terms}
        if "customer" in class_names and not matched["customer"].intersection(_CUSTOMER_BEHAVIOR):
            class_names.remove("customer")
        if "demand" in class_names and not matched["demand"].intersection(_CUSTOMER_BEHAVIOR):
            class_names.remove("demand")
        if "market" in class_names and (
            not matched["market"].intersection(_MARKET_REACTION)
            or not matched["market"].intersection(_MARKET_SUBJECT)
        ):
            class_names.remove("market")
        if "earnings" in class_names and not matched["earnings"].intersection(_EARNINGS_FINANCIAL):
            class_names.remove("earnings")
        # Nouns such as ``chip`` or ``factory`` are anchors, not event roles.
        # A role needs a visible title predicate; otherwise a market headline
        # can be misread as a second product/investment event.
        if "product" in class_names and (
            not matched["product"].intersection(_PRODUCT_PREDICATES)
            or not matched["product"].intersection(_PRODUCT_SUBJECTS)
        ):
            class_names.remove("product")
        if "investment" in class_names and not matched["investment"].intersection(_INVESTMENT_PREDICATES):
            class_names.remove("investment")
        if any(_contains(surface, phrase) for phrase in ("thinking about", "think about", "considering", "consider", "plans to", "plan to")):
            class_names.discard("customer")
            class_names.discard("demand")
        classes = frozenset(class_names)
        if not classes:
            return
        # Exact title copies from another source remain valid raw records but
        # cannot create a second editorial angle or inflate its evidence.
        if not title_key or title_key in self._seen_titles:
            return
        self._seen_titles.add(title_key)
        facts = tuple(sorted({term for terms in matched.values() for term in terms}, key=lambda term: (len(term), term))[:8])
        self._events.append(_Event(raw=raw, tick=self._tick, title_key=title_key,
                                   anchors=_anchors(raw["title"], raw["url"]),
                                   title_anchors=_anchors(raw["title"], ""),
                                   topic_tokens=_topic_tokens(raw["title"]),
                                   classes=classes, facts=facts, polarity=_polarity(surface),
                                   source=_source(raw["source"]),
                                   explicit_causal=_causal_marker(surface),
                                   order=len(self._events)))

    def _build_candidates(self) -> None:
        active = [event for event in self._events if event.tick >= self._tick - 8]
        current = [event for event in active if event.tick == self._tick]
        if not current:
            return

        # Index only the latest event for each role/fact signature. This keeps
        # reworded copies from producing a same-publisher cross-product while
        # allowing a genuinely new fact to join an angle.
        role_index: dict[tuple[str, str], dict[tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], int], _Event]] = defaultdict(dict)
        for event in active:
            for event_class in self._event_classes(event):
                role_signature, salient_facts, topic_tokens = _event_identity(event, event_class)
                for anchor in event.anchors:
                    role_index[(event_class, anchor)][(role_signature, salient_facts, topic_tokens, event.polarity)] = event

        for first in current:
            first_classes = self._event_classes(first)
            for _, left_class, right_class in _RELATION_RULES:
                counterpart_classes: list[str] = []
                if left_class in first_classes:
                    counterpart_classes.append(right_class)
                if right_class in first_classes:
                    counterpart_classes.append(left_class)
                for counterpart_class in counterpart_classes:
                    for anchor in first.anchors:
                        for second in role_index.get((counterpart_class, anchor), {}).values():
                            if second.raw["record_id"] == first.raw["record_id"]:
                                continue
                            pair = tuple(sorted((first.raw["record_id"], second.raw["record_id"])))
                            if pair in self._paired_ids:
                                continue
                            self._paired_ids.add(pair)
                            self._consider_pair(first, second)
        self._augment_context(active)

    @staticmethod
    def _event_classes(event: _Event) -> frozenset[str]:
        classes = set(event.classes)
        if any(anchor in {"GOLD", "OIL", "COPPER"} for anchor in event.anchors):
            classes.add("commodity")
        return frozenset(classes)

    def _consider_pair(self, first: _Event, second: _Event) -> None:
        relation = self._classify(first, second)
        if relation is None:
            return
        rule, kind, left_class, right_class, left_anchor, right_anchor, left, right, direct_supported = relation
        if left.raw["record_id"] == right.raw["record_id"]:
            return
        left_facts = tuple(fact for fact in left.facts if fact in _EVENT_TERMS.get(left_class, ())) or (left_class,)
        right_facts = tuple(fact for fact in right.facts if fact in _EVENT_TERMS.get(right_class, ())) or (right_class,)
        left_signature, left_salient, left_topics = _event_identity(left, left_class)
        right_signature, right_salient, right_topics = _event_identity(right, right_class)
        key_material = "|".join((
            rule, left_class, right_class, left_anchor, right_anchor,
            ",".join(left_signature), ",".join(left_salient), ",".join(left_topics),
            ",".join(right_signature), ",".join(right_salient), ",".join(right_topics),
            str(left.polarity), str(right.polarity),
        ))
        key = hashlib.sha256(("angle-v2|" + key_material).encode("utf-8")).hexdigest()
        candidate = self._candidates.get(key)
        if candidate is None:
            candidate = _Candidate(
                key, rule, kind, left_class, right_class, left_anchor, right_anchor,
                left_facts, right_facts, direct_supported,
            )
            self._candidates[key] = candidate
        elif direct_supported and not candidate.direct_supported:
            candidate.kind = "DIRECT_LINK"
        candidate.direct_supported = candidate.direct_supported or direct_supported
        self._append_identity(candidate.left, left, left_class)
        self._append_identity(candidate.right, right, right_class)

    def _augment_context(self, active: list[_Event]) -> None:
        """Attach distinct pivot facts to an existing angle.

        Context is selected only after a pair candidate exists, shares its
        concrete pivot anchor, and supplies a complementary event class. This
        keeps a three-event brief coherent instead of making an all-pairs
        cross-product.
        """
        complements: dict[str, tuple[str, ...]] = {
            "earnings_market": ("constraint", "demand", "investment", "product", "competition", "regulation", "customer", "layoffs"),
            "regulation_customer": ("demand", "constraint", "product", "investment", "market", "earnings", "competition", "layoffs"),
            "regulation_demand": ("customer", "constraint", "product", "investment", "market", "earnings", "competition", "layoffs"),
            "constraint_demand": ("earnings", "market", "investment", "product", "regulation", "customer", "competition", "layoffs"),
            "layoffs_investment": ("competition", "demand", "market", "earnings", "product", "constraint", "regulation", "customer"),
            "layoffs_competition": ("investment", "demand", "market", "earnings", "product", "constraint", "regulation", "customer"),
            "product_privacy": ("customer", "demand", "regulation", "constraint", "market", "earnings", "investment", "competition"),
            "product_customer": ("demand", "market", "regulation", "earnings", "investment", "constraint", "competition", "layoffs"),
            "product_demand": ("market", "customer", "earnings", "investment", "constraint", "regulation", "competition", "layoffs"),
            "commodity_demand": ("market", "customer", "earnings", "investment", "constraint", "regulation", "product", "competition"),
            "commodity_market": ("demand", "customer", "earnings", "investment", "constraint", "regulation", "product", "competition"),
            "shared_event": ("demand", "market", "earnings", "investment", "constraint", "regulation", "product", "competition", "customer", "layoffs"),
        }
        context_index: dict[tuple[str, str], list[_Event]] = defaultdict(list)
        for event in active:
            for event_class in event.classes:
                for anchor in event.title_anchors:
                    if anchor in _SPECIFIC_ANCHORS:
                        context_index[(event_class, anchor)].append(event)
        for events in context_index.values():
            events.sort(key=lambda event: event.order)
        for candidate in self._candidates.values():
            pivot = candidate.left_anchor if candidate.left_anchor == candidate.right_anchor else ""
            if not pivot:
                continue
            used = {event.raw["record_id"] for event in candidate.left + candidate.right}
            used.update(event.raw["record_id"] for event in candidate.context)
            used_roles = {candidate.left_class, candidate.right_class}
            used_roles.update(candidate.context_roles.values())
            base_specific = {
                anchor
                for event in candidate.left + candidate.right
                for anchor in event.title_anchors
                if anchor in _SPECIFIC_ANCHORS
            }
            if not base_specific:
                continue
            # Broad anchors (CHIPS, AIRCRAFT, phones, etc.) are insufficient
            # context bridges.  Require at least one concrete title topic that
            # appears in the core pair and the candidate context headline.
            base_topics = {
                topic
                for event in candidate.left + candidate.right
                for topic in event.topic_tokens
            }
            if not base_topics:
                continue
            wanted = complements.get(candidate.rule, ())
            for event_class in wanted:
                if event_class in used_roles:
                    continue
                choice = None
                for subject in base_specific:
                    choice = next(
                        (
                            event for event in context_index.get((event_class, subject), ())
                            if event.raw["record_id"] not in used
                            and pivot in event.anchors
                            and base_topics.intersection(event.topic_tokens)
                        ),
                        None,
                    )
                    if choice is not None:
                        break
                if choice is None:
                    continue
                self._append_unique(candidate.context, choice)
                used.add(choice.raw["record_id"])
                candidate.context_roles[choice.raw["record_id"]] = event_class
                used_roles.add(event_class)

    @staticmethod
    def _append_unique(items: list[_Event], event: _Event) -> None:
        if all(item.raw["record_id"] != event.raw["record_id"] for item in items):
            items.append(event)

    @staticmethod
    def _append_identity(items: list[_Event], event: _Event, event_class: str) -> None:
        """Keep one representative per role/fact/topic identity.

        A second publisher's near-copy should not create an evidence update.
        Distinct title topics remain separate and can form their own candidate
        through the key above.
        """
        identity = _event_identity(event, event_class)
        for existing in items:
            if _event_identity(existing, event_class) == identity:
                return
        items.append(event)

    @staticmethod
    def _classify(first: _Event, second: _Event) -> tuple[str, str, str, str, str, str, _Event, _Event, bool] | None:
        shared = tuple(anchor for anchor in first.anchors if anchor in second.anchors)
        # Pair rules are intentionally generic.  Each branch names two
        # visible event classes, and any stronger kind requires a shared anchor.
        # Commodity is an anchor family, so expose it as a class only when
        # ordinary commodity terms occur in the title.
        first_classes = set(first.classes)
        second_classes = set(second.classes)
        if any(anchor in {"GOLD", "OIL", "COPPER"} for anchor in first.anchors):
            first_classes.add("commodity")
        if any(anchor in {"GOLD", "OIL", "COPPER"} for anchor in second.anchors):
            second_classes.add("commodity")
        for rule, left_name, right_name in _RELATION_RULES:
            if left_name in first_classes and right_name in second_classes:
                left, right = first, second
            elif left_name in second_classes and right_name in first_classes:
                left, right = second, first
            else:
                continue
            left_shared = tuple(anchor for anchor in left.anchors if anchor in right.anchors)
            shared_specific = tuple(anchor for anchor in left_shared if anchor in _SPECIFIC_ANCHORS)
            shared_issuer = tuple(anchor for anchor in left_shared if anchor not in _GENERIC_ANCHORS and anchor not in _SPECIFIC_ANCHORS)
            topic_overlap = set(left.topic_tokens).intersection(right.topic_tokens)
            if rule in _TOPIC_REQUIRED_RULES and not topic_overlap:
                # Issuer or broad product nouns do not identify the same
                # product/consumer/regulatory subject. Keep this pair out.
                continue
            if shared_issuer:
                anchor = shared_issuer[0]
                if left.polarity and right.polarity and left.polarity != right.polarity and rule == "earnings_market":
                    return rule, "CONTRAST", left_name, right_name, anchor, anchor, left, right, False
                if CodeAnglesV2._direct_connector(left, right, left_name, right_name):
                    return rule, "DIRECT_LINK", left_name, right_name, anchor, anchor, left, right, True
                return rule, "POSSIBLE_LINK", left_name, right_name, anchor, anchor, left, right, False
            if shared_specific:
                anchor = shared_specific[0]
                # A product/commodity shared by different issuers supports a
                # trend. It does not prove one story caused the other.
                if CodeAnglesV2._direct_connector(left, right, left_name, right_name):
                    return rule, "DIRECT_LINK", left_name, right_name, anchor, anchor, left, right, True
                left_issuers = {value for value in left.anchors if value not in _GENERIC_ANCHORS and value not in _SPECIFIC_ANCHORS}
                right_issuers = {value for value in right.anchors if value not in _GENERIC_ANCHORS and value not in _SPECIFIC_ANCHORS}
                if left_issuers and right_issuers and left_issuers != right_issuers:
                    return rule, "SHARED_TREND", left_name, right_name, anchor, anchor, left, right, False
                return rule, "POSSIBLE_LINK", left_name, right_name, anchor, anchor, left, right, False
        # Same event family is a trend only when the titles share a specific
        # product/industry anchor. Generic users/investors are insufficient.
        shared_class = sorted(set(first_classes) & set(second_classes))
        shared_specific = tuple(anchor for anchor in shared if anchor in _SPECIFIC_ANCHORS)
        if shared_class and shared_specific and first.raw["record_id"] != second.raw["record_id"]:
            return "shared_event", "SHARED_TREND", shared_class[0], shared_class[0], shared_specific[0], shared_specific[0], first, second, False
        return None

    @staticmethod
    def _direct_connector(left: _Event, right: _Event, left_class: str, right_class: str) -> bool:
        """Require one headline to state both selected roles with a causal verb."""
        for event in (left, right):
            classes = set(event.classes)
            if any(anchor in {"GOLD", "OIL", "COPPER"} for anchor in event.anchors):
                classes.add("commodity")
            if event.explicit_causal and left_class in classes and right_class in classes:
                return True
        return False

    def _output(self, stamp: str | list[dict[str, Any]]) -> dict[str, Any]:
        if isinstance(stamp, list):
            return {"private_state": self._private_state(), "discoveries": []}
        candidates = [candidate for candidate in self._candidates.values() if candidate.left and candidate.right]
        rendered: list[tuple[float, str, dict[str, Any]]] = []
        for candidate in candidates:
            item = self._render(candidate, stamp)
            if item is None:
                continue
            previous = self._emitted.get(candidate.key)
            ids = set(item["evidence_record_ids"])
            if previous and previous["state"] == item["state"] and not (ids - previous["evidence"]):
                continue
            if previous:
                item["first_detected_at_utc"] = previous["first"]
            rendered.append((item["confidence"], candidate.key, item))
        rendered.sort(key=lambda row: (-row[0], row[1]))
        output: list[dict[str, Any]] = []
        private_state = self._private_state()
        for _, _, item in rendered:
            if len(output) >= _MAX_DISCOVERIES:
                break
            encoded = json.dumps(
                {"private_state": private_state, "discoveries": output + [item]},
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
            if len(encoded) > _MAX_PAYLOAD_BYTES:
                continue
            output.append(item)
        for item in output:
            self._emitted[item["discovery_id"]] = {
                "first": item["first_detected_at_utc"],
                "state": item["state"],
                "evidence": set(item["evidence_record_ids"]),
            }
        self.last_candidate_count = len(rendered)
        self.last_omitted_count = len(rendered) - len(output)
        return {"private_state": self._private_state(), "discoveries": output}

    def _render(self, candidate: _Candidate, stamp: str) -> dict[str, Any] | None:
        left = sorted(candidate.left, key=lambda event: event.order)
        right = sorted(candidate.right, key=lambda event: event.order)
        # Evidence groups remain disjoint even when a future classifier branch
        # adds an event that matches more than one class.
        left_ids = {event.raw["record_id"] for event in left}
        right = [event for event in right if event.raw["record_id"] not in left_ids]
        if not left or not right:
            return None
        used_ids = {event.raw["record_id"] for event in left + right}
        context = sorted(
            [event for event in candidate.context if event.raw["record_id"] not in used_ids],
            key=lambda event: event.order,
        )
        groups_events: list[tuple[str, list[_Event]]] = [("left", left), ("right", right)]
        groups_events.extend((f"context_{index}", [event]) for index, event in enumerate(context, start=3))
        all_events = [event for _, events in groups_events for event in events]
        all_events.sort(key=lambda event: event.order)
        ids = [event.raw["record_id"] for event in all_events]
        sources = {event.source for event in all_events if event.source}
        support = len(ids) + min(2, len(sources))
        # A high support count alone never creates a signal.  SIGNAL is
        # reserved for a same-anchor direct title relationship; weaker or
        # inferred links remain WATCH for editorial review.
        # A direct title pair may gain inferred context. The composite angle
        # then requires editorial verification even though the core pair is
        # explicitly linked in one headline.
        state = "SIGNAL" if candidate.kind == "DIRECT_LINK" and candidate.direct_supported and not context else "WATCH"
        confidence = min(0.95, 0.5 + 0.08 * len(ids) + 0.06 * min(3, len(sources)) + (0.08 if candidate.kind == "DIRECT_LINK" else 0.0))
        anchor_label = candidate.left_anchor if candidate.left_anchor == candidate.right_anchor else f"{candidate.left_anchor} / {candidate.right_anchor}"
        class_label = {
            "earnings_market": "ผลประกอบการกับปฏิกิริยาหุ้น",
            "regulation_customer": "กฎหรือความเป็นส่วนตัวกับการตอบสนองของผู้ใช้",
            "regulation_demand": "กฎกับความต้องการ",
            "constraint_demand": "ข้อจำกัดการผลิตกับความต้องการ",
            "layoffs_investment": "การลดคนกับการลงทุน",
            "layoffs_competition": "การลดคนกับการแข่งขัน",
            "product_privacy": "ผลิตภัณฑ์กับความเป็นส่วนตัว",
            "product_customer": "ผลิตภัณฑ์กับผู้ใช้หรือลูกค้า",
            "product_demand": "ผลิตภัณฑ์กับความต้องการ",
            "commodity_demand": "สินค้าโภคภัณฑ์กับความต้องการผู้บริโภค",
            "commodity_market": "สินค้าโภคภัณฑ์กับตลาด",
            "shared_event": "แนวโน้มเหตุการณ์ร่วม",
        }.get(candidate.rule, "เหตุการณ์ที่เกี่ยวข้องกัน")
        left_detail = self._fact_detail(candidate.left_facts, candidate.left_class)
        right_detail = self._fact_detail(candidate.right_facts, candidate.right_class)
        context_details = [
            self._fact_detail(
                tuple(fact for fact in event.facts if fact in _EVENT_TERMS.get(sorted(event.classes)[0], ())),
                sorted(event.classes)[0],
            )
            for event in context
        ]
        angle = f"{anchor_label}: {left_detail} กับ {right_detail}"
        if context_details:
            angle += " โดยมีบริบท " + ", ".join(context_details)
        relation = f"หัวข่าวฝั่งหนึ่งระบุ{left_detail} และอีกฝั่งระบุ{right_detail} โดยมีจุดยึด {anchor_label}"
        if context_details:
            relation += "; บริบทเพิ่มเติมคือ " + ", ".join(context_details)
        relation += "; ความสัมพันธ์นี้ยังต้องตรวจบริบทเพิ่มเติม"
        signal_basis = f"หัวข่าวมีคำสังเกต {', '.join(candidate.left_facts + candidate.right_facts)} และจุดยึด {anchor_label}; ใช้ข้อมูลพาดหัวเท่านั้น ไม่สรุปเหตุผลเชิงสาเหตุ"
        writer_question = self._writer_question(candidate, anchor_label, left_detail, right_detail)
        audience = "ผู้บริโภคและนักลงทุน" if "RETAIL CONSUMERS" in (candidate.left_anchor, candidate.right_anchor) else "ผู้ใช้ ลูกค้า และนักลงทุน"
        why = f"เหตุการณ์ {left_detail} และ {right_detail} อาจกระทบ{audience} จึงมีประเด็นให้ตรวจสอบต่อจากแหล่งข่าวและตัวเลขต้นทาง"
        return {
            "state": state,
            "discovery_id": candidate.key,
            "label": "มุมข่าวเชิงบรรณาธิการ",
            "entities": list(dict.fromkeys([value for value in (candidate.left_anchor, candidate.right_anchor) if value]))[:16],
            "relation": relation[:1024],
            "evidence_record_ids": ids,
            "confidence": round(confidence, 6),
            "first_detected_at_utc": stamp,
            "angle": angle[:512],
            "relationship_kind": candidate.kind,
            "evidence_groups": [
                {"role": role, "summary": events[0].raw["title"], "record_ids": [event.raw["record_id"] for event in events]}
                for role, events in groups_events
            ],
            "writer_question": writer_question[:1024],
            "why_newsworthy": why[:1024],
            "signal_basis": signal_basis[:1024],
        }

    @staticmethod
    def _fact_detail(facts: tuple[str, ...], event_class: str) -> str:
        labels = {
            "earnings": "ผลประกอบการ/รายได้",
            "market": "ราคา/หุ้น",
            "regulation": "กฎ คดี หรือความเป็นส่วนตัว",
            "customer": "ผู้ใช้หรือลูกค้า",
            "constraint": "ข้อจำกัดหรือความล่าช้า",
            "investment": "การลงทุนหรือกำลังการผลิต",
            "layoffs": "การลดคน",
            "product": "ผลิตภัณฑ์หรือบริการ",
            "competition": "การแข่งขัน",
            "demand": "ความต้องการหรือคำสั่งซื้อ",
            "commodity": "ราคาสินค้าโภคภัณฑ์",
        }
        detail = labels.get(event_class, event_class)
        concrete = ", ".join(facts[:2])
        return f"{detail} ({concrete})" if concrete else detail

    @staticmethod
    def _writer_question(candidate: _Candidate, anchor_label: str, left_detail: str, right_detail: str) -> str:
        questions = {
            "earnings_market": f"หัวข่าวของ {anchor_label} เชื่อม {left_detail} กับ {right_detail} โดยตรงหรือเป็นเพียงเหตุการณ์ใกล้กัน และตัวเลขช่วงเวลาใดยืนยันได้",
            "regulation_customer": f"ประเด็นกฎของ {anchor_label} เปลี่ยน {right_detail} ตามหลักฐานใด หรือเป็นเพียงข้อสันนิษฐาน",
            "regulation_demand": f"กฎของ {anchor_label} เกี่ยวข้องกับ {right_detail} จริงเพียงใดเมื่อเทียบช่วงเวลาและแหล่งอิสระ",
            "constraint_demand": f"{left_detail} ของ {anchor_label} สอดคล้องกับ {right_detail} ในข้อมูลต้นทางหรือไม่",
            "layoffs_investment": f"{left_detail} ของ {anchor_label} เกิดร่วมกับ {right_detail} อย่างไร และมีเอกสารยืนยันหรือไม่",
            "layoffs_competition": f"{left_detail} ของ {anchor_label} เปลี่ยน {right_detail} ตามหลักฐานใด",
            "product_privacy": f"{left_detail} ของ {anchor_label} มีข้อจำกัดด้าน {right_detail} ที่ตรวจสอบได้อย่างไร",
            "product_customer": f"{left_detail} ของ {anchor_label} มีหลักฐานการตอบรับด้าน {right_detail} แบบใด",
            "product_demand": f"{left_detail} ของ {anchor_label} เชื่อมกับ {right_detail} จริงหรือเป็นเพียงการเกิดร่วมกัน",
            "commodity_demand": f"{left_detail} ของ {anchor_label} สัมพันธ์กับ {right_detail} ตามหลักฐานใด",
            "commodity_market": f"หัวข่าวของ {anchor_label} สะท้อน {left_detail} และ {right_detail} จากปัจจัยตลาดเดียวกันหรือไม่",
        }
        return questions.get(candidate.rule, f"หัวข่าวของ {anchor_label} เชื่อม {left_detail} กับ {right_detail} ด้วยหลักฐานเพิ่มเติมใดที่ผู้เขียนควรตรวจ")

    def _private_state(self) -> str:
        return json.dumps({
            "tick_index": self._tick,
            "records": len(self._seen_ids),
            "title_events": len(self._events),
            "angles": len(self._candidates),
            "pending_records": len(self._pending),
        }, ensure_ascii=False, separators=(",", ":"))


__all__ = ["CodeAnglesV2"]
