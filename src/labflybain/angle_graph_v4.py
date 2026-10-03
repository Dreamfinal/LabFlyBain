"""Deterministic raw-headline event graph used by the V4 development engines.

V4 deliberately removes the D-062 runtime matrix.  The old matrix remains
training/regression evidence only.  This module consumes *only* chronological
raw news records and turns them into:

1. deduplicated title-grounded events,
2. grounded pair edges,
3. pair and 3-event editorial-angle candidates.

The graph is intentionally deterministic and inspectable.  It does not claim
language understanding or causality.  WATCH is the normal output downstream;
a DIRECT_LINK is allowed only when a raw title visibly contains a relationship
marker and both event roles are present in that title.

The key design change from V3 is that company identity is never sufficient by
itself for a cross-event edge.  Actor-only edges require a compatible role
motif plus distinct topical facts.  Generic objects such as "AI" or "aircraft"
also need a second bridge.  This prevents Intel/Boeing/Alphabet from becoming
giant all-to-all components merely because many headlines name the same firm.
"""
from __future__ import annotations

import hashlib
import html
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping

from .atomic_facts_v4 import AtomicFactIndex, extract_atomic_facts


_WORD = re.compile(r"[a-z0-9]+")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")

_STOP = frozenset(
    """
    a an and are as at be been being by for from had has have he her his how i
    if in into is it its may more most new of on or our over says said she than
    that the their them there these they this those to was we were what when
    where which while who will with would you your today latest report reports
    reported story stories update updates live watch why here amid after before
    around about through via during near into onto out off up down
    """.split()
)

_NOISE_ENTITY = frozenset(
    """
    Inc Corp Corporation LLC Ltd Limited PLC Holdings Group News Market Markets
    Stock Stocks Shares Share Wall Street Nasdaq NYSE Reuters Friday January
    Monday Tuesday Wednesday Thursday Saturday Sunday Today Daily US USA U.S
    UK CEO CFO AI PC TV AM PM EST EDT GMT By The Here News
    """.casefold().split()
)

_GENERIC_TOPICS = frozenset(
    """
    company companies business businesses market markets stock stocks shares
    share news report reports today year years week weeks day days people world
    latest says said would could may one two three first next new best million mixed weigh weighs weighing nasdaq nyse amex january february march april june july august september october november december monday tuesday wednesday thursday friday saturday sunday
    """.split()
)

# These aliases are vocabulary, not answers from the development feed.  Generic
# proper-name extraction below allows unseen actors too.
_ACTOR_ALIASES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Boeing", ("boeing",)),
    ("Intel", ("intel",)),
    ("Google", ("google", "alphabet")),
    ("Microsoft", ("microsoft",)),
    ("Amazon", ("amazon",)),
    ("Meta", ("meta", "facebook")),
    ("Nvidia", ("nvidia",)),
    ("AMD", ("amd",)),
    ("Samsung", ("samsung",)),
    ("Apple", ("apple",)),
    ("Walmart", ("walmart",)),
    ("Disney", ("disney",)),
    ("Alibaba", ("alibaba",)),
    ("Gilead", ("gilead",)),
    ("AT&T", ("at&t", "at and t")),
    ("Verizon", ("verizon",)),
    ("T-Mobile", ("t-mobile", "tmobile")),
    ("FedEx", ("fedex",)),
    ("Alaska Airlines", ("alaska airlines",)),
    ("American Airlines", ("american airlines",)),
    ("United Airlines", ("united airlines",)),
    ("Delta", ("delta", "delta air lines")),
    ("Airbus", ("airbus",)),
    ("FAA", ("faa", "federal aviation administration")),
    ("FTC", ("ftc", "federal trade commission")),
    ("NASA", ("nasa",)),
    ("UMC", ("umc", "united microelectronics")),
    ("Baidu", ("baidu",)),
    ("Kayak", ("kayak",)),
    ("Hugging Face", ("hugging face",)),
    ("Akasa Air", ("akasa", "akasa air")),
    ("Avolon", ("avolon",)),
    ("ZEEL", ("zeel", "zee entertainment")),
)

_OBJECT_ALIASES: tuple[tuple[str, tuple[str, ...], bool], ...] = (
    ("737 MAX", ("737 max", "max 8", "max 9", "max 10", "max 8s", "max 9s", "max 10s"), True),
    ("aircraft", ("aircraft", "airplane", "airplanes", "jet", "jets"), False),
    ("flight", ("flight", "flights", "flying"), False),
    ("airline", ("airline", "airlines"), False),
    ("chip", ("chip", "chips", "semiconductor", "semiconductors", "processor", "processors"), False),
    ("foundry", ("foundry", "wafer", "12nm", "nanometer"), True),
    ("memory", ("memory", "lpddr", "lpddr5", "lpddr5x", "dram"), True),
    ("CPU", ("cpu", "cpus", "processor", "processors"), False),
    ("data center", ("data center", "datacenter", "data centres", "data centers"), True),
    ("wearable", ("wear os", "wearable", "wearables", "smartwatch", "watch"), True),
    ("AI", ("ai", "artificial intelligence", "generative ai"), False),
    ("PC", ("pc", "pcs", "personal computer", "notebook", "laptop", "desktop", "desktops"), False),
    ("Chrome", ("chrome", "browser", "browsers"), True),
    ("Android", ("android", "android auto"), True),
    ("Pixel", ("pixel", "pixel 9", "pixel phone"), True),
    ("Galaxy", ("galaxy", "galaxy s24", "galaxy book"), True),
    ("phone", ("phone", "phones", "smartphone", "smartphones"), False),
    ("cloud", ("cloud", "cloud computing"), False),
    ("advertising", ("advertising", "advertiser", "advertisers", "ads", "google ads"), False),
    ("search", ("search", "searches", "seo"), False),
    ("privacy", ("privacy", "incognito", "tracking", "cookies", "cookie"), True),
    ("streaming", ("streaming", "disney+", "hotstar"), True),
    ("theater", ("theater", "theaters", "cinema", "movie", "movies"), False),
    ("theme park", ("theme park", "disneyland", "disney world", "attraction", "ride"), True),
    ("hotel", ("hotel", "hotels"), True),
    ("VR", ("vr", "virtual reality", "immersive"), True),
    ("game", ("game", "gaming", "lorcana"), False),
    ("retail", ("retail", "retailer", "retailers", "shopping", "shopper", "shoppers"), False),
    ("grocery", ("grocery", "groceries"), True),
    ("factory", ("factory", "factories", "plant", "plants"), False),
    ("workforce", ("jobs", "job", "workforce", "employees", "workers", "layoffs", "layoff"), False),
    ("telecom", ("telecom", "wireless", "mobile network", "network outage"), False),
    ("pharma", ("drug", "drugs", "medicine", "pharma", "biotech"), False),
    ("gold", ("gold", "bullion"), True),
    ("oil", ("oil", "crude", "petroleum"), True),
    ("copper", ("copper",), True),
    ("inflation", ("inflation", "cpi"), True),
    ("interest rate", ("interest rate", "interest rates", "rates", "fed rate"), True),
    ("satellite", ("satellite", "satcom"), True),
    ("delivery", ("delivery", "deliveries", "shipment", "shipments"), False),
    ("supply chain", ("supply chain", "supplier", "suppliers"), True),
)

