"""Third isolated qualified scope: literal direct production constraints only."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from ..atomic_facts_v4 import AtomicFact, EvidenceSpan

SCOPE_ID = "SUPPLY_CAPACITY_DIRECT_CONSTRAINT_V1"
EXTRACTOR_VERSION = "supply-capacity-direct-constraint-v1"
ROOT = Path(__file__).resolve().parents[3]
SELF_PATH = "src/labflybain/supply_scope_v4/__init__.py"
FOUNDATION_PATH = "src/labflybain/atomic_facts_v4.py"
_PROPER = r"[A-Z][A-Za-z0-9]*(?:\s+[A-Z][A-Za-z0-9]*){0,3}?"
_MODEL = r"[A-Z0-9][A-Za-z0-9]*(?:\s+[A-Z0-9][A-Za-z0-9]*){0,3}?"
_BODY = re.compile(rf"(?P<subject>{_PROPER})\s+"
                   r"(?P<action>(?i:restricts|limits|halts|suspends|freezes))\s+"
                   r"(?P<object>(?P<owner>[A-Z][A-Za-z0-9]*)\s+"
                   rf"(?P<product>(?P<model>{_MODEL})\s+(?P<category>(?i:aircraft|chip|vehicle)))\s+"
                   r"(?P<metric>(?i:production)))")
_RESERVED = re.compile(
    r"\b(?:and|or|to|of|for|in|by|with|as|after|before|when|while|because|following|"
    r"despite|although|according|via|on|at|from|into|under|over|around|between|among|"
    r"since|during|without|across|finally|say|says|said|announce|announces|announced|"
    r"confirm|confirms|confirmed|report|reports|reported|claim|claims|claimed|suggest|"
    r"suggests|suggested|deny|denies|denied|unit|subsidiary|supplier|competitor|rival|"
    r"restricts|limits|halts|suspends|freezes)\b", re.I)
_NAV = re.compile(r"Here(?:'|’|â€™)s (?i:How it (?:Impacts|Affects)) "
                  r"(?P<target>[A-Z][A-Za-z0-9]*(?:\s+[A-Z][A-Za-z0-9]*){0,7})")
_UNASSERTED = re.compile(r"\b(?:if|unless|whether|rumors?|rumoured|rumored|hypothetical|"
                        r"what|why|how|should|could|would|may|might|will|tomorrow|planned|"
                        r"plans?|expects?|predicted|not|never|cancelled|proposed|reportedly|"
                        r"allegedly|forecast|preview|best|compare|comparison)\b", re.I)

def _norm(s): return " ".join(s.casefold().split())
def _hash(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode("utf-8")).hexdigest()
def _span(title,start,end): return EvidenceSpan(start,end,title[start:end])

@dataclass(frozen=True)
class SupplyFact:
    fact: AtomicFact
    scope_id: str
    extractor_version: str
    production_owner: str
    product: str
    category: str
    constraint_kind: str
    direction_rule: str
    identity_status: str
    identity_attributes: dict
    source_title: str
    observed_at_utc: str

@dataclass(frozen=True)
class SupplyEventLink:
    source_fact_ids: tuple[str,str]
    source_record_ids: tuple[str,str]
    link_kind: str
    discriminating_attributes: dict
    literal_evidence: tuple[dict[str,EvidenceSpan],dict[str,EvidenceSpan]]
    derivation_rule: str

def extract_supply_direct(title: str, *, record_id: str, observed_at_utc: str) -> tuple[SupplyFact,...]:
    if not all(isinstance(v,str) and v for v in (title,record_id,observed_at_utc)):
        return ()
    try:
        observed=datetime.fromisoformat(observed_at_utc.replace("Z","+00:00"))
        if observed.tzinfo is None or observed.utcoffset() is None: return ()
        observed=observed.astimezone(timezone.utc)
    except (ValueError,OverflowError): return ()
    if title != title.strip(): return ()
    end=len(title)-int(title.endswith("."))
    body=title[:end]
    if "," in body:
        body,tail=body.split(",",1)
        navigation=_NAV.fullmatch(tail.strip())
        if navigation is None or _RESERVED.search(navigation["target"]): return ()
        end=len(body)
    if _UNASSERTED.search(body) or re.search(r"[,:;?!/()'’—–]",body): return ()
    bindings={}
    for field,expression in [
        ("occurrence",r"\s+(?P<value>(?i:constraint episode)\s+[1-9]\d*)$"),
        ("period",r"\s+(?i:on)\s+(?P<value>\d{4}-\d{2}-\d{2})$"),
        ("geography",r"\s+(?i:in)\s+(?P<marker>(?i:region))\s+(?P<value>[A-Z][A-Za-z0-9]*)$"),
    ]:
        m=re.search(expression,body)
        if m:
            bindings[field]=_span(title,*m.span("value"))
            if field=="geography": bindings["geography_marker"]=_span(title,*m.span("marker"))
            body=body[:m.start()]
    if "period" in bindings:
        try: event_date=date.fromisoformat(bindings["period"].text)
        except ValueError: return ()
        if event_date > observed.date(): return ()
    match=_BODY.fullmatch(body)
    if match is None: return ()
    if any(_RESERVED.search(match[g]) for g in ("subject","owner","model")): return ()
    if not re.search(r"[A-Za-z]",match["model"]): return ()
    for key,group in (("subject","subject"),("predicate","action"),("production_owner","owner"),
                      ("product","product"),("product_category","category"),("object","object"),("metric","metric")):
        bindings[key]=_span(title,*match.span(group))
    kind={"restricts":"RESTRICTION","limits":"RESTRICTION","halts":"HALT","suspends":"HALT","freezes":"FREEZE"}[_norm(match["action"])]
    rule="halt_or_suspend_bound_production" if kind=="HALT" else "restriction_does_not_assert_output_decline"
    period=bindings["period"].text if "period" in bindings else None
    attrs={"actor":_norm(match["subject"]),"production_owner":_norm(match["owner"]),
           "product":_norm(match["product"]),"product_category":match["category"].upper(),
           "constraint_kind":kind,"calendar_date":period,
           "episode":_norm(bindings["occurrence"].text) if "occurrence" in bindings else None,
           "geography":_norm(bindings["geography"].text) if "geography" in bindings else None}
    status="SUPPORTED_EVENT_SIGNATURE" if all(v is not None for v in attrs.values()) else "UNKNOWN_EPISODE"
    fid=_hash([SCOPE_ID,record_id,match.start("action"),end,title])
    identity=_hash([SCOPE_ID,attrs]) if status=="SUPPORTED_EVENT_SIGNATURE" else _hash([SCOPE_ID,fid,status])
    fact=AtomicFact(fact_id=fid,event_identity=identity,record_id=record_id,fact_class="SUPPLY_CAPACITY",
                    subject=match["subject"],metric=match["metric"],predicate=match["action"],
                    direction=-1 if kind=="HALT" else 0,quantities=(),period=period,
                    availability_day=observed.date().isoformat(),identity_basis=status,
                    span_start=match.start("action"),span_end=end,evidence_span=title[match.start("action"):end],
                    object_text=match["object"],bindings=bindings)
    return (SupplyFact(fact,SCOPE_ID,EXTRACTOR_VERSION,match["owner"],match["product"],
                       match["category"].upper(),kind,rule,status,attrs,title,observed_at_utc),)

def supply_event_link(left: SupplyFact,right: SupplyFact) -> SupplyEventLink | None:
    for row in (left,right):
        if not isinstance(row,SupplyFact) or row.identity_status!="SUPPORTED_EVENT_SIGNATURE": return None
        if extract_supply_direct(row.source_title,record_id=row.fact.record_id,
                                 observed_at_utc=row.observed_at_utc)!=(row,): return None
    if left.fact.record_id==right.fact.record_id or left.identity_attributes!=right.identity_attributes: return None
    return SupplyEventLink((left.fact.fact_id,right.fact.fact_id),(left.fact.record_id,right.fact.record_id),
                           "SUPPORTED_EVENT_SIGNATURE",dict(left.identity_attributes),
                           (dict(left.fact.bindings),dict(right.fact.bindings)),
                           "literal_actor_owner_product_kind_region_calendar_constraint_episode_v1")

def _load_policy():
    try: return json.loads(Path(__file__).with_name("policy.json").read_text(encoding="utf-8"))
    except (OSError,ValueError): return {}
def _policy_supported(policy):
    expected=[{"scope_id":SCOPE_ID,"class":"SUPPLY_CAPACITY","extractor_version":EXTRACTOR_VERSION,"status":"SUPPORTED"}]
    if not isinstance(policy,dict) or policy.get("policy_version")!="supply-scope-policy-v1": return False
    if policy.get("allowed_scopes")!=expected or policy.get("semantic_consumer_enabled") is not False: return False
    pins=policy.get("source_sha256")
    if not isinstance(pins,dict) or set(pins)!={SELF_PATH,FOUNDATION_PATH}: return False
    try:
        return all(isinstance(value,str) and hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value for name,value in pins.items())
    except OSError: return False
def extract_qualified_supply(title: str, *, record_id: str, observed_at_utc: str) -> tuple[SupplyFact,...]:
    if not _policy_supported(_load_policy()): return ()
    return extract_supply_direct(title,record_id=record_id,observed_at_utc=observed_at_utc)
