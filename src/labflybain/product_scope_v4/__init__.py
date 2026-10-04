"""Isolated title-grounded product scope; never called by EventGraph.

The diagnostic API is deliberately narrow. Qualification requires an explicit
allowlist and byte-pinned dependencies. No case labels or teacher input.
"""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from ..atomic_facts_v4 import AtomicFact, EvidenceSpan

SCOPE_ID = "PRODUCT_CHANGE_DIRECT_RELEASE_V1"
EXTRACTOR_VERSION = "product-change-direct-release-v1"
ROOT = Path(__file__).resolve().parents[3]
SELF_PATH = "src/labflybain/product_scope_v4/__init__.py"
FOUNDATION_PATH = "src/labflybain/atomic_facts_v4.py"
_CATEGORIES = r"browser|application|app|software|tool|feature|update|smartphone|phone|tablet|laptop|processor|chip|CPU"
_PROPER = r"[A-Z][A-Za-z0-9]*(?:\s+[A-Z][A-Za-z0-9]*){0,3}"
_ACTOR = r"[A-Z][A-Za-z0-9]*(?:\s+[A-Z][A-Za-z0-9]*){0,3}?"
_INITIAL = re.compile(rf"(?P<subject>{_ACTOR})\s+(?:(?i:finally)\s+)?"
                      r"(?P<action>(?i:launches|releases|rolls out|unveils|adds support for))\s+")
_OBJECT = re.compile(rf"(?:(?:[A-Z][A-Za-z]*-[A-Z][A-Za-z]*)\s+)?(?:(?i:new)\s+)?"
                     rf"(?:(?P<prefix>(?i:{_CATEGORIES}))\s+(?P<name>{_PROPER})|"
                     rf"(?P<reference>{_PROPER})\s+(?P<suffix>(?i:{_CATEGORIES})))")
_UNASSERTED = re.compile(r"\b(?:if|unless|whether|rumors?|rumoured|rumored|hypothetical|"
                         r"what|why|how|should|could|would|may|might|will|tomorrow|planned|"
                         r"plans?|expects?|predicted|not|never|cancelled|proposed|reportedly|"
                         r"allegedly|forecast|preview|best|compare|comparison)\b", re.I)
_AMBIGUOUS = re.compile(
    r"\b(?:and|or|to|of|for|in|by|with|as|after|before|when|while|because|following|"
    r"despite|although|according|via|on|at|from|into|under|over|around|between|among|"
    r"since|during|without|across|finally|say|says|said|announce|announces|announced|"
    r"confirm|confirms|confirmed|report|reports|reported|claim|claims|claimed|suggest|"
    r"suggests|suggested|deny|denies|denied|launches|releases|rolls|unveils|adds|"
    r"unit|subsidiary|supplier|competitor|rival)\b", re.I
)
_NONPRODUCT = re.compile(r"\b(?:campaign|event|rocket|missile|film|movie|guidance|outlook|lab|capital|jobs)\b", re.I)

def _normal(text: str) -> str:
    return " ".join(text.casefold().split())