# A title may have more than one role.  The terms are broad on purpose; edge
# rules below are responsible for rejecting weak combinations.
_ROLE_TERMS: dict[str, tuple[str, ...]] = {
    "financial": (
        "earnings", "revenue", "profit", "profits", "loss", "losses", "quarter",
        "quarterly", "guidance", "outlook", "forecast", "results", "sales",
        "margin", "margins", "financial", "monetize", "monetizing",
    ),
    "market": (
        "shares", "stock", "stocks", "price target", "target price", "tumbles",
        "tumble", "slumps", "slump", "plunges", "plunge", "rallies", "rally",
        "rises", "rise", "rose", "falls", "fall", "fell", "gains", "gain",
        "drops", "drop", "dip", "dips", "slip", "slips", "outperforms", "outperform", "underperforms", "premarket", "futures", "wall street",
    ),
    "analyst": (
        "analyst", "analysts", "rating", "ratings", "price target", "pt",
        "upgrade", "downgrade", "overweight", "underweight", "buy rating",
    ),
    "ownership": (
        "holdings", "stake", "position", "institutional", "fund", "trim",
        "raises stock holdings", "buys shares", "sells shares", "filing", "lifted", "trimmed",
        "sells", "sold", "sell", "selling", "asset", "assets", "divest", "divestiture", "position",
    ),
    "governance": (
        "ceo", "executive", "leadership", "accountable", "accountability", "responsibility", "board",
    ),
    "regulation": (
        "regulator", "regulators", "faa", "ftc", "approval", "approved",
        "certification", "certify", "clearance", "clears", "permission", "restricts", "restriction", "rule", "rules",
        "antitrust", "probe", "investigation", "ban", "banned", "compliance",
    ),
    "safety": (
        "safety", "grounded", "grounding", "incident", "accident", "crash",
        "wheel comes off", "door plug", "warning", "recall", "inspection",
        "quality control", "quality",
    ),
    "supply": (
        "supply", "shortage", "constraint", "constraints", "delivery", "deliveries",
        "shipment", "shipments", "order backlog", "capacity", "supplier", "suppliers",
    ),
    "production": (
        "production", "factory", "factories", "plant", "plants", "manufacturing",
        "manufacture", "foundry", "wafer", "output", "build rate",
    ),
    "availability": (
        "available", "availability", "returns to service", "returning to the air",
        "return to service", "resume", "resumes", "reopen", "launch", "release",
        "rollout", "permission", "support", "supported", "unusable", "outage", "offline", "down for",
        "cancel", "canceled", "cancelled", "close", "closes", "closed", "closing", "shutdown", "shuts",
    ),
    "demand": (
        "demand", "orders", "order", "bookings", "booking", "adoption", "adopt",
        "usage", "use", "users", "customers", "customer", "buyers", "buyer",
        "purchase", "purchases", "search", "searches", "selection", "filter", "filters", "compare", "compares", "spiked", "interest",
    ),
    "product": (
        "product", "products", "device", "devices", "phone", "phones", "chip",
        "chips", "browser", "app", "model", "feature", "features", "launch",
        "release", "unveils", "unveil", "update", "updates", "version", "render", "renders", "camera",
        "memory", "cpu", "cpus", "extension", "extensions", "tool", "tools", "items", "redesign",
    ),
    "technology": (
        "technology", "ai", "artificial intelligence", "arm", "cloud",
        "vr", "virtual reality", "software", "hardware", "platform", "chip",
        "semiconductor", "browser", "android", "wear os", "wearable", "memory", "cpu", "data center", "datacenter", "foundry", "innovation",
    ),
    "partnership": (
        "partner", "partners", "partnership", "deal", "agreement", "join forces",
        "teams up", "collaboration", "works with", "working on", "join", "joins", "selected", "picks", "chooses",
    ),
    "competition": (
        "rival", "rivals", "competition", "competitor", "competitors", "race",
        "market share", "behind", "versus", "vs", "challenger",
    ),
    "workforce": (
        "layoff", "layoffs", "job cuts", "jobs cut", "workforce", "employees",
        "workers", "hiring", "staff", "furlough",
    ),
    "investment": (
        "investment", "invests", "investing", "spending", "capex", "capacity",
        "expansion", "expand", "factory", "plant", "funding",
    ),
    "reliability": (
        "outage", "service disruption", "failure", "failures", "bug",
        "problem", "problems", "issue", "issues", "broken", "access", "can't access",
        "cannot access", "unable to access", "unusable", "stops working",
    ),
    "privacy": (
        "privacy", "tracking", "incognito", "cookie", "cookies", "data collection",
        "personal data", "surveillance",
    ),
    "legal": (
        "lawsuit", "sued", "court", "legal", "complaint", "settlement",
        "whistleblower", "liability", "blame",
    ),
    "content": (
        "movie", "movies", "series", "docuseries", "show", "streaming", "disney+",
        "hotstar", "theater", "cinema", "content", "game", "lorcana",
    ),
    "distribution": (
        "theater", "streaming", "release", "channel", "distribution", "hotel",
        "store", "stores", "online", "platform",
    ),
    "pricing": (
        "price", "prices", "pricing", "cost", "costs", "cash", "award", "fee", "fees", "cheap",
        "cheaper", "discount", "premium",
    ),
    "sustainability": (
        "natural gas", "emissions", "energy", "water", "climate", "sustainable",
        "sustainability", "environmental",
    ),
    "macro": (
        "inflation", "economy", "economic", "interest rates", "rates", "stimulus",
        "fed", "cpi", "macro",
    ),
    "commodity": (
        "gold", "oil", "crude", "copper", "bullion", "commodity",
    ),
}

_ROLE_LABELS = {
    "financial": "ผลประกอบการ/แนวโน้ม",
    "market": "ปฏิกิริยาตลาด",
    "analyst": "มุมมองนักวิเคราะห์",
    "ownership": "การถือครองของนักลงทุน",
    "governance": "governance/accountability",
    "regulation": "กฎ/การอนุมัติ",
    "safety": "ความปลอดภัย/คุณภาพ",
    "supply": "อุปทาน/การส่งมอบ",
    "production": "การผลิต/กำลังการผลิต",
    "availability": "ความพร้อมใช้งาน",
    "demand": "พฤติกรรมลูกค้า/อุปสงค์",
    "product": "ผลิตภัณฑ์",
    "technology": "เทคโนโลยี",
    "partnership": "พันธมิตร/ข้อตกลง",
    "competition": "การแข่งขัน",
    "workforce": "แรงงาน",
    "investment": "การลงทุน/จัดสรรทุน",
    "reliability": "ความน่าเชื่อถือของบริการ",
    "privacy": "ข้อมูล/ความเป็นส่วนตัว",
    "legal": "กฎหมาย/ความรับผิด",
    "content": "เนื้อหา/ประสบการณ์",
    "distribution": "ช่องทางจัดจำหน่าย",
    "pricing": "ราคา/ต้นทุน",
    "sustainability": "พลังงาน/สิ่งแวดล้อม",
    "macro": "ปัจจัยมหภาค",
    "commodity": "สินค้าโภคภัณฑ์",
}

_AFFECTED_BY_ROLE = {
    "financial": ("investors",),
    "market": ("investors",),
    "analyst": ("investors",),
    "ownership": ("shareholders", "fund managers"),
    "governance": ("shareholders", "customers", "counterparties"),
    "regulation": ("customers", "regulated firms"),
    "safety": ("customers", "operators"),
    "supply": ("buyers", "suppliers"),
    "production": ("buyers", "suppliers"),
    "availability": ("customers", "operators"),
    "demand": ("customers", "sellers"),
    "product": ("users", "buyers"),
    "technology": ("users", "developers"),
    "partnership": ("partners", "customers"),
    "competition": ("customers", "rivals"),
    "workforce": ("workers",),
    "investment": ("investors", "suppliers"),
    "reliability": ("users", "customers"),
    "privacy": ("users",),
    "legal": ("customers", "shareholders"),
    "content": ("audiences",),
    "distribution": ("customers", "distributors"),
    "pricing": ("buyers", "sellers"),
    "sustainability": ("communities", "operators"),
    "macro": ("households", "investors"),
    "commodity": ("buyers", "producers"),
}

