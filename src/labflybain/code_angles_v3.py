"""Rule based editorial relationship frontend for the Code V3 development pass.

V3 keeps the V2 transport contract, but changes the unit of discovery.  It
indexes title-grounded actors, concrete objects and event types, then joins
only events that share one of those anchors.  This gives the frontend a route
to cross-actor and multi-event relations without making every record pair or
every stakeholder permutation into an angle.

The vocabulary is intentionally small, generic and inspectable.  It is not a
claim that this module understands a headline or can establish causality.
WATCH is the default; SIGNAL is reserved for a title that visibly states a
relationship between its two event roles.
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


_RAW_KEYS = frozenset({"record_id", "observed_at_utc", "source", "title", "url", "text"})
_CHUNK_KEYS = frozenset({"tick_id", "observed_at_utc", "final_chunk", "records"})
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_WORD = re.compile(r"[a-z][a-z0-9]+")

_STOP = frozenset(
    "a an and are as at be been being but by can could did do does for from had has have he her here how i if in into is it its latest may more most my new of on or our over says said she than that the their them there these they this those to was we were what when where which while who will with would you your".split()
)
_ENTITY_STOP = _STOP | frozenset(
    "about after amid around because before behind below between company companies day days first following from get getting here higher home just last lower next now one only other out report reports reported story stocks stock today two up watch week weekend year years".split()
)

# The aliases are generic newsroom vocabulary, deliberately broader than the
# ten frozen issuer aliases used by V2.  A title may also contribute a proper
# noun or model token discovered directly from its visible text.
_ACTOR_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("BOEING", ("boeing",)), ("INTEL", ("intel",)), ("GOOGLE", ("google", "alphabet", "googl")),
    ("MICROSOFT", ("microsoft",)), ("AMAZON", ("amazon",)), ("META", ("meta", "facebook")),
    ("NVIDIA", ("nvidia",)), ("AMD", ("amd",)), ("SAMSUNG", ("samsung",)),
    ("APPLE", ("apple",)), ("WALMART", ("walmart",)), ("DISNEY", ("disney",)),
    ("ALPHABET", ("alphabet",)), ("DELTA AIR LINES", ("delta", "delta air lines")),
    ("ALASKA AIRLINES", ("alaska airlines",)), ("AMERICAN AIRLINES", ("american airlines",)),
    ("UNITED AIRLINES", ("united airlines",)), ("SOUTHWEST AIRLINES", ("southwest airlines",)),
    ("AIRBUS", ("airbus",)), ("LOCKHEED MARTIN", ("lockheed martin",)),
    ("BAIDU", ("baidu",)), ("KAYAK", ("kayak",)), ("PARAMOUNT", ("paramount",)),
    ("T-MOBILE", ("t-mobile", "tmobile")), ("FEDEX", ("fedex",)), ("WALT DISNEY WORLD", ("disney world",)),
    ("FAA", ("faa", "federal aviation administration")), ("FTC", ("ftc", "federal trade commission")),
    ("NASA", ("nasa",)), ("WALL STREET", ("wall street",)),
)

_OBJECT_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("BOEING 737 MAX 9", ("737 max 9", "max 9", "737 max")),
    ("AIRCRAFT", ("aircraft", "airplane", "airplanes", "plane", "planes", "jet", "jets")),
    ("FLIGHTS", ("flight", "flights", "flying", "fly")), ("AIRLINES", ("airline", "airlines")),
    ("CHIPS", ("chip", "chips", "semiconductor", "semiconductors", "processor", "processors")),
    ("AI", ("ai", "artificial intelligence")), ("PC", ("pc", "pcs", "personal computer")),
    ("ARM", ("arm",)), ("BROWSER", ("browser", "browsers", "chrome")),
    ("ANDROID", ("android",)), ("GALAXY", ("galaxy",)), ("SMARTPHONES", ("smartphone", "smartphones", "phone", "phones")),
    ("CLOUD", ("cloud", "clouds")), ("ADVERTISING", ("advertising", "advertisement", "ads")),
    ("DATA", ("data", "privacy")), ("GOLD", ("gold", "bullion")), ("OIL", ("oil", "crude")),
    ("COPPER", ("copper",)), ("INFLATION", ("inflation",)), ("SATCOM", ("satcom", "satellite")),
    ("STREAMING", ("streaming",)), ("THEATERS", ("theater", "theaters", "cinema", "movie", "movies")),
    ("RETAIL", ("retail", "shopping", "shopper", "shoppers")), ("FACTORIES", ("factory", "factories", "plant", "plants")),
    ("INVESTMENT", ("investment", "investments", "capex", "capacity")), ("JOBS", ("jobs", "workforce", "employees")),
)

_EVENT_TERMS: dict[str, tuple[str, ...]] = {
    "financial": ("earnings", "revenue", "profit", "profits", "quarter", "quarterly", "financial", "guidance", "outlook", "forecast", "results", "sales"),
    "market": ("shares", "share", "stock", "stocks", "price", "prices", "market cap", "ticker", "rose", "rises", "rise", "gained", "gain", "fell", "falls", "fall", "dropped", "drop", "down", "upbeat", "increase", "increased", "decline", "declined", "climb", "climbs", "soar", "soars", "slump", "slumps", "plunge", "plunges", "tumbles", "spiked", "higher", "lower", "drives", "driven", "boosts", "boosted"),
    "regulation": ("regulator", "regulators", "regulation", "regulations", "antitrust", "privacy", "lawsuit", "lawsuits", "sued", "probe", "probes", "investigation", "ban", "banned", "rule", "rules", "complaint", "complaints", "restricts", "restriction"),
    "safety": ("safety", "accident", "accidents", "crash", "crashes", "mishap", "mishaps", "accountable", "warning", "warnings", "grounded", "grounding", "recall", "recalls"),
    "operations": ("production", "produces", "production cut", "supply", "delay", "delays", "returning", "return", "returns", "launch", "launched", "launches", "project", "program", "service", "opens", "opening", "support", "expands", "expansion"),
    "availability": ("available", "availability", "returning", "returns", "grounded", "grounding", "halt", "halted", "cancel", "canceled", "cancelled", "flight", "flights"),
    "demand": ("demand", "demands", "orders", "order", "bookings", "booking", "adoption", "adopt", "adopts", "adopted", "buy", "buys", "buying", "purchase", "purchases", "usage", "use", "uses", "downloads", "download", "search", "selection", "sales", "customers", "customer", "users", "user", "travelers", "travellers"),
    "product": ("product", "products", "device", "devices", "phone", "phones", "chip", "chips", "browser", "app", "service", "model", "features", "feature", "release", "released", "releases", "unveil", "unveiled", "unveils", "update", "updates"),
    "workforce": ("layoff", "layoffs", "job cut", "job cuts", "workforce", "furlough", "furloughs", "staff cuts", "jobs", "hiring"),
    "competition": ("rival", "rivals", "compete", "competition", "competitor", "competitors", "challenger", "behind", "race", "market share"),
    "investment": ("investment", "investments", "invests", "investing", "expand", "expands", "expansion", "factory", "factories", "plant", "capacity", "spending", "capex", "hiring", "picks"),
    "macro": ("inflation", "stimulus", "economy", "economic", "interest rates", "rates", "wall street", "market rally", "futures"),
    "media": ("theater", "theaters", "cinema", "movie", "movies", "show", "series", "docuseries", "streaming", "release"),
}

_MARKET_MOVES = frozenset("rose rises rise gained gain fell falls fall dropped drop down upbeat increase increased decline declined climb climbs soar soars slump slumps plunge plunges tumbles spiked higher lower drives driven boosts boosted".split())
_BEHAVIOR = frozenset("demand demands orders order bookings booking adoption adopt adopts adopted buy buys buying purchase purchases usage use uses downloads download search selection sales customers customer users user travelers travellers".split())
_CAUSAL_MARKERS = ("causes", "caused", "cause", "leads to", "led to", "lead to", "drives", "driven by", "drive", "boosts", "boosted", "boost", "hurts", "hurt", "weighs on", "prompted", "triggers", "triggered", "results in", "resulted in", "spurs", "spurred", "pushes", "pushed", "because", "due to", "affects", "impacts", "following", "after")
_POSITIVE = frozenset("rise rises rose up upbeat gain gains gained growth grew grows strong beats beat raises raised increase increased expand expands expansion invest invests investment demand adoption".split())
_NEGATIVE = frozenset("fall falls fell down drop drops dropped decline declined weak cuts cut shortage shortages delay delays constrained constraint layoffs layoff lawsuit ban banned warning warns slump slumps plunge plunges grounded crash crashes".split())

_PAIR_NAMES = {
    frozenset(("financial", "market")): "financial_market", frozenset(("financial", "demand")): "financial_demand",
    frozenset(("financial", "investment")): "financial_investment", frozenset(("regulation", "safety")): "regulation_safety",
    frozenset(("regulation", "operations")): "regulation_operations", frozenset(("regulation", "demand")): "regulation_demand",
    frozenset(("safety", "availability")): "safety_availability", frozenset(("safety", "demand")): "safety_demand",
    frozenset(("operations", "availability")): "operations_availability", frozenset(("operations", "demand")): "operations_demand",
    frozenset(("operations", "market")): "operations_market", frozenset(("product", "demand")): "product_demand",
    frozenset(("product", "market")): "product_market", frozenset(("product", "competition")): "product_competition",
    frozenset(("workforce", "investment")): "workforce_investment", frozenset(("workforce", "competition")): "workforce_competition",
    frozenset(("workforce", "market")): "workforce_market", frozenset(("competition", "market")): "competition_market",
    frozenset(("competition", "demand")): "competition_demand", frozenset(("investment", "operations")): "investment_operations",
    frozenset(("investment", "market")): "investment_market", frozenset(("macro", "market")): "macro_market",
    frozenset(("macro", "demand")): "macro_demand", frozenset(("media", "demand")): "media_demand",
    frozenset(("media", "market")): "media_market", frozenset(("product", "operations")): "product_operations",
}
_CLASS_LABEL = {
    "financial": "financial results", "market": "market movement", "regulation": "regulatory action",
    "safety": "safety event", "operations": "operational change", "availability": "availability or access",
    "demand": "customer or user behavior", "product": "product or service", "workforce": "workforce change",
    "competition": "competitive pressure", "investment": "investment or capacity", "macro": "macro backdrop", "media": "media release",
}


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


def _contains(text: str, phrase: str) -> bool:
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(phrase) + r"(?![a-z0-9])", text))


def _source(value: str) -> str:
    try:
        host = (urlsplit(value if "://" in value else "https://" + value).hostname or "").casefold().rstrip(".")
        if host.startswith("www."):
            host = host[4:]
        return host.encode("idna").decode("ascii") if host else ""
    except (ValueError, UnicodeError):
        return ""


def _proper_tokens(title: str) -> tuple[str, ...]:
    values: list[str] = []
    for match in re.finditer(r"\b[A-Z][A-Za-z0-9&.-]{2,}\b", title):
        token = match.group(0)
        if match.start() == 0 or token.casefold() in _ENTITY_STOP or token.upper() in {"AI", "PC", "US", "UK", "CEO"}:
            continue
        canonical = token.casefold()
        if canonical not in values:
            values.append(canonical)
    return tuple(values)


def _actors(title: str) -> tuple[str, ...]:
    surface = _normal(title)
    values: list[str] = []
    for canonical, aliases in _ACTOR_ALIASES:
        if any(_contains(surface, _normal(alias)) for alias in aliases):
            values.append(canonical)
    # Proper nouns make the extractor useful for actors outside the frozen list.
    for token in _proper_tokens(title):
        if token not in {v.casefold() for v in values} and token not in {"max", "jan", "friday", "wall", "street"}:
            values.append("ACTOR:" + token.upper())
    return tuple(dict.fromkeys(values))


def _objects(title: str, actors: tuple[str, ...]) -> tuple[str, ...]:
    surface = _normal(title)
    values: list[str] = []
    for canonical, aliases in _OBJECT_ALIASES:
        if any(_contains(surface, _normal(alias)) for alias in aliases):
            values.append(canonical)
    # Keep visible model names and number-bearing product references as objects.
    for match in re.finditer(r"\b(?:[A-Z][A-Za-z0-9.-]{2,}|\d{2,4})(?:\s+(?:[A-Z][A-Za-z0-9.-]{1,}|\d{1,4})){0,2}\b", title):
        phrase = _normal(match.group(0))
        if phrase and phrase not in {a.casefold() for a in actors} and phrase not in {"jan", "friday"}:
            values.append("MODEL:" + phrase.upper())
    # Topic nouns are concrete only when the vocabulary names an object or
    # industry.  Generic words such as "company" and "market" are excluded.
    for token in _WORD.findall(surface):
        if token in {"air", "company", "companies", "market", "markets", "news", "world", "home", "day", "weekend"}:
            continue
        if token in {"aircraft", "airline", "airlines", "flight", "flights", "chip", "chips", "semiconductor", "browser", "chrome", "android", "galaxy", "phone", "phones", "cloud", "data", "privacy", "gold", "oil", "copper", "inflation", "satcom", "satellite", "retail", "theaters", "theater", "streaming", "factory", "factories", "plant", "plants", "jobs", "workforce"}:
            values.append("TOPIC:" + token.upper())
    return tuple(dict.fromkeys(values))


def _class_terms(title: str) -> dict[str, tuple[str, ...]]:
    surface = _normal(title)
    return {name: tuple(term for term in terms if _contains(surface, term)) for name, terms in _EVENT_TERMS.items()}


def _classes(title: str, terms: dict[str, tuple[str, ...]]) -> frozenset[str]:
    classes = {name for name, found in terms.items() if found}
    words = set(_WORD.findall(_normal(title)))
    if "market" in classes and not (words & _MARKET_MOVES and words.intersection({"share", "shares", "stock", "stocks", "price", "prices", "ticker", "tickers"})):
        classes.discard("market")
    if "demand" in classes and not words.intersection(_BEHAVIOR):
        classes.discard("demand")
    if "product" in classes and not any(term in words for term in ("product", "device", "phone", "phones", "chip", "chips", "browser", "app", "service", "model", "features", "feature", "release", "released", "releases", "unveil", "unveiled", "unveils", "update", "updates")):
        classes.discard("product")
    if "financial" in classes and not words.intersection({"earnings", "revenue", "profit", "profits", "quarter", "quarterly", "financial", "guidance", "outlook", "forecast", "results"}):
        classes.discard("financial")
    if "macro" in classes and not words.intersection({"inflation", "stimulus", "economy", "economic", "futures", "rates"}):
        classes.discard("macro")
    return frozenset(classes)


def _polarity(title: str) -> int:
    words = set(_WORD.findall(_normal(title)))
    pos, neg = len(words & _POSITIVE), len(words & _NEGATIVE)
    return 1 if pos > neg else -1 if neg > pos else 0


def _causal(title: str) -> str | None:
    surface = _normal(title)
    return next((marker for marker in _CAUSAL_MARKERS if _contains(surface, marker)), None)


def _jaccard(left: frozenset[str], right: frozenset[str]) -> float:
    return len(left & right) / max(1, len(left | right))


@dataclass(frozen=True)
class _Event:
    raw: dict[str, Any]
    tick: int
    order: int
    title_key: str
    tokens: frozenset[str]
    actors: tuple[str, ...]
    objects: tuple[str, ...]
    classes: frozenset[str]
    terms: dict[str, tuple[str, ...]]
    polarity: int
    causal: str | None
    source: str

    def identity(self, event_class: str) -> tuple[Any, ...]:
        facts = tuple(dict.fromkeys(self.terms.get(event_class, ())))
        return (event_class, self.actors, self.objects, facts, self.polarity)


@dataclass
class _Candidate:
    key: str
    rule: str
    left_class: str
    right_class: str
    bridge: str
    actors: tuple[str, ...]
    objects: tuple[str, ...]
    left: list[_Event] = field(default_factory=list)
    right: list[_Event] = field(default_factory=list)
    context: list[_Event] = field(default_factory=list)
    direct: bool = False
    first_tick: int = 0


class CodeAnglesV3:
    """Stateful, chronological Code V3 processor."""

    def __init__(self) -> None:
        self._events: list[_Event] = []
        self._event_by_id: dict[str, _Event] = {}
        self._index: dict[str, list[_Event]] = defaultdict(list)
        self._candidates: dict[str, _Candidate] = {}
        self._candidate_index: dict[str, set[str]] = defaultdict(set)
        self._dirty: set[str] = set()
        self._emitted: dict[str, tuple[str, frozenset[str]]] = {}
        self._seen_ids: set[str] = set()
        self._seen_titles: set[str] = set()
        self._pending: list[dict[str, Any]] = []
        self._pending_ids: set[str] = set()
        self._pending_time: str | None = None
        self._previous_time: str | None = None
        self._tick = -1
        self.last_candidate_count = 0
        self.last_omitted_count = 0
        self.last_near_copy_count = 0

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
            return self._empty_output()
        self._tick += 1
        pending = self._pending
        self._pending, self._pending_ids, self._pending_time = [], set(), None
        new_events: list[_Event] = []
        for raw in pending:
            self._seen_ids.add(raw["record_id"])
            event = self._ingest(raw)
            if event is not None:
                new_events.append(event)
        self._previous_time = stamp
        for event in new_events:
            self._join_event(event)
        self._augment_context(new_events)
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

    def _ingest(self, raw: dict[str, Any]) -> _Event | None:
        title_key = _normal(raw["title"])
        if not title_key or title_key in self._seen_titles:
            return None
        terms = _class_terms(raw["title"])
        classes = _classes(raw["title"], terms)
        if len(classes) < 1:
            return None
        actors = _actors(raw["title"])
        objects = _objects(raw["title"], actors)
        tokens = frozenset(token for token in _WORD.findall(title_key) if token not in _STOP)
        # Event-level near-copy suppression is stricter than exact title
        # dedup, but only when actor, object and event class agree.
        for prior in self._events:
            if not (set(actors) & set(prior.actors) or set(objects) & set(prior.objects)):
                continue
            if not (classes & prior.classes):
                continue
            if _jaccard(tokens, prior.tokens) >= 0.70:
                self.last_near_copy_count += 1
                return None
        self._seen_titles.add(title_key)
        event = _Event(raw=raw, tick=self._tick, order=len(self._events), title_key=title_key, tokens=tokens,
                       actors=actors, objects=objects, classes=classes, terms=terms,
                       polarity=_polarity(raw["title"]), causal=_causal(raw["title"]), source=_source(raw["source"]))
        self._events.append(event)
        self._event_by_id[raw["record_id"]] = event
        for key in (*["actor:" + value for value in actors], *["object:" + value for value in objects]):
            self._index[key].append(event)
        return event

    def _join_event(self, event: _Event) -> None:
        related: dict[str, _Event] = {}
        for key in (*["actor:" + value for value in event.actors], *["object:" + value for value in event.objects]):
            for prior in self._index.get(key, ()):
                if prior.raw["record_id"] != event.raw["record_id"]:
                    related[prior.raw["record_id"]] = prior
        for prior in sorted(related.values(), key=lambda item: item.order):
            self._consider_pair(prior, event)

    @staticmethod
    def _concrete_overlap(first: _Event, second: _Event) -> tuple[str, ...]:
        shared = set(first.objects) & set(second.objects)
        return tuple(sorted(value for value in shared if value not in {"AIRCRAFT", "FLIGHTS", "AIRLINES", "RETAIL", "JOBS", "INVESTMENT"}))

    def _consider_pair(self, first: _Event, second: _Event) -> None:
        shared_actors = tuple(sorted(set(first.actors) & set(second.actors)))
        shared_objects = self._concrete_overlap(first, second)
        if not shared_actors and not shared_objects:
            return
        # A single stable bridge prevents the same two events becoming one
        # angle per overlapping noun. Objects are more specific than actors.
        bridge = shared_objects[0] if shared_objects else shared_actors[0]
        cross_actor = bool(set(first.actors) and set(second.actors) and not shared_actors)
        if cross_actor and not shared_objects:
            return
        for left_class in sorted(first.classes):
            for right_class in sorted(second.classes):
                if left_class == right_class:
                    continue
                pair = frozenset((left_class, right_class))
                rule = _PAIR_NAMES.get(pair)
                if rule is None:
                    # The fallback still names the concrete event types and is
                    # allowed only with an actor/object bridge.
                    rule = "relationship_" + "_".join(sorted(pair))
                if cross_actor and pair in {frozenset(("media", "market")), frozenset(("media", "demand"))} and not shared_objects:
                    continue
                ordered = (left_class, right_class) if left_class < right_class else (right_class, left_class)
                actor_key = ",".join(sorted(set(first.actors) | set(second.actors)))
                object_key = ",".join(sorted(set(first.objects) | set(second.objects)))
                facts = ",".join(first.terms.get(left_class, ())) + "|" + ",".join(second.terms.get(right_class, ()))
                key_material = "|".join((rule, ordered[0], ordered[1], bridge, actor_key, object_key, facts, str(first.polarity), str(second.polarity)))
                key = hashlib.sha256(("angle-v3|" + key_material).encode("utf-8")).hexdigest()
                candidate = self._candidates.get(key)
                if candidate is None:
                    candidate = _Candidate(key=key, rule=rule, left_class=ordered[0], right_class=ordered[1], bridge=bridge,
                                           actors=tuple(sorted(set(first.actors) | set(second.actors))),
                                           objects=tuple(sorted(set(first.objects) | set(second.objects))), first_tick=self._tick)
                    self._candidates[key] = candidate
                    for index_key in (*["actor:" + value for value in candidate.actors], *["object:" + value for value in candidate.objects]):
                        self._candidate_index[index_key].add(key)
                self._dirty.add(key)
                # Put each event in its canonical side and retain distinct
                # event identities, rather than publisher copies.
                left, right = (first, second) if left_class == ordered[0] else (second, first)
                self._append_identity(candidate.left, left, candidate.left_class)
                self._append_identity(candidate.right, right, candidate.right_class)
                candidate.direct = candidate.direct or self._direct_pair(first, second, left_class, right_class)

    @staticmethod
    def _direct_pair(first: _Event, second: _Event, first_class: str, second_class: str) -> bool:
        for event in (first, second):
            if event.causal and first_class in event.classes and second_class in event.classes:
                return True
        return False

    @staticmethod
    def _append_identity(items: list[_Event], event: _Event, event_class: str) -> None:
        identity = event.identity(event_class)
        if all(item.identity(event_class) != identity for item in items):
            items.append(event)

    def _augment_context(self, new_events: list[_Event]) -> None:
        if not new_events:
            return
        candidate_keys: set[str] = set()
        for event in new_events:
            for index_key in (*["actor:" + value for value in event.actors], *["object:" + value for value in event.objects]):
                candidate_keys.update(self._candidate_index.get(index_key, ()))
        for candidate_key in candidate_keys:
            candidate = self._candidates[candidate_key]
            used = {event.raw["record_id"] for event in candidate.left + candidate.right}
            if not used:
                continue
            for event in new_events:
                if event.raw["record_id"] in used or not (set(event.actors) & set(candidate.actors) or set(event.objects) & set(candidate.objects)):
                    continue
                # Context can enrich an existing question only when it adds a
                # genuinely different event type, actor or object.
                if event.classes & {candidate.left_class, candidate.right_class} and set(event.objects) <= set(candidate.objects) and set(event.actors) <= set(candidate.actors):
                    continue
                if event.raw["record_id"] not in used:
                    if len(candidate.context) < 5:
                        candidate.context.append(event)
                        self._dirty.add(candidate.key)

    @staticmethod
    def _display(value: str) -> str:
        return value.split(":", 1)[1].replace("_", " ") if ":" in value else value.replace("_", " ")

    def _render(self, candidate: _Candidate, stamp: str) -> dict[str, Any] | None:
        left = sorted(candidate.left, key=lambda event: event.order)
        left_ids = {x.raw["record_id"] for x in left}
        right = sorted((event for event in candidate.right if event.raw["record_id"] not in left_ids), key=lambda event: event.order)
        if not left or not right:
            return None
        used = {event.raw["record_id"] for event in left + right}
        groups: list[tuple[str, list[_Event]]] = [(candidate.left_class, left), (candidate.right_class, right)]
        extra = [event for event in sorted(candidate.context, key=lambda item: item.order) if event.raw["record_id"] not in used]
        for index, event in enumerate(extra, start=3):
            groups.append((f"context_{index}", [event]))
        ids: list[str] = []
        group_payload: list[dict[str, Any]] = []
        for role, events in groups:
            group_ids = [event.raw["record_id"] for event in events if event.raw["record_id"] not in ids]
            if not group_ids:
                continue
            ids.extend(group_ids)
            group_payload.append({"role": role, "summary": events[0].raw["title"], "record_ids": group_ids})
        if len(group_payload) < 2:
            return None
        # Transport evidence in observed order even though group roles are
        # canonicalized by event type.
        all_group_events = [event for _, events in groups for event in events]
        ids = [event.raw["record_id"] for event in sorted(all_group_events, key=lambda item: item.order)]
        bridge = self._display(candidate.bridge)
        left_label, right_label = _CLASS_LABEL.get(candidate.left_class, candidate.left_class), _CLASS_LABEL.get(candidate.right_class, candidate.right_class)
        kind = "DIRECT_LINK" if candidate.direct and not extra else "POSSIBLE_LINK"
        if not candidate.direct and len(candidate.actors) > 1 and candidate.objects:
            kind = "SHARED_TREND"
        if candidate.direct and left and right and left[0].polarity and right[0].polarity and left[0].polarity != right[0].polarity and {candidate.left_class, candidate.right_class} == {"financial", "market"}:
            kind = "CONTRAST"
        state = "SIGNAL" if kind == "DIRECT_LINK" else "WATCH"
        actors = [self._display(value) for value in candidate.actors]
        objects = [self._display(value) for value in candidate.objects]
        entities = list(dict.fromkeys(actors + objects))[:20]
        anchor = ", ".join(entities[:4]) or bridge
        angle = f"{anchor}: {left_label} and {right_label} form a grounded editorial question around {bridge}."
        relation = f"The first evidence group reports {left_label}; the second reports {right_label}. They share the concrete title anchor {bridge}. The headline evidence supports a question for reporting, not a causal conclusion."
        if kind == "DIRECT_LINK":
            relation = f"A headline explicitly links {left_label} and {right_label} around {bridge}; the second group is retained as independent evidence for the same relationship."
        writer_question = f"For {anchor}, do the {left_label} and {right_label} refer to the same event or mechanism, and what primary document, timing or metric would verify the link around {bridge}?"
        affected = "customers, workers, airlines, investors or users" if {candidate.left_class, candidate.right_class} & {"demand", "workforce", "availability"} else "customers, counterparties and investors"
        why = f"The relationship could affect {affected}; a writer can test its scope and materiality using the cited headlines and primary sources."
        facts = ", ".join(dict.fromkeys(candidate.left[0].terms.get(candidate.left_class, ()) + candidate.right[0].terms.get(candidate.right_class, ())))
        basis = f"Observed title facts: {facts or candidate.left_class + ' and ' + candidate.right_class}; shared anchor: {bridge}; evidence comes from raw titles only."
        confidence = min(0.95, 0.52 + 0.05 * min(5, len(ids)) + (0.1 if candidate.direct else 0.0) + (0.03 if len(candidate.actors) > 1 else 0.0))
        return {
            "state": state, "discovery_id": "code-v3-" + candidate.key, "label": "title-grounded editorial relationship",
            "entities": entities or [bridge], "relation": relation[:2000], "evidence_record_ids": ids,
            "confidence": round(confidence, 6), "first_detected_at_utc": stamp, "angle": angle[:1000],
            "relationship_kind": kind, "evidence_groups": group_payload, "writer_question": writer_question[:1500],
            "why_newsworthy": why[:1500], "signal_basis": basis[:1500],
        }

    def _output(self, stamp: str) -> dict[str, Any]:
        rendered: list[tuple[float, str, dict[str, Any], frozenset[str], str]] = []
        dirty_keys = sorted(self._dirty)
        processed_keys: set[str] = set()
        rendered_keys: set[str] = set()
        for key in dirty_keys:
            candidate = self._candidates[key]
            item = self._render(candidate, stamp)
            if item is None:
                processed_keys.add(key)
                continue
            ids = frozenset(item["evidence_record_ids"])
            previous = self._emitted.get(key)
            if previous and previous[0] == item["state"] and not (ids - previous[1]):
                processed_keys.add(key)
                continue
            if previous:
                item["first_detected_at_utc"] = previous[2] if len(previous) > 2 else item["first_detected_at_utc"]
            rendered.append((float(item["confidence"]), key, item, ids, item["first_detected_at_utc"]))
            rendered_keys.add(key)
        rendered.sort(key=lambda row: (-row[0], row[1]))
        output: list[dict[str, Any]] = []
        self.last_candidate_count = len(rendered)
        for _, key, item, ids, first in rendered:
            if len(output) >= 128:
                break
            encoded = json.dumps({"private_state": self._private_state(), "discoveries": output + [item]}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            if len(encoded) > 256000:
                continue
            output.append(item)
        for item in output:
            self._emitted[item["discovery_id"].removeprefix("code-v3-")] = (item["state"], frozenset(item["evidence_record_ids"]), item["first_detected_at_utc"])
        emitted_keys = {item["discovery_id"].removeprefix("code-v3-") for item in output}
        self._dirty.difference_update(processed_keys | emitted_keys)
        self.last_omitted_count = len(rendered) - len(output)
        return {"private_state": self._private_state(), "discoveries": output}

    def _empty_output(self) -> dict[str, Any]:
        return {"private_state": self._private_state(), "discoveries": []}

    def _private_state(self) -> str:
        return json.dumps({"tick_index": self._tick, "records": len(self._seen_ids), "title_events": len(self._events), "angles": len(self._candidates), "near_copy_suppressed": self.last_near_copy_count}, ensure_ascii=False, separators=(",", ":"))


__all__ = ["CodeAnglesV3"]