def _hash(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()

def _span(title: str, start: int, end: int) -> EvidenceSpan:
    return EvidenceSpan(start, end, title[start:end])

@dataclass(frozen=True)
class ProductFact:
    fact: AtomicFact
    scope_id: str
    extractor_version: str
    category: str
    phase: str | None
    phase_rule: str | None
    identity_status: str
    identity_attributes: dict
    source_title: str
    observed_at_utc: str

@dataclass(frozen=True)
class ProductEventLink:
    source_fact_ids: tuple[str, str]
    source_record_ids: tuple[str, str]
    link_kind: str
    discriminating_attributes: dict
    literal_evidence: tuple[dict[str, EvidenceSpan], dict[str, EvidenceSpan]]
    derivation_rule: str

def extract_product_direct(title: str, *, record_id: str, observed_at_utc: str) -> tuple[ProductFact, ...]:
    """Raw-only diagnostic extraction, independent of policy/evaluation labels."""
    if not all(isinstance(x, str) and x for x in (title, record_id, observed_at_utc)):
        return ()
    try:
        observed = datetime.fromisoformat(observed_at_utc.replace("Z", "+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None:
            return ()
        observed = observed.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return ()
    if title != title.strip() or _UNASSERTED.search(title) or re.search(r"[,:;?!/()'’—–]", title):
        return ()
    end = len(title) - int(title.endswith("."))
    body = title[:end]
    initial = _INITIAL.match(body)
    if initial is None or _AMBIGUOUS.search(initial["subject"]):
        return ()
    bindings = {k: _span(title, *initial.span(g)) for k, g in (("subject", "subject"), ("predicate", "action"))}
    object_start = initial.end()
    rest = body[object_start:]
    # Remove only ordered literal suffixes, right to left. Fullmatch below
    # rejects any leftover modifier/second clause/unsupported metadata.
    for field, expression in [
        ("occurrence", r"\s+(?P<value>(?i:release episode)\s+[1-9]\d*)$"),
        ("period", r"\s+(?i:on)\s+(?P<value>\d{4}-\d{2}-\d{2})$"),
        ("relative_time", r"\s+(?P<value>(?i:today))$"),
        ("temporal_phase", r"\s+(?P<value>(?i:for general availability))$"),
        ("geography", r"\s+(?i:in)\s+(?P<marker>(?i:region))\s+(?P<value>[A-Z][A-Za-z0-9]*)$"),
        ("platform", r"\s+(?i:for)\s+(?P<marker>(?i:platform))\s+(?P<value>[A-Z][A-Za-z0-9]*)$"),
        ("version", r"\s+(?i:version)\s+(?P<value>[1-9]\d{0,2}(?:\.\d+){0,2})$"),
    ]:
        match = re.search(expression, rest)
        if match:
            bindings[field] = _span(title, object_start + match.start("value"), object_start + match.end("value"))
            if field in {"geography", "platform"}:
                bindings[field + "_marker"] = _span(title, object_start + match.start("marker"), object_start + match.end("marker"))
            rest = rest[:match.start()]
    if "period" in bindings and "relative_time" in bindings:
        return ()
    if "period" in bindings:
        try:
            event_date = date.fromisoformat(bindings["period"].text)
        except ValueError:
            return ()
        if event_date > observed.date():
            return ()
    obj = _OBJECT.fullmatch(rest)
    if obj is None or _NONPRODUCT.search(rest) or _AMBIGUOUS.search(rest):
        return ()
    category_group = "prefix" if obj["prefix"] else "suffix"
    bindings["object"] = _span(title, object_start, object_start + len(rest))
    bindings["product_category"] = _span(title, object_start + obj.start(category_group), object_start + obj.end(category_group))
    action = _normal(initial["action"])
    phase = rule = None
    if "temporal_phase" in bindings:
        if action not in {"launches", "releases", "rolls out"}:
            return ()
        phase, rule = "GENERAL_AVAILABILITY", "literal_general_availability_qualifier"
    elif action == "unveils":
        phase, rule = "ANNOUNCEMENT", "finite_unveils_announcement"
        bindings["temporal_phase"] = bindings["predicate"]
    elif action == "adds support for":
        phase, rule = "SUPPORT_CHANGE", "finite_adds_support_for"
        bindings["temporal_phase"] = bindings["predicate"]
    category = bindings["product_category"].text.upper()
    period = bindings["period"].text if "period" in bindings else None
    attributes = {"actor": _normal(initial["subject"]), "product_object": _normal(rest),
                  "product_category": category, "version": None, "platform": None,
                  "geography": None, "phase": phase, "calendar_date": period, "episode": None}
    for key, binding in (("version", "version"), ("platform", "platform"),
                         ("geography", "geography"), ("episode", "occurrence")):
        if binding in bindings:
            attributes[key] = _normal(bindings[binding].text)
    known = all(value is not None for value in attributes.values())
    fact_id = _hash([SCOPE_ID, record_id, initial.start("action"), end, title])
    status = "SUPPORTED_EVENT_SIGNATURE" if known else "UNKNOWN_EPISODE"
    identity = _hash([SCOPE_ID, attributes]) if known else _hash([SCOPE_ID, fact_id, status])
    fact = AtomicFact(fact_id=fact_id, event_identity=identity, record_id=record_id,
                      fact_class="PRODUCT_CHANGE", subject=initial["subject"], metric=None,
                      predicate=initial["action"], direction=0, quantities=(), period=period,
                      availability_day=observed.date().isoformat(), identity_basis=status,
                      span_start=initial.start("action"), span_end=end,
                      evidence_span=title[initial.start("action"):end], object_text=rest,
                      temporal_phase=phase, bindings=bindings)
    return (ProductFact(fact, SCOPE_ID, EXTRACTOR_VERSION, category, phase, rule, status,
                        attributes, title, observed_at_utc),)

def product_event_link(left: ProductFact, right: ProductFact) -> ProductEventLink | None:
    """Retain two versions only for fully evidenced identical signatures.

    Revalidate raw provenance rather than trusting mutable dataclass dictionaries.
    No enumeration, actor/day proxy, aliases or field donation across records.
    """
    for row in (left, right):
        if not isinstance(row, ProductFact) or row.identity_status != "SUPPORTED_EVENT_SIGNATURE":
            return None
        if extract_product_direct(row.source_title, record_id=row.fact.record_id,
                                  observed_at_utc=row.observed_at_utc) != (row,):
            return None
    if left.fact.record_id == right.fact.record_id or left.identity_attributes != right.identity_attributes:
        return None
    return ProductEventLink((left.fact.fact_id, right.fact.fact_id),
                            (left.fact.record_id, right.fact.record_id), "SUPPORTED_EVENT_SIGNATURE",
                            dict(left.identity_attributes), (dict(left.fact.bindings), dict(right.fact.bindings)),
                            "product_literal_complete_phase_version_platform_geography_calendar_episode_v1")

def _load_policy() -> dict:
    try:
        return json.loads(Path(__file__).with_name("policy.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}

def _policy_supported(policy: dict) -> bool:
    expected = [{"scope_id": SCOPE_ID, "class": "PRODUCT_CHANGE",
                 "extractor_version": EXTRACTOR_VERSION, "status": "SUPPORTED"}]
    if not isinstance(policy, dict) or policy.get("policy_version") != "product-scope-policy-v1":
        return False
    if policy.get("allowed_scopes") != expected or policy.get("semantic_consumer_enabled") is not False:
        return False
    pinned = policy.get("source_sha256")
    if not isinstance(pinned, dict) or set(pinned) != {FOUNDATION_PATH, SELF_PATH}:
        return False
    try:
        return all(isinstance(value, str) and hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == value
                   for name, value in pinned.items())
    except OSError:
        return False

def extract_qualified_product(title: str, *, record_id: str, observed_at_utc: str) -> tuple[ProductFact, ...]:
    if not _policy_supported(_load_policy()):
        return ()
    return extract_product_direct(title, record_id=record_id, observed_at_utc=observed_at_utc)