# Actor-only edges are permitted only for these role pairs, because the pair
# itself supplies a plausible editorial mechanism.  Other role pairs need a
# shared object or a shared topical bridge.
_ACTOR_ROLE_PAIRS = frozenset(
    frozenset(pair)
    for pair in (
        ("financial", "market"), ("financial", "analyst"), ("financial", "investment"),
        ("financial", "workforce"), ("market", "analyst"), ("market", "ownership"),
        ("market", "competition"), ("market", "macro"), ("market", "commodity"),
        ("regulation", "safety"), ("regulation", "supply"), ("regulation", "availability"),
        ("regulation", "partnership"), ("safety", "availability"), ("safety", "supply"),
        ("supply", "demand"), ("supply", "production"), ("supply", "availability"),
        ("production", "investment"), ("production", "sustainability"),
        ("product", "technology"), ("product", "demand"), ("product", "competition"),
        ("product", "availability"), ("technology", "partnership"), ("technology", "competition"),
        ("technology", "privacy"), ("technology", "investment"), ("workforce", "investment"),
        ("workforce", "content"), ("content", "distribution"), ("content", "technology"),
        ("reliability", "demand"), ("reliability", "competition"), ("reliability", "financial"),
        ("pricing", "demand"), ("pricing", "competition"), ("legal", "regulation"),
        ("legal", "financial"), ("macro", "demand"), ("commodity", "demand"),
        ("partnership", "supply"), ("partnership", "product"), ("partnership", "distribution"),
        ("partnership", "market"), ("technology", "market"), ("product", "market"),
        ("governance", "financial"), ("governance", "regulation"), ("governance", "safety"),
        ("governance", "supply"), ("competition", "financial"), ("distribution", "reliability"),
        ("product", "reliability"), ("workforce", "market"), ("ownership", "workforce"),
        ("technology", "availability"), ("distribution", "availability"),
    )
)

_ACTOR_ONLY_NO_TOPIC = frozenset(
    frozenset(pair)
    for pair in (
        ("financial", "market"), ("financial", "analyst"), ("market", "analyst"),
        ("market", "ownership"), ("regulation", "safety"), ("regulation", "supply"),
        ("safety", "availability"), ("supply", "production"), ("workforce", "investment"),
        ("pricing", "demand"),
        ("technology", "market"), ("product", "market"), ("partnership", "distribution"),
        ("regulation", "partnership"), ("workforce", "market"), ("ownership", "workforce"),
        ("reliability", "financial"), ("reliability", "competition"), ("product", "reliability"),
        ("governance", "financial"),
    )
)

_SAME_ROLE_EVOLUTION = frozenset({
    "technology", "product", "partnership", "supply", "production", "demand",
    "content", "distribution", "investment", "ownership", "workforce", "reliability",
    "regulation", "sustainability",
})
_OBJECT_DOMAINS = {
    "aviation/travel": frozenset({"737 MAX", "aircraft", "flight", "airline"}),
    "content-channel": frozenset({"streaming", "theater"}),
}

_PAIR_PRIORITY = {
    frozenset(pair): score
    for pair, score in (
        (("financial", "market"), 10), (("financial", "analyst"), 9),
        (("market", "analyst"), 9), (("market", "ownership"), 8),
        (("regulation", "safety"), 10), (("regulation", "supply"), 9),
        (("regulation", "availability"), 9), (("safety", "availability"), 9),
        (("safety", "supply"), 8), (("supply", "demand"), 10),
        (("supply", "production"), 8), (("supply", "availability"), 8),
        (("production", "investment"), 9), (("production", "sustainability"), 9),
        (("product", "demand"), 10), (("product", "technology"), 8),
        (("product", "competition"), 9), (("product", "availability"), 8),
        (("technology", "partnership"), 9), (("technology", "competition"), 8),
        (("technology", "privacy"), 10), (("workforce", "investment"), 9),
        (("workforce", "financial"), 8), (("content", "distribution"), 10),
        (("content", "technology"), 8), (("reliability", "demand"), 10),
        (("reliability", "competition"), 8), (("reliability", "financial"), 8),
        (("pricing", "demand"), 10), (("pricing", "competition"), 8),
        (("legal", "regulation"), 9), (("macro", "market"), 10),
        (("macro", "demand"), 8), (("commodity", "demand"), 10),
        (("partnership", "supply"), 8), (("partnership", "product"), 9),
        (("partnership", "distribution"), 8), (("product", "reliability"), 9),
    )
}

_EVENT_ACTION_TERMS = (
    "reports", "reported", "launches", "launched", "releases", "released", "opens", "opened",
    "closes", "closed", "cuts", "cut", "raises", "raised", "trims", "trimmed", "buys", "bought",
    "sells", "sold", "orders", "ordered", "demands", "demanded", "restricts", "restricted",
    "approves", "approved", "clears", "cleared", "returns", "returning", "resumes", "replaces",
    "joins", "selects", "selected", "picks", "picked", "warns", "warned", "falls", "fell",
    "rises", "rose", "slumps", "slumped", "plunges", "plunged", "tumbles", "tumbled",
    "expands", "expanded", "invests", "invested", "lays off", "layoffs", "reimburse", "reimburses",
    "faces", "expects", "anticipated", "anticipates", "receives", "files", "filed", "sues", "sued",
    "adds", "addition", "removes", "deletes", "deleting", "reduces", "reduced", "drops", "dropped", "halts", "halted", "delays", "delayed",
    "close", "closing", "resume", "permission", "replace", "working on", "partner", "join forces", "support", "redesign",
    "spikes", "spiked", "slump", "outperforms", "unusable", "clearance", "lifted", "sell", "selling", "mulls", "monetizing",
    "reshapes", "reshape", "unearths", "capitalizes", "capitalize", "locks", "lock", "locked", "starts", "start", "gets",
    "announces", "announced", "development", "coming", "stop", "stops", "needs", "compare", "compares", "updates",
)
_EVENT_NOUN_TERMS = (
    "earnings", "revenue", "profit", "outlook", "forecast", "guidance", "layoffs", "outage",
    "recall", "lawsuit", "complaint", "deal", "agreement", "order", "orders", "launch", "release",
    "approval", "clearance", "certification", "grounding", "shortage", "restriction", "investment", "results",
    "permission", "partnership", "position", "holdings", "redesign", "innovation",
)
_LOW_EVENT_PREFIXES = (
    "what to watch", "what to know", "what you should know", "how to ",
    "best ", "thinking about buying", "weekly recap", "weekly ai recap",
    "morning briefing", "coverage ", "review ", "cartoon", "family movie reviews",
)
_LOW_EVENT_PHRASES = (" phones coverage", " stock coverage", " coverage |", "price prediction")
_LOW_EVENT_PATTERNS = (
    re.compile(r"^what .* should know(?: about)?\b"),
    re.compile(r"\bwhich\b.*\bbest\b"),
    re.compile(r"^your\b.*\b(?:could|how)\b"),
)
_HIGH_EVENT_ROLES = frozenset({
    "financial", "market", "analyst", "ownership", "regulation", "safety", "supply",
    "production", "availability", "workforce", "investment", "reliability", "legal",
    "partnership", "privacy", "sustainability", "governance",
})

_DIRECT_MARKERS = (
    "because", "due to", "after", "following", "drives", "driven by", "leads to",
    "led to", "boosts", "boosted by", "hurts", "weighs on", "prompted", "triggers",
    "results in", "spurs", "pushes", "impacts", "affects", "amid",
)

_POSITIVE = frozenset(
    "rise rises rose gain gains gained growth grows grew strong stronger boost boosts rebound rebounds rally rallies improve improves higher record".split()
)
_NEGATIVE = frozenset(
    "fall falls fell drop drops dropped slump slumps plunge plunges weak weaker decline declines cut cuts shortage constraint delay delays layoffs lawsuit ban warning grounded crash outage lower".split()
)


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _normal(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value or "")).casefold()
    value = value.replace("’", "'")
    # Preserve semantic punctuation used inside product/service names.
    # In particular, Disney+ must not collapse to the plain actor "Disney".
    value = value.replace("+", " plus ")
    return " ".join(_WORD.findall(value))


def _contains(surface: str, phrase: str) -> bool:
    needle = _normal(phrase)
    return bool(needle and re.search(r"(?<![a-z0-9])" + re.escape(needle) + r"(?![a-z0-9])", surface))


def _tokens(value: str) -> frozenset[str]:
    return frozenset(token for token in _WORD.findall(_normal(value)) if len(token) > 2 and token not in _STOP)


def _jaccard(left: Iterable[str], right: Iterable[str]) -> float:
    a, b = set(left), set(right)
    return len(a & b) / max(1, len(a | b))


