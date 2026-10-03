"""Bounded direct workforce reduction; isolated from EventGraph discovery.

Diagnostic extraction is not qualification. The qualified API fails closed
unless the local allowlist pins this scope and both source dependencies.
No evaluation labels, publisher/company exceptions or matrix runtime.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from .atomic_facts_v4 import AtomicFact, EvidenceSpan, _quantity_provenance

SCOPE_ID = "WORKFORCE_DIRECT_REDUCTION_V1"
EXTRACTOR_VERSION = "workforce-direct-reduction-v1"
_SUBJECT_ACTION = re.compile(
    r"(?P<subject>[A-Z][A-Za-z0-9&-]*(?:\s+[A-Z][A-Za-z0-9&-]*){0,3})\s+"
    r"(?P<action>(?i:lays off|laid off|cuts|eliminates|reduces))\s+"
)
_COUNT = r"(?:[1-9]\d{0,2}(?:,\d{3})+|[1-9]\d*)"
_SUFFIX = (r"(?:\s+(?i:in|during)\s+(?P<period>Q[1-4]\s+20\d{2})"
           r"(?:\s+(?P<occurrence>(?i:restructuring round)\s+[1-9]\d*))?)?")
_STRUCTURAL = re.compile(r"(?<!\d),|,(?!\d)|;|:")
_UNASSERTED = re.compile(
    r"\b(?:if|unless|whether|assuming|rumors?|rumoured|rumored|hypothetical|"
    r"what|why|how|when|should|could|would|may|might|will|tomorrow|planned|"
    r"plans?|expects?|predicted|not|never|cancelled|canceled|proposed)\b", re.I
)
_ATTRIBUTION = re.compile(
    r"\b(?:says?|said|reports?|reported|claims?|confirms?|announces?|"
    r"warns?|asks?|denies|predicts?|suggests?|advises|tells?|promises?|"
    r"cuts?|eliminates?|reduces?|lays|laid|raises?|rises?|falls?)\b", re.I
)
_ACTOR_AMBIGUITY = re.compile(
    r"\b(?:and|or|to|of|for|in|by|if|why|how|when|will|may|should|"
    r"unit|subsidiary|supplier|competitor|rival)\b", re.I
)
_EDITORIAL_END = re.compile(r"\b(?:AM|PM|brief|briefing|roundup|digest|update|edition)$", re.I)
_EPISTEMIC_HEADER = re.compile(
    r"\b(?:forecasts?|forecasted|forecasting|expect(?:s|ed|ations?)?|project(?:s|ed|ions?)?|"
    r"anticipat(?:e|es|ed|ion)|predict(?:s|ed|ions?)?|future|estimat(?:e|es|ed|ion)|"
    r"possible|probable|potential|likely|unlikely|tentative|scenario|simulation|"
    r"scheduled|prospective|preview)\b", re.I
)
_TAIL_MODIFIER = re.compile(
    r"^(?:if|as|according|in|during|by|at|on|with|after|before|when|unless|but|"
    r"not|no|the|this|that|these|those|it|its|they|their|which|who|while|where|"
    r"whose|reportedly|rumors?|amid|following|because|due|despite|although|to|"
    r"for|only|should|could|would|may|will|tomorrow|workforce|workers|layoffs|"
    r"reductions|jobs|positions|employees)\b", re.I
)



def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _normal(value: str) -> str:
    return " ".join(value.casefold().split())


def _span(title: str, start: int, end: int) -> EvidenceSpan:
    return EvidenceSpan(start, end, title[start:end])


@dataclass(frozen=True)
class WorkforceFact:
    fact: AtomicFact
    scope_id: str
    extractor_version: str
    action_phase: str
    identity_status: str
    occurrence_span: EvidenceSpan | None
    identity_attributes: dict


@dataclass(frozen=True)
class WorkforceEventLink:
    source_fact_ids: tuple[str, str]
    source_record_ids: tuple[str, str]
    link_kind: str
    discriminating_attributes: dict
    evidence_by_fact: dict
    derivation_rule: str


def _initial_clause(title: str) -> tuple[int, int] | None:
    if "?" in title:
        return None
    start = len(title) - len(title.lstrip())
    colon = title.find(":", start)
    if colon >= 0:
        header = title[start:colon].strip()
        if (len(header) <= 40 and 1 <= len(header.split()) <= 4
                and re.fullmatch(r"[A-Za-z][A-Za-z -]*", header)
                and _EDITORIAL_END.search(header)
                and not _UNASSERTED.search(header)
                and not _ATTRIBUTION.search(header)
                and not _EPISTEMIC_HEADER.search(header)):
            start = colon + 1
            while start < len(title) and title[start].isspace():
                start += 1
        else:
            return None
    separator = _STRUCTURAL.search(title, start)
    end = separator.start() if separator else len(title)
    end = len(title[:end].rstrip())
    return (start, end) if start < end else None


def extract_workforce_direct(title: str, *, record_id: str,
                             observed_at_utc: str) -> tuple[WorkforceFact, ...]:
    """Raw-only diagnostic API. Later clauses cannot donate any fields."""
    clause = _initial_clause(title)
    if clause is None:
        return ()
    start, end = clause
    local = title[start:end]
    if _UNASSERTED.search(local):
        return ()
    first = _SUBJECT_ACTION.match(title, start, end)
    if first is None:
        return ()
    subject, action = first["subject"], first["action"]
    if _ACTOR_AMBIGUITY.search(subject):
        return ()
    # A later independent news clause may follow. Qualifiers and repeated
    # subject tails cannot be discarded as if they were another story.
    tail = title[end:]
    for piece in _STRUCTURAL.split(tail):
        piece = piece.strip()
        if not piece:
            continue
        normalized = _normal(piece)
        actor = _normal(subject)
        if (not re.match(r"[A-Z][A-Za-z0-9'-]*\b", piece)
                or _TAIL_MODIFIER.search(piece) or _EPISTEMIC_HEADER.match(piece)
                or normalized == actor or normalized.startswith(actor + " ")
                or normalized.startswith(actor + "'s")):
            return ()
    action_name = _normal(action)
    if action_name == "reduces":
        rhs = re.compile(r"(?P<object>(?i:workforce))\s+(?i:by)\s+"
                         r"(?P<quantity>\d+(?:\.\d+)?%)" + _SUFFIX)
    else:
        objects = ("jobs?" if action_name == "cuts" else "positions?"
                   if action_name == "eliminates" else "workers?|employees?|people")
        rhs = re.compile(r"(?:(?P<qualifier>(?i:more than|over))\s+)?"
                         r"(?P<quantity>" + _COUNT + r")\s+"
                         r"(?P<object>(?i:" + objects + r"))" + _SUFFIX)
    bound = rhs.fullmatch(title, first.end(), end)
    if bound is None:
        return ()
    quantity_text = bound["quantity"]
    if action_name != "reduces" and re.fullmatch(r"(?:19|20)\d{2}", quantity_text):
        return ()
    if action_name == "reduces":
        from decimal import Decimal
        magnitude = Decimal(quantity_text[:-1])
        if not 0 < magnitude <= 100:
            return ()
    period = bound["period"]
    if period:
        try:
            observed = datetime.fromisoformat(observed_at_utc.replace("Z", "+00:00"))
            if observed.tzinfo is None:
                return ()
            quarter, year = period.split()
            begins = datetime(int(year), 1 + (int(quarter[1]) - 1) * 3, 1, tzinfo=timezone.utc)
            if begins > observed:
                return ()
        except (ValueError, TypeError):
            return ()
    bindings = {
        "subject": _span(title, *first.span("subject")),
        "predicate": _span(title, *first.span("action")),
        "metric": _span(title, *bound.span("object")),
        "object": _span(title, *bound.span("object")),
    }
    if period:
        bindings["period"] = _span(title, *bound.span("period"))
    occurrence = (_span(title, *bound.span("occurrence")) if bound["occurrence"] else None)
    if occurrence:
        bindings["scope"] = occurrence
    fact_start = first.start("action")
    fact_id = _sha("|".join((record_id, SCOPE_ID, str(fact_start), str(end))))
    body_end = max(bound.end("object"), bound.end("quantity"))
    quantities = _quantity_provenance(
        title, start=fact_start, end=body_end, clause_start=start,
        period_span=None, fact_id=fact_id, record_id=record_id,
        kind="WORKFORCE", direction=-1, bindings=bindings,
    )
    if len(quantities) != 1 or quantities[0].literal_span.text != quantity_text:
        return ()
    quantities = (replace(quantities[0], clause_span=_span(title, start, end)),)
    item = quantities[0]
    if item.normalized_magnitude is None or item.unit not in {"COUNT", "PERCENT"}:
        return ()
    phase = "HEADLINE_ASSERTED_REDUCTION"  # Does not assert completed execution.
    attributes = {
        "actor": _normal(subject), "action_family": "direct_headcount_reduction",
        "quantity": item.normalized_magnitude, "unit": item.unit,
        "comparison_operator": item.comparison_operator,
        "period": _normal(period or ""), "occurrence": _normal(occurrence.text) if occurrence else "",
        "action_phase": phase,
    }
    known = bool(period and occurrence)
    identity = (_sha(json.dumps(attributes, sort_keys=True)) if known
                else _sha(SCOPE_ID + "|unknown_occurrence|" + fact_id))
    fact = AtomicFact(
        fact_id, identity, record_id, "WORKFORCE", subject, bound["object"], action, -1,
        (quantity_text,), period, observed_at_utc[:10],
        "explicit_workforce_occurrence_signature_v1" if known else "unknown_occurrence_record_local_v1",
        fact_start, end, title[fact_start:end], object_text=bound["object"],
        bindings=bindings, scope_text=occurrence.text if occurrence else None,
        quantity_evidence=quantities,
    )
    return (WorkforceFact(fact, SCOPE_ID, EXTRACTOR_VERSION, phase,
                          "SUPPORTED_EVENT_SIGNATURE" if known else "UNKNOWN_OCCURRENCE",
                          occurrence, attributes),)


def workforce_event_link(left: WorkforceFact, right: WorkforceFact) -> WorkforceEventLink | None:
    """Only evidenced compatible occurrences merge; no date/actor-only fallback."""
    if not isinstance(left, WorkforceFact) or not isinstance(right, WorkforceFact):
        return None
    if any(row.scope_id != SCOPE_ID or row.extractor_version != EXTRACTOR_VERSION
           or row.identity_status != "SUPPORTED_EVENT_SIGNATURE" for row in (left, right)):
        return None
    if (left.fact.record_id == right.fact.record_id or not left.occurrence_span
            or not right.occurrence_span or not left.fact.period or not right.fact.period):
        return None
    if left.identity_attributes != right.identity_attributes:
        return None
    evidence = {}
    for row in (left, right):
        fact = row.fact
        evidence[fact.fact_id] = {
            "subject": fact.bindings["subject"], "predicate": fact.bindings["predicate"],
            "workforce_object": fact.bindings["object"], "period": fact.bindings["period"],
            "occurrence": row.occurrence_span, "quantity": fact.quantity_evidence[0].literal_span,
            "quantity_qualifier": fact.quantity_evidence[0].qualifier_span,
        }
    return WorkforceEventLink(
        (left.fact.fact_id, right.fact.fact_id), (left.fact.record_id, right.fact.record_id),
        "SUPPORTED_EVENT_SIGNATURE", dict(left.identity_attributes), evidence,
        "literal_workforce_action_quantity_period_and_restructuring_round_v1",
    )


def _load_policy() -> dict:
    try:
        return json.loads(Path(__file__).with_name("workforce_scope_policy_v4.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _policy_supported(policy: dict) -> bool:
    if not isinstance(policy, dict):
        return False
    if policy.get("policy_version") != "workforce-scope-policy-v1":
        return False
    expected = [{"scope_id": SCOPE_ID, "class": "WORKFORCE", "status": "SUPPORTED",
                 "extractor_version": EXTRACTOR_VERSION}]
    if policy.get("allowed_scopes") != expected:
        return False
    root = Path(__file__).resolve().parents[2]
    names = {"src/labflybain/atomic_facts_v4.py", "src/labflybain/workforce_scope_v4.py"}
    pinned = policy.get("source_sha256")
    if not isinstance(pinned, dict) or set(pinned) != names:
        return False
    try:
        return all(hashlib.sha256((root / name).read_bytes()).hexdigest() == pinned[name] for name in names)
    except OSError:
        return False


def extract_qualified_workforce(title: str, *, record_id: str,
                               observed_at_utc: str) -> tuple[WorkforceFact, ...]:
    """Fail closed to unqualified scopes/versions/source. No legacy fallback."""
    if not _policy_supported(_load_policy()):
        return ()
    return extract_workforce_direct(title, record_id=record_id, observed_at_utc=observed_at_utc)