def _actors(title: str) -> tuple[str, ...]:
    surface = _normal(title)
    found: list[str] = []
    for canonical, aliases in _ACTOR_ALIASES:
        if any(_contains(surface, alias) for alias in aliases):
            found.append(canonical)

    # Generic organization extraction is conservative.  V3 treated words
    # such as Tech/Receives/GOOGL as actors and created false bridges.  V4
    # accepts only multi-word organization-like names with a recognizable
    # organization suffix; known aliases above cover the major entities.
    org_suffixes = {
        "airlines", "air", "bank", "capital", "partners", "counsel", "systems",
        "technologies", "technology", "pharma", "therapeutics", "group", "fund",
        "media", "motors", "energy",
    }
    for match in re.finditer(r"\b(?:[A-Z][A-Za-z&.-]{2,})(?:\s+[A-Z][A-Za-z&.-]{2,}){1,3}\b", title):
        phrase = match.group(0).strip()
        parts = phrase.casefold().split()
        if not parts or parts[-1].strip(".,") not in org_suffixes:
            continue
        if parts[0] in {"raises", "trims", "cuts", "receives", "reports", "impacts", "expects", "sees", "stock", "shares", "know", "thinking", "best", "good", "major", "today", "world"}:
            continue
        if any(_normal(alias) in _normal(phrase) for _, aliases in _ACTOR_ALIASES for alias in aliases):
            continue
        found.append(phrase)
    return tuple(dict.fromkeys(found))


def _objects(title: str) -> tuple[tuple[str, bool], ...]:
    surface = _normal(title)
    found: list[tuple[str, bool]] = []
    for canonical, aliases, specific in _OBJECT_ALIASES:
        if any(_contains(surface, alias) for alias in aliases):
            found.append((canonical, specific))
    return tuple(dict.fromkeys(found))


def _roles(title: str) -> frozenset[str]:
    surface = _normal(title)
    roles = {
        role for role, terms in _ROLE_TERMS.items()
        if any(_contains(surface, term) for term in terms)
    }
    # Institutional holding/filing headlines often contain organization names
    # with words such as "Investment", "Capital" or "Partners".  Those words
    # describe the fund name, not a corporate investment/partnership event.
    ownership_action = bool(re.search(
        r"\b(?:buys|bought|sells|sold)\s+(?:[0-9][0-9,.]*\s+)?shares\b|"
        r"\bshares\s+(?:bought|sold)\s+by\b", surface
    )) or any(
        _contains(surface, term)
        for term in (
            "holdings", "stock holdings", "stake", "position", "filing",
            "buys shares", "sells shares", "raises stock holdings",
            "trimmed", "trims", "lifted",
        )
    )
    if ownership_action:
        roles.add("ownership")
        roles.discard("investment")
        roles.discard("partnership")
        # "Financial" in a holder's organization name is not an earnings
        # fact. Preserve financial roles only with a separate financial term.
        if not any(_contains(surface, term) for term in _ROLE_TERMS["financial"] if term != "financial"):
            roles.discard("financial")
        market_action = any(
            _contains(surface, term)
            for term in (
                "price target", "target price", "tumbles", "tumble", "slumps", "slump",
                "plunges", "plunge", "rallies", "rally", "rises", "rise", "rose",
                "falls", "fall", "fell", "gains", "gain", "drops", "drop", "dip",
                "dips", "slip", "slips", "outperforms", "outperform",
                "underperforms", "premarket", "futures", "wall street",
            )
        )
        if not market_action:
            roles.discard("market")
    return frozenset(roles)


def _polarity(title: str) -> int:
    words = set(_WORD.findall(_normal(title)))
    pos, neg = len(words & _POSITIVE), len(words & _NEGATIVE)
    return 1 if pos > neg else -1 if neg > pos else 0


def _direct(title: str) -> bool:
    surface = _normal(title)
    return any(_contains(surface, marker) for marker in _DIRECT_MARKERS)


def _topic_terms(title: str, actors: tuple[str, ...], objects: tuple[tuple[str, bool], ...]) -> frozenset[str]:
    surface = _normal(title)
    role_words = {
        token for terms in _ROLE_TERMS.values() for term in terms
        for token in _WORD.findall(_normal(term))
    }
    actor_words = {token for actor in actors for token in _WORD.findall(_normal(actor))}
    # Remove every known surface alias for actors already recognized. Without
    # this, e.g. Alphabet -> canonical Google could leak "alphabet" back in
    # as a topic bridge and duplicate actor identity under a second name.
    actor_set = set(actors)
    for canonical, aliases in _ACTOR_ALIASES:
        if canonical in actor_set:
            for alias in aliases:
                actor_words.update(_WORD.findall(_normal(alias)))
    # Exchange tickers identify an actor/security; they are not topical bridges.
    ticker_words = {
        match.group(1).casefold().rstrip(".")
        for match in re.finditer(r"\b(?:NASDAQ|NYSE|AMEX)\s*:\s*([A-Z.]{1,6})\b", title, re.IGNORECASE)
    }
    actor_words.update(ticker_words)
    object_words = {token for obj, _ in objects for token in _WORD.findall(_normal(obj))}
    terms: set[str] = set()
    for token in _WORD.findall(surface):
        if len(token) < 4 or token in _STOP or token in _GENERIC_TOPICS:
            continue
        if token in role_words or token in actor_words or token in object_words:
            continue
        if token.isdigit():
            continue
        if token.endswith("ies") and len(token) > 5:
            token = token[:-3] + "y"
        elif token.endswith("s") and len(token) > 5 and not token.endswith("ss"):
            token = token[:-1]
        terms.add(token)
    return frozenset(terms)


@dataclass(frozen=True)
class Event:
    record_id: str
    observed_at_utc: str
    source: str
    title: str
    order: int
    tick: int
    title_key: str
    actors: tuple[str, ...]
    objects: tuple[tuple[str, bool], ...]
    roles: frozenset[str]
    topics: frozenset[str]
    polarity: int
    direct_marker: bool
    model_tokens: frozenset[str]

    @property
    def specific_objects(self) -> frozenset[str]:
        return frozenset(name for name, specific in self.objects if specific)

    @property
    def object_names(self) -> frozenset[str]:
        return frozenset(name for name, _ in self.objects)

    def semantic_signature(self) -> str:
        return "|".join((
            ",".join(sorted(self.actors[:4])),
            ",".join(sorted(self.object_names)[:4]),
            ",".join(sorted(self.roles)[:4]),
            ",".join(sorted(self.topics)[:5]),
            str(self.polarity),
        ))


@dataclass(frozen=True)
class Edge:
    left: Event
    right: Event
    role_left: str
    role_right: str
    bridge_kind: str
    bridge_value: str
    bridge_strength: float
    topic_overlap: tuple[str, ...]
    score: float
    direct: bool

    @property
    def role_pair(self) -> tuple[str, str]:
        return tuple(sorted((self.role_left, self.role_right)))


@dataclass
class Candidate:
    semantic_key: str
    lens_family: str
    events: tuple[Event, ...]
    edge_score: float
    role_labels: tuple[str, ...]
    bridge_labels: tuple[str, ...]
    affected_parties: tuple[str, ...]
    direct: bool = False
    relation_kind: str = "POSSIBLE_LINK"
    first_created_tick: int = 0
    quality_features: dict[str, float] = field(default_factory=dict)

    @property
    def discovery_id(self) -> str:
        return "graph-v4-" + _sha(self.semantic_key)[:40]


def _eventful(
    title: str,
    roles: frozenset[str],
    actors: tuple[str, ...],
    objects: tuple[tuple[str, bool], ...],
) -> bool:
    """Conservative generic event gate; no feed-specific titles or IDs."""
    surface = _normal(title)
    if any(surface.startswith(_normal(prefix)) for prefix in _LOW_EVENT_PREFIXES):
        return False
    if any(pattern.search(surface) for pattern in _LOW_EVENT_PATTERNS):
        return False
    # Product comparisons can contain many recognized objects/roles without
    # reporting any change. Financial/regulatory comparisons remain eligible
    # when they carry event roles; object recognition alone is insufficient.
    if re.search(r"\b(?:vs|versus)\b", surface) and not roles & _HIGH_EVENT_ROLES:
        return False
    action = any(_contains(surface, term) for term in _EVENT_ACTION_TERMS + _EVENT_NOUN_TERMS)
    if any(_normal(phrase) in surface for phrase in _LOW_EVENT_PHRASES) and not action:
        return False
    if not roles or not (actors or objects):
        return False
    if action or roles & _HIGH_EVENT_ROLES:
        return True
    if len(roles) >= 2 and actors:
        return True
    if any(specific for _, specific in objects) and roles & {
        "product", "technology", "content", "distribution", "demand", "competition"
    }:
        return True
    if len(actors) >= 2 and roles & {"technology", "product", "competition", "content"}:
        return True
    return False


def _model_tokens(title: str) -> frozenset[str]:
    values: set[str] = set()
    normalized = unicodedata.normalize("NFKC", title).casefold()
    for max_model in re.findall(r"\bmax\s*([0-9]{1,2})\b", normalized):
        values.add("max" + max_model)
    for token in re.findall(r"\b[A-Za-z]*\d{2,4}[A-Za-z0-9-]*\b", title):
        low = token.casefold()
        digits = "".join(ch for ch in low if ch.isdigit())
        if digits and 2010 <= int(digits[:4]) <= 2035 and len(digits) == 4:
            continue
        # Exchange tickers / times are not product identities.
        if low in {"intc", "googl", "goog", "msft"}:
            continue
        values.add(low)
    return frozenset(values)


def make_event(raw: Mapping[str, Any], *, order: int, tick: int) -> Event | None:
    if not isinstance(raw, Mapping):
        raise ValueError("record_invalid")
    record_id = raw.get("record_id")
    title = raw.get("title")
    if not isinstance(record_id, str) or not _HEX64.fullmatch(record_id):
        raise ValueError("record_id_invalid")
    if not isinstance(title, str) or not title.strip():
        return None
    title_key = _normal(title)
    actors = _actors(title)
    objects = _objects(title)
    roles = _roles(title)
    if not _eventful(title, roles, actors, objects):
        return None
    topics = _topic_terms(title, actors, objects)
    # Keep a title if it exposes at least one role and some concrete anchor.
    # Role-less titles remain outside V4 until the generic vocabulary learns
    # how to describe them; no matrix-specific exception is used.
    if not roles or not (actors or objects or topics):
        return None
    return Event(
        record_id=record_id,
        observed_at_utc=str(raw.get("observed_at_utc") or ""),
        source=str(raw.get("source") or ""),
        title=title,
        order=order,
        tick=tick,
        title_key=title_key,
        actors=actors,
        objects=objects,
        roles=roles,
        topics=topics,
        polarity=_polarity(title),
        direct_marker=_direct(title),
        model_tokens=_model_tokens(title),
    )


def near_copy(left: Event, right: Event) -> bool:
    if left.title_key == right.title_key:
        return True
    shared_actor = bool(set(left.actors) & set(right.actors))
    shared_object = bool(left.object_names & right.object_names)
    shared_role = bool(left.roles & right.roles)
    title_similarity = _jaccard(_tokens(left.title), _tokens(right.title))
    # Two headlines from the same actor that repeat the same material money
    # amount are usually publisher rewrites/updates of one event, even when
    # different publishers phrase the event into different role vocabularies.
    money_pattern = re.compile(r"(?:[$€£]\s*)?\b\d+(?:\.\d+)?\s*(?:million|billion|bn)\b", re.IGNORECASE)
    money_left = {m.group(0).casefold().replace(" ", "") for m in money_pattern.finditer(left.title)}
    money_right = {m.group(0).casefold().replace(" ", "") for m in money_pattern.finditer(right.title)}
    if left.actors and set(left.actors) == set(right.actors) and money_left & money_right and title_similarity >= 0.20:
        return True
    # Multiple publishers often describe the same market session with different
    # wording. Same-tick market stories around the same specific object are
    # one event update unless their lexical content is almost disjoint.
    if (
        left.tick == right.tick
        and "market" in (left.roles & right.roles)
        and bool(left.specific_objects & right.specific_objects)
        and title_similarity >= 0.12
    ):
        return True
    if not (shared_role and (shared_actor or shared_object)):
        return False
    if shared_actor and len(left.roles & right.roles) >= 2 and title_similarity >= 0.44:
        return True
    if title_similarity >= 0.48:
        return True
    strong_same_object = bool(left.specific_objects & right.specific_objects) or "workforce" in (left.object_names & right.object_names)
    if set(left.actors) == set(right.actors) and left.actors and strong_same_object and title_similarity >= 0.35:
        return True
    return False


def _best_topic_pair(left: Event, right: Event) -> tuple[str, ...]:
    shared = sorted(left.topics & right.topics)
    if shared:
        return tuple(shared[:3])
    # When an actor is shared but topics differ, preserve the two strongest
    # visible fact words.  This is what lets one company have multiple genuine
    # story arcs without turning every headline pair into the same angle.
    combined = sorted(left.topics)[:2] + sorted(right.topics)[:2]
    return tuple(dict.fromkeys(combined))[:4]


def _role_pairs(left: Event, right: Event) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for a in sorted(left.roles):
        for b in sorted(right.roles):
            if a == b and a not in _SAME_ROLE_EVOLUTION:
                continue
            pair = (a, b)
            canonical = tuple(sorted(pair))
            if canonical not in {tuple(sorted(p)) for p in pairs}:
                pairs.append(pair)
    return pairs


def edge_candidates(left: Event, right: Event) -> list[Edge]:
    if left.record_id == right.record_id or near_copy(left, right):
        return []

    shared_actors = tuple(sorted(set(left.actors) & set(right.actors)))
    shared_specific = tuple(sorted(left.specific_objects & right.specific_objects))
    shared_objects = tuple(sorted(left.object_names & right.object_names))
    shared_topics = tuple(sorted(left.topics & right.topics))
    shared_domains = tuple(
        domain for domain, members in _OBJECT_DOMAINS.items()
        if left.object_names & members and right.object_names & members
    )

    bridge_kind: str | None = None
    bridge_value = ""
    bridge_strength = 0.0

    if shared_specific:
        bridge_kind, bridge_value, bridge_strength = "object", shared_specific[0], 1.0
    elif shared_objects and shared_actors:
        bridge_kind, bridge_value, bridge_strength = "actor+object", shared_objects[0], 0.86
    elif shared_objects and shared_topics and shared_actors:
        bridge_kind, bridge_value, bridge_strength = "object+topic", shared_objects[0], 0.88

    elif len(shared_actors) >= 2:
        bridge_kind, bridge_value, bridge_strength = "actors", "+".join(shared_actors[:3]), 0.78
    elif shared_actors:
        bridge_kind, bridge_value, bridge_strength = "actor", shared_actors[0], 0.58
    elif shared_domains:
        bridge_kind, bridge_value, bridge_strength = "domain", shared_domains[0], 0.66
    elif shared_objects:
        # Broad cross-actor objects require role compatibility below and are
        # intentionally weak.
        bridge_kind, bridge_value, bridge_strength = "object", shared_objects[0], 0.54
    else:
        return []

    if bridge_kind == "object" and bridge_strength < 0.6 and not shared_actors and not shared_topics:
        return []

    output: list[Edge] = []
    topic_overlap = _best_topic_pair(left, right)
    all_pairs = _role_pairs(left, right)
    all_pairs.sort(
        key=lambda pair: (
            -_PAIR_PRIORITY.get(frozenset(pair), 6 if pair[0] == pair[1] and pair[0] in _SAME_ROLE_EVOLUTION else 5 if frozenset(pair) in _ACTOR_ROLE_PAIRS else 2),
            tuple(sorted(pair)),
        )
    )
    pair_cap = 1 if bridge_kind == "actor" or bridge_strength < 0.8 else 2
    for role_left, role_right in all_pairs:
        if len(output) >= pair_cap:
            break
        role_pair = frozenset((role_left, role_right))
        actor_only = bridge_kind == "actor"
        same_role = role_left == role_right
        if same_role and role_left == "content" and not shared_specific:
            # A shared company name or a broad word such as "game"/"movie"
            # is not enough to turn unrelated content releases into one story.
            continue
        if actor_only and same_role:
            if role_left not in _SAME_ROLE_EVOLUTION or not (left.topics or right.topics):
                continue
        elif actor_only and role_pair not in _ACTOR_ROLE_PAIRS:
            continue
        if actor_only and not same_role and role_pair not in _ACTOR_ONLY_NO_TOPIC and not (left.topics & right.topics):
            continue
        if (
            actor_only
            and left.model_tokens
            and right.model_tokens
            and left.model_tokens.isdisjoint(right.model_tokens)
            and role_pair not in _ACTOR_ONLY_NO_TOPIC
        ):
            # Different product/model names usually indicate unrelated stories.
            # Curated actor-only role pairs are the exception: they encode
            # portfolio-level editorial mechanisms (for example product vs
            # market, reliability vs financials, or ownership vs workforce)
            # where different named products can be the point of the angle.
            continue
        if bridge_kind == "object" and bridge_strength < 0.6 and role_pair not in _ACTOR_ROLE_PAIRS:
            continue
        if bridge_kind == "domain" and not (
            same_role and role_left in _SAME_ROLE_EVOLUTION
            or role_pair & {"demand", "pricing", "distribution", "content", "product"}
        ):
            continue
        if actor_only and not topic_overlap and role_pair not in _ACTOR_ONLY_NO_TOPIC:
            continue

        # Same-company actor edges need some independent fact diversity; two
        # headlines whose non-role vocabulary is almost identical are updates,
        # not a new editorial relation.
        title_sim = _jaccard(_tokens(left.title), _tokens(right.title))
        if actor_only and title_sim >= 0.52:
            continue

        role_bonus = 0.16 if role_pair in _ACTOR_ROLE_PAIRS else 0.08
        source_bonus = 0.05 if left.source and right.source and left.source != right.source else 0.0
        polarity_bonus = 0.04 if left.polarity and right.polarity and left.polarity != right.polarity else 0.0
        specificity = min(0.12, 0.03 * len(topic_overlap))
        score = min(1.0, bridge_strength + role_bonus + source_bonus + polarity_bonus + specificity)
        direct = (
            (left.direct_marker and role_left in left.roles and role_right in left.roles)
            or (right.direct_marker and role_left in right.roles and role_right in right.roles)
        )
        output.append(Edge(
            left=left,
            right=right,
            role_left=role_left,
            role_right=role_right,
            bridge_kind=bridge_kind,
            bridge_value=bridge_value,
            bridge_strength=bridge_strength,
            topic_overlap=topic_overlap,
            score=score,
            direct=direct,
        ))
    return output


def _subject_key(edge: Edge) -> str:
    if edge.bridge_kind != "actor":
        return edge.bridge_value
    topics = ",".join(edge.topic_overlap[:3])
    return f"{edge.bridge_value}:{topics}" if topics else edge.bridge_value


def _affected(roles: Iterable[str]) -> tuple[str, ...]:
    values: list[str] = []
    for role in roles:
        for party in _AFFECTED_BY_ROLE.get(role, ()):
            if party not in values:
                values.append(party)
    return tuple(values[:6])


def _pair_lens_families(edge: Edge) -> tuple[str, ...]:
    """Choose one canonical editorial lens for one grounded event pair.

    Earlier V4 emitted a generic mechanism card plus a specialty card for the
    same exact evidence pair. That inflated angle counts without reliably
    changing the reporting question. Multiple angles should come from a
    genuinely different graph path, event set, affected dimension, or
    multi-event expansion—not automatic rephrasing of the same two facts.
    """
    pair = frozenset(edge.role_pair)
    if edge.left.polarity and edge.right.polarity and edge.left.polarity != edge.right.polarity:
        return ("contrast",)
    if pair & {"market", "financial", "analyst", "ownership"}:
        return ("expectations",)
    if pair & {"demand", "availability", "pricing", "reliability", "product"}:
        return ("decision",)
    if pair & {"supply", "production", "investment", "workforce", "partnership"}:
        return ("capacity",)
    if len(_affected(edge.role_pair)) >= 2:
        return ("stakeholder",)
    return ("mechanism",)


def pair_candidates(edge: Edge, *, tick: int) -> list[Candidate]:
    subject = _subject_key(edge)
    role_pair = tuple(sorted(edge.role_pair))
    actor_key = ",".join(sorted(set(edge.left.actors) | set(edge.right.actors))) or "cross-actor"
    topic_key = "" if edge.bridge_kind == "actor" else ",".join(edge.topic_overlap[:3])
    parties = _affected(role_pair)
    candidates: list[Candidate] = []
    for family in _pair_lens_families(edge):
        # Semantic dedup is deliberately independent of record IDs.  Repeated
        # publisher copies and later headline variants update the same angle.
        event_key = "||".join(sorted((edge.left.semantic_signature(), edge.right.semantic_signature())))
        semantic_key = "|".join((
            "pair", family, event_key,
        ))
        relation_kind = "DIRECT_LINK" if edge.direct and family == "mechanism" else (
            "CONTRAST" if family == "contrast" else "POSSIBLE_LINK"
        )
        candidates.append(Candidate(
            semantic_key=semantic_key,
            lens_family=family,
            events=(edge.left, edge.right),
            edge_score=edge.score,
            role_labels=role_pair,
            bridge_labels=(f"{edge.bridge_kind}:{edge.bridge_value}",),
            affected_parties=parties,
            direct=relation_kind == "DIRECT_LINK",
            relation_kind=relation_kind,
            first_created_tick=tick,
            quality_features={
                "bridge_strength": edge.bridge_strength,
                "edge_score": edge.score,
                "event_count": 2.0,
                "role_diversity": float(len(set(role_pair))),
                "source_diversity": float(len({edge.left.source, edge.right.source} - {""})),
            },
        ))
    return candidates


def triplet_candidates(
    center: Event,
    first: Edge,
    second: Edge,
    *,
    tick: int,
) -> list[Candidate]:
    # Both edges must touch center.
    def other(edge: Edge) -> Event | None:
        if edge.left.record_id == center.record_id:
            return edge.right
        if edge.right.record_id == center.record_id:
            return edge.left
        return None

    left = other(first)
    right = other(second)
    if left is None or right is None or left.record_id == right.record_id:
        return []
    events = tuple(sorted((left, center, right), key=lambda e: e.order))
    if any(near_copy(a, b) for i, a in enumerate(events) for b in events[i + 1:]):
        return []

    # Multi-event expansion is stricter than pair discovery, but actor-only
    # chains are allowed when the same actor links three genuinely different
    # event dimensions.  This supports portfolio/product/customer chains
    # without making company identity alone sufficient.
    first_roles, second_roles = set(first.role_pair), set(second.role_pair)
    actor_edges = [edge for edge in (first, second) if edge.bridge_kind == "actor"]
    same_actor_chain = (
        len(actor_edges) == 2
        and first.bridge_value == second.bridge_value
        and bool(first.bridge_value)
    )
    event_dimensions = [
        set(event.specific_objects) | set(event.topics)
        for event in events
    ]
    dimension_union = set().union(*event_dimensions)
    role_novel = bool(first_roles - second_roles and second_roles - first_roles)
    if not role_novel:
        if not same_actor_chain or sum(bool(values) for values in event_dimensions) < 3 or len(dimension_union) < 3:
            return []

    min_strength = min(first.bridge_strength, second.bridge_strength)
    if not actor_edges:
        if min_strength < 0.66:
            return []
    elif len(actor_edges) == 1:
        strong = second if first.bridge_kind == "actor" else first
        if strong.bridge_strength < 0.86 or not set().union(*(event.specific_objects for event in events)):
            return []
    else:
        if not same_actor_chain or len(dimension_union) < 3:
            return []

    all_roles = tuple(sorted(set().union(*(event.roles for event in events))))
    if len(all_roles) < 3 and not (same_actor_chain and len(dimension_union) >= 3):
        return []

    bridges = tuple(dict.fromkeys((
        f"{first.bridge_kind}:{first.bridge_value}",
        f"{second.bridge_kind}:{second.bridge_value}",
    )))
    # A triplet normally adds either a second bridge or a third role
    # dimension.  A same-actor portfolio chain may instead add three distinct
    # event dimensions, which was already checked above.
    if len(bridges) < 2 and len(all_roles) < 4 and not same_actor_chain:
        return []
    if len(bridges) == 1 and bridges[0].startswith("actor:") and not same_actor_chain:
        pair_has_topic = any(
            a.topics & b.topics or a.specific_objects & b.specific_objects
            for i, a in enumerate(events) for b in events[i + 1:]
        )
        if not pair_has_topic:
            return []

    actors = ",".join(sorted(set().union(*(set(event.actors) for event in events)))) or "cross-actor"
    objects = ",".join(sorted(set().union(*(event.specific_objects for event in events)))[:3])
    topic_union = sorted(set().union(*(event.topics for event in events)))
    pure_actor_chain = all(bridge.startswith("actor:") for bridge in bridges) and not objects
    topic_key = "" if pure_actor_chain else ",".join(topic_union[:5])
    parties = _affected(all_roles)
    base = min(first.score, second.score)

    # One canonical lens per exact three-event set. A third event earns a
    # new angle because it adds a distinct graph dimension; it does not also
    # earn automatic paraphrase variants of the same chain.
    if len({event.polarity for event in events if event.polarity}) >= 2:
        families = ["contrast_chain"]
    elif len(parties) >= 2:
        families = ["stakeholder_chain"]
    else:
        families = ["system_chain"]

    output: list[Candidate] = []
    for family in families:
        event_key = "||".join(sorted(event.semantic_signature() for event in events))
        semantic_key = "|".join((
            "triplet", family, event_key,
        ))
        output.append(Candidate(
            semantic_key=semantic_key,
            lens_family=family,
            events=events,
            edge_score=min(1.0, base + 0.08 + 0.02 * min(4, len(all_roles))),
            role_labels=all_roles,
            bridge_labels=bridges,
            affected_parties=parties,
            direct=False,
            relation_kind="CONTRAST" if family == "contrast_chain" else "POSSIBLE_LINK",
            first_created_tick=tick,
            quality_features={
                "bridge_strength": min(first.bridge_strength, second.bridge_strength),
                "edge_score": base,
                "event_count": 3.0,
                "role_diversity": float(len(all_roles)),
                "source_diversity": float(len({event.source for event in events if event.source})),
                "relation_novelty": float(len(first_roles ^ second_roles)),
            },
        ))
    return output


class EventGraphV4:
    """Incremental raw-title graph with semantic candidate dedup."""

    def __init__(self, actor_edge_cap_per_role: int = 4) -> None:
        if not 1 <= actor_edge_cap_per_role <= 16:
            raise ValueError("actor_edge_cap_per_role_invalid")
        self.actor_edge_cap_per_role = actor_edge_cap_per_role
        self.events: list[Event] = []
        # Internal provenance/identity scaffold only. Candidate/output units
        # remain distinct title events from at least two raw records.
        self.atomic_index = AtomicFactIndex()
        self._seen_record_ids: set[str] = set()
        self._seen_title_keys: set[str] = set()
        self._edges: dict[str, Edge] = {}
        self._adj: dict[str, list[Edge]] = {}
        self._candidates: dict[str, Candidate] = {}
        self._pending_keys: set[str] = set()
        self.exact_duplicates = 0
        self.near_duplicates = 0
        self.rejected_roleless = 0
        self.edges_created = 0
        self.actor_edges_pruned = 0
        self.triplets_created = 0

    @property
    def candidates(self) -> Mapping[str, Candidate]:
        return self._candidates

    def ingest(self, records: Iterable[Mapping[str, Any]], *, tick: int) -> None:
        new_events: list[Event] = []
        for raw in records:
            record_id = raw.get("record_id")
            if not isinstance(record_id, str) or record_id in self._seen_record_ids:
                raise ValueError("duplicate_record_id")
            self._seen_record_ids.add(record_id)
            self.atomic_index.ingest(extract_atomic_facts(
                str(raw.get("title") or ""), record_id=record_id,
                observed_at_utc=str(raw.get("observed_at_utc") or ""),
                actors=_actors(str(raw.get("title") or "")),
                actor_aliases=dict(_ACTOR_ALIASES),
            ))
            event = make_event(raw, order=len(self.events) + len(new_events), tick=tick)
            if event is None:
                self.rejected_roleless += 1
                continue
            if event.title_key in self._seen_title_keys:
                self.exact_duplicates += 1
                continue
            if any(near_copy(event, old) for old in reversed(self.events[-180:] + new_events)):
                self.near_duplicates += 1
                continue
            self._seen_title_keys.add(event.title_key)
            new_events.append(event)

        prior = list(self.events)
        self.events.extend(new_events)
        for event in new_events:
            proposed_edges: list[Edge] = []
            for old in prior + [e for e in new_events if e.order < event.order]:
                proposed_edges.extend(edge_candidates(old, event))

            actor_groups: dict[tuple[tuple[str, str], str], list[Edge]] = {}
            selected_edges: list[Edge] = []
            for edge in proposed_edges:
                if edge.bridge_kind == "actor":
                    actor_groups.setdefault((edge.role_pair, edge.bridge_value), []).append(edge)
                else:
                    selected_edges.append(edge)
            for rows in actor_groups.values():
                rows.sort(key=lambda edge: (
                    -edge.score,
                    -len(edge.left.topics & edge.right.topics),
                    abs(edge.left.order - edge.right.order),
                    min(edge.left.record_id, edge.right.record_id),
                    max(edge.left.record_id, edge.right.record_id),
                ))
                selected_edges.extend(rows[: self.actor_edge_cap_per_role])
                self.actor_edges_pruned += max(0, len(rows) - self.actor_edge_cap_per_role)

            selected_edges.sort(key=lambda edge: (
                max(edge.left.order, edge.right.order),
                min(edge.left.order, edge.right.order),
                edge.role_pair,
                edge.bridge_kind,
                edge.bridge_value,
            ))
            new_edges: list[Edge] = []
            for edge in selected_edges:
                edge_id = _sha("|".join((
                    min(edge.left.record_id, edge.right.record_id),
                    max(edge.left.record_id, edge.right.record_id),
                    *edge.role_pair,
                    edge.bridge_kind,
                    edge.bridge_value,
                )))
                if edge_id in self._edges:
                    continue
                self._edges[edge_id] = edge
                self._adj.setdefault(edge.left.record_id, []).append(edge)
                self._adj.setdefault(edge.right.record_id, []).append(edge)
                self.edges_created += 1
                new_edges.append(edge)
                for candidate in pair_candidates(edge, tick=tick):
                    self._upsert(candidate)

            # Build bounded 3-event expansions around the new event.  Use the
            # strongest 28 incident edges to avoid all-combination explosion.
            strongest_by_neighbor: dict[str, Edge] = {}
            for edge in self._adj.get(event.record_id, ()):
                neighbor = edge.right if edge.left.record_id == event.record_id else edge.left
                prior_edge = strongest_by_neighbor.get(neighbor.record_id)
                if prior_edge is None or edge.score > prior_edge.score:
                    strongest_by_neighbor[neighbor.record_id] = edge
            incident = sorted(strongest_by_neighbor.values(), key=lambda e: (-e.score, e.left.order, e.right.order))[:8]
            seen_triplets: set[tuple[str, str, str]] = set()
            proposed_triplets: list[Candidate] = []
            for i, first in enumerate(incident):
                for second in incident[i + 1:]:
                    ids = tuple(sorted((
                        event.record_id,
                        first.left.record_id if first.left.record_id != event.record_id else first.right.record_id,
                        second.left.record_id if second.left.record_id != event.record_id else second.right.record_id,
                    )))
                    if len(set(ids)) < 3 or ids in seen_triplets:
                        continue
                    seen_triplets.add(ids)
                    proposed_triplets.extend(triplet_candidates(event, first, second, tick=tick))
            proposed_triplets.sort(
                key=lambda candidate: (
                    -candidate.edge_score,
                    -candidate.quality_features.get("relation_novelty", 0.0),
                    candidate.semantic_key,
                )
            )
            # Four expansions per newly observed center keep multi-event
            # discovery broad without allowing combinatorial lens inflation.
            for candidate in proposed_triplets[:4]:
                self.triplets_created += 1
                self._upsert(candidate)

    def _upsert(self, candidate: Candidate) -> None:
        existing = self._candidates.get(candidate.semantic_key)
        if existing is None or candidate.edge_score > existing.edge_score:
            self._candidates[candidate.semantic_key] = candidate
            self._pending_keys.add(candidate.semantic_key)

    def pending(self) -> list[Candidate]:
        return [self._candidates[key] for key in self._pending_keys]

    def mark_emitted(self, keys: Iterable[str]) -> None:
        self._pending_keys.difference_update(keys)

    def mark_resolved(self, keys: Iterable[str]) -> None:
        """Resolve candidates intentionally suppressed by a downstream guard."""
        self._pending_keys.difference_update(keys)

    def diagnostics(self) -> dict[str, Any]:
        return {
            "events": len(self.events),
            "edges": len(self._edges),
            "candidates": len(self._candidates),
            "pending": len(self._pending_keys),
            "exact_duplicates": self.exact_duplicates,
            "near_duplicates": self.near_duplicates,
            "roleless_or_unanchored": self.rejected_roleless,
            "edges_created": self.edges_created,
            "actor_edge_cap_per_role": self.actor_edge_cap_per_role,
            "actor_edges_pruned": self.actor_edges_pruned,
            "triplet_candidate_versions": self.triplets_created,
            **self.atomic_index.diagnostics(),
        }


def render_candidate(candidate: Candidate, *, stamp: str, confidence: float, state: str = "WATCH") -> dict[str, Any]:
    events = tuple(sorted(candidate.events, key=lambda e: e.order))
    evidence_groups = [
        {
            "role": f"event_{index}_{_ROLE_LABELS.get(next(iter(sorted(event.roles))), 'event')}"[:160],
            "summary": event.title,
            "record_ids": [event.record_id],
        }
        for index, event in enumerate(events, start=1)
    ]
    roles_th = " + ".join(_ROLE_LABELS.get(role, role) for role in candidate.role_labels[:5])
    bridges = ", ".join(candidate.bridge_labels)
    parties = ", ".join(candidate.affected_parties[:5]) or "ผู้มีส่วนได้เสียที่เกี่ยวข้อง"
    subject_values = list(dict.fromkeys(
        [actor for event in events for actor in event.actors]
        + [name for event in events for name, specific in event.objects if specific]
    ))
    subject = ", ".join(subject_values[:6]) or bridges

    facts = " | ".join(event.title for event in events)
    family = candidate.lens_family
    if family in {"mechanism", "system_chain"}:
        angle = f"{subject}: ตรวจกลไกที่เชื่อม {roles_th} ผ่าน {bridges}"
        question = f"เหตุการณ์ {roles_th} ในหลักฐานชุดนี้เชื่อมกันผ่าน {bridges} จริงอย่างไร ลำดับเวลา/กลไก/ตัวเลขใดจะยืนยันหรือหักล้าง และผลต่อ {parties} คืออะไร?"
    elif family in {"stakeholder", "stakeholder_chain"}:
        angle = f"{subject}: ผลของเหตุการณ์ชุดเดียวกันต่อ {parties} อาจต่างกัน"
        question = f"เมื่อพิจารณา {roles_th} ผ่าน {bridges} ผู้มีส่วนได้เสียแต่ละกลุ่มใน {parties} ได้ประโยชน์หรือรับความเสี่ยงต่างกันอย่างไร และต้องตรวจตัวชี้วัดใดแยกกัน?"
    elif family == "expectations":
        angle = f"{subject}: ความคาดหวังกับข้อมูลจริง/ปฏิกิริยาตลาดอาจไม่ตรงกัน"
        question = f"ใน {roles_th} รอบนี้ ตลาด/นักวิเคราะห์กำลังให้น้ำหนักข้อมูลใดต่างจากข้อเท็จจริงอีกด้าน และตัวเลขหรือช่วงเวลาใดจะอธิบายช่องว่างนั้น?"
    elif family == "decision":
        angle = f"{subject}: เหตุการณ์สองด้านอาจเปลี่ยนการตัดสินใจของ {parties}"
        question = f"เมื่อ {roles_th} เกิดร่วมกัน ผู้ใช้/ผู้ซื้อ/ผู้ดำเนินงานใน {parties} ต้องเปลี่ยนการตัดสินใจเรื่องใด และข้อมูลอะไรจะแยกพฤติกรรมจริงออกจากเพียงความสนใจในข่าว?"
    elif family == "capacity":
        angle = f"{subject}: ความสามารถในการส่งมอบ/ลงทุนอาจถูกบีบหรือเปิดทางจากอีกเหตุการณ์"
        question = f"เหตุการณ์ {roles_th} ผ่าน {bridges} เปลี่ยนข้อจำกัดด้านกำลังผลิต ทรัพยากร หรือการจัดสรรทุนอย่างไร และคอขวดใดต้องตรวจจากหลักฐานปฐมภูมิ?"
    elif family in {"contrast", "contrast_chain"}:
        angle = f"{subject}: หลักฐานหลายด้านเคลื่อนไหวสวนทางกัน"
        question = f"เหตุใดเหตุการณ์ใน {roles_th} จึงให้สัญญาณคนละทิศผ่าน {bridges} เป็นคนละช่วงเวลา/กลุ่มผู้ได้รับผล หรือมีสมมุติฐานที่ขัดกันตรงไหน?"
    else:
        angle = f"{subject}: ตรวจความสัมพันธ์ของ {roles_th}"
        question = f"หลักฐาน {roles_th} เชื่อมกันอย่างมีสาระอย่างไร และข้อมูลใดต้องตรวจต่อก่อนเขียน?"

    relation = (
        f"พบเหตุการณ์ต่างกัน {len(events)} เหตุการณ์ เชื่อมด้วย {bridges}; "
        f"V4 เสนอเป็นคำถามเชิงบรรณาธิการ ไม่ถือว่าความใกล้กันพิสูจน์เหตุเป็นผล."
    )
    why = f"ถ้าความเชื่อมโยงนี้ยืนยันได้ อาจเปลี่ยนการตัดสินใจหรือความเสี่ยงของ {parties}; ต้องตรวจต้นทาง เวลา และขอบเขตของแต่ละเหตุการณ์ก่อนเขียน."
    return {
        "state": state,
        "discovery_id": candidate.discovery_id,
        "label": f"event-graph-v4 {family}"[:500],
        "entities": list(dict.fromkeys(
            [actor for event in events for actor in event.actors]
            + [name for event in events for name, _ in event.objects]
            + list(candidate.affected_parties)
        ))[:20] or ["editorial-relation"],
        "relation": relation[:2000],
        "evidence_record_ids": [event.record_id for event in events],
        "confidence": round(max(0.0, min(0.99, confidence)), 6),
        "first_detected_at_utc": stamp,
        "angle": angle[:1000],
        "relationship_kind": "DIRECT_LINK" if state == "SIGNAL" else candidate.relation_kind,
        "evidence_groups": evidence_groups,
        "writer_question": question[:1500],
        "why_newsworthy": why[:1500],
        "signal_basis": (
            f"raw_headline_event_graph_v4;family={family};bridges={bridges};"
            f"edge_score={candidate.edge_score:.6f};events={len(events)};"
            f"roles={','.join(candidate.role_labels)};facts={facts}"
        )[:1500],
    }


__all__ = [
    "Candidate",
    "Edge",
    "Event",
    "EventGraphV4",
    "edge_candidates",
    "make_event",
    "near_copy",
    "render_candidate",
]
