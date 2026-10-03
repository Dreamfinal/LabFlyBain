"""Internal, title-grounded atomic facts; never an emitted-angle quota.

Conservative predicate/metric binding. Availability-day reaction clusters are
diagnostics, NOT verified exchange sessions and NOT active editorial dedup.
Evidence spans and all versions/catalyst annotations survive clustering.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import hashlib
import re
from typing import Iterable, Mapping

_DOWN = r"falls?|fell|drops?|dropped|slumps?|plunges?|tumbles?|declines?|sinks?|slips?|cuts?|lowers?|reduces?|halts?|restricts?"
_UP = r"rises?|rose|gains?|climbs?|rallies|rebounds?|raises?|increases?|expands?|resumes?"
_MOVE = rf"(?:{_DOWN}|{_UP})"
_MARKET = re.compile(rf"\b(?P<metric>shares?|stocks?|equities|index)\s+(?:price\s+)?(?P<predicate>{_MOVE})\b", re.I)
_FINANCIAL = re.compile(rf"\b(?P<metric>revenue|earnings|profits?|sales|margin|income)\s+(?P<predicate>{_MOVE})\b", re.I)
_FORECAST = re.compile(rf"\b(?P<predicate>{_MOVE}|maintains?|reaffirms?)\s+(?:(?:its|the|revenue|sales|earnings|profit)\s+){{0,3}}(?P<metric>outlook|forecast|guidance)\b", re.I)
_CLAUSE_WORDS = r"and|but|while|whereas|after|because|due to|following|amid|as"
_STRUCTURAL = r"(?<!\d)[,:]|[,:](?!\d)|\s[-–—]\s|[;|]"
_CLAUSE = re.compile(rf"\b(?:{_CLAUSE_WORDS})\b|{_STRUCTURAL}", re.I)
_SUBJECT_RESET = re.compile(rf"\b(?:but|while|whereas|after|because|due to|following|amid|as)\b|{_STRUCTURAL}", re.I)
_DISCLOSURE = re.compile(rf"\b(?P<predicate>reports?|posts?|discloses?)\b(?:(?!\b(?:{_CLAUSE_WORDS})\b|{_STRUCTURAL}).){{0,90}}?\b(?P<metric>revenue|earnings|profit|results|sales)\b", re.I)
_CAPACITY = re.compile(rf"\b(?P<metric>production|capacity|deliveries|output)\s+(?P<predicate>{_MOVE})\b|\b(?P<action>{_MOVE})\s+(?:its\s+)?(?P<object>production|capacity|deliveries|output)\b", re.I)
_PRODUCT = re.compile(r"\b(?P<predicate>launches?|launched|releases?|released|unveils?|adds?\s+support)\b", re.I)
_LEGAL = re.compile(r"\b(?P<predicate>drops?|files?|settles?)\s+(?:(?:a|the|its)\s+)?(?:\$?[0-9,.]+\s+million\s+)?(?P<metric>lawsuit|suit|complaint)\b", re.I)
_REGULATORY = re.compile(r"\b(?P<predicate>approves?|restricts?|bans?|certifies|clears?)\b", re.I)
_CATALYST = re.compile(r"\b(?:after|because|due to|following|amid|as)\b", re.I)
_QUANTITY = re.compile(r"(?<!\w)\$?\d+(?:[,.]\d+)*\s*(?:%|percent|billion|million|bn)?", re.I)
_PERIOD = re.compile(r"\b(?:Q[1-4](?:\s+20\d{2})?|20\d{2}|first quarter|second quarter|third quarter|fourth quarter)\b", re.I)

def _sha(value: str) -> str:
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

def _normal(value: str) -> str:
    return ' '.join(value.casefold().split())

def _direction(predicate: str) -> int:
    if re.fullmatch(_DOWN, predicate, re.I): return -1
    if re.fullmatch(_UP, predicate, re.I): return 1
    return 0

@dataclass(frozen=True)
class AtomicFact:
    fact_id: str
    event_identity: str
    record_id: str
    fact_class: str
    subject: str
    metric: str
    predicate: str
    direction: int
    quantities: tuple[str, ...]
    period: str | None
    availability_day: str
    identity_basis: str
    span_start: int
    span_end: int
    evidence_span: str
    catalyst_spans: tuple[str, ...] = ()

def extract_atomic_facts(title: str, *, record_id: str, observed_at_utc: str,
                         actors: Iterable[str] = (), actor_aliases: Mapping[str, Iterable[str]] | None = None) -> tuple[AtomicFact, ...]:
    """Unknown/ambiguous subject bindings are omitted rather than guessed.

    Every fact is grounded in a literal title span. Internal facts from one
    record can never replace the separate two-record output validator.
    """
    actors = tuple(dict.fromkeys(actors))
    aliases = actor_aliases or {}
    occurrences = []
    for actor in actors:
        for surface in set((actor, *aliases.get(actor, ()))):
            for match in re.finditer(r'(?<!\w)' + re.escape(surface) + r'(?!\w)', title, re.I):
                occurrences.append((match.start(), match.end(), actor))
    def subject_before(position: int) -> str | None:
        prior = [row for row in occurrences if row[1] <= position]
        if not prior: return None
        return max(prior, key=lambda row: (row[1],row[0]))[2]
    facts = []
    matches = []
    for kind, pattern in [('MARKET_REACTION',_MARKET),('DISCLOSURE',_FINANCIAL),
                          ('FORECAST_EXPECTATION',_FORECAST),('DISCLOSURE',_DISCLOSURE),
                          ('SUPPLY_CAPACITY',_CAPACITY),('PRODUCT_CHANGE',_PRODUCT),
                          ('LEGAL_ACTION',_LEGAL),('REGULATORY_ACTION',_REGULATORY)]:
        for match in pattern.finditer(title):
            subject = subject_before(match.start())
            if not subject: continue
            # An organization on the far side of a clause boundary is not
            # silently inherited by a new unnamed event.
            nearest = max((row for row in occurrences if row[2]==subject and row[1]<=match.start()),key=lambda row:row[1])
            intervening=title[nearest[1]:match.start()]
            if _SUBJECT_RESET.search(intervening): continue
            # A predicate-to-metric match must not swallow a different actor.
            if any(row[2]!=subject and match.start()<=row[0]<match.end() for row in occurrences): continue
            data=match.groupdict()
            predicate=data.get('predicate') or data.get('action')
            metric=data.get('metric') or data.get('object') or ('regulatory_action' if kind=='REGULATORY_ACTION' else 'product')
            # Restrict/clear only qualify as regulatory facts when a regulator
            # is named or the surrounding title explicitly identifies a rule.
            if kind=='REGULATORY_ACTION' and not re.search(r'\b(?:regulator|regulatory|authority|commission|FAA|FTC|rule|ban|certification)\b',title,re.I):
                continue
            clause_start=max([nearest[0],*(m.end() for m in _CLAUSE.finditer(title,0,match.start()))])
            matches.append((kind,match,subject,metric,predicate,clause_start))
    for kind,match,subject,metric,predicate,clause_start in matches:
        # The span covers the bound predicate and its local qualifier/amount;
        # retain other clauses separately instead of swallowing their facts.
        start=match.start()
        separator=_CLAUSE.search(title,match.end())
        end=separator.start() if separator else len(title)
        later_actors=[row[0] for row in occurrences if row[2]!=subject and row[0]>=match.end()]
        if later_actors: end=min(end,min(later_actors))
        span=title[start:end].strip()
        end=start+len(span)
        catalyst=()
        if kind=='MARKET_REACTION':
            marker=_CATALYST.search(title,match.end())
            if marker:
                catalyst=(title[marker.start():].strip(),)
        period_match=_PERIOD.search(title,clause_start,end)
        period=period_match.group(0) if period_match else None
        day=observed_at_utc[:10]
        direction=_direction(predicate) if kind in {'MARKET_REACTION','FORECAST_EXPECTATION','DISCLOSURE','SUPPLY_CAPACITY'} else 0
        quantities=tuple(m.group(0).strip() for m in _QUANTITY.finditer(span)
                         if not period_match or not (start+m.start()<period_match.end() and start+m.end()>period_match.start()))
        if kind=='MARKET_REACTION':
            basis='availability_day_proxy_not_verified_market_session'
            # Quantity changes are versions, not new reaction identities.
            instrument='index' if _normal(metric)=='index' else 'equity'
            identity='|'.join((kind,subject,instrument,day,str(direction)))
        else:
            basis='bound_fact_content_and_period_conservative'
            identity='|'.join((kind,subject,_normal(metric),str(direction),_normal(period or ''),_normal(span)))
        fact_id=_sha('|'.join((record_id,kind,str(start),str(end))))
        facts.append(AtomicFact(fact_id,_sha(identity),record_id,kind,subject,metric,predicate,direction,
                                quantities,period,day,basis,start,end,title[start:end],catalyst))
    return tuple(sorted({f.fact_id:f for f in facts}.values(),key=lambda f:(f.span_start,f.fact_class)))

@dataclass
class AtomicFactIndex:
    facts: dict[str, AtomicFact] = field(default_factory=dict)
    clusters: dict[str, list[str]] = field(default_factory=dict)

    def ingest(self, facts: Iterable[AtomicFact]) -> None:
        for fact in facts:
            if fact.fact_id in self.facts: continue
            self.facts[fact.fact_id]=fact
            self.clusters.setdefault(fact.event_identity,[]).append(fact.fact_id)

    def diagnostics(self) -> dict:
        return {'atomic_fact_versions':len(self.facts),'atomic_identity_clusters_diagnostic':len(self.clusters),
                'market_reaction_clusters_proxy':sum(self.facts[ids[0]].fact_class=='MARKET_REACTION' for ids in self.clusters.values()),
                'atomic_records_with_facts':len({f.record_id for f in self.facts.values()})}

    def cluster_rows(self) -> list[dict]:
        return [{'event_identity':key,'fact_class':self.facts[ids[0]].fact_class,
                 'identity_basis':self.facts[ids[0]].identity_basis,'fact_ids':list(ids),
                 'record_ids':sorted({self.facts[ident].record_id for ident in ids}),
                 'catalyst_annotations':sorted({(self.facts[ident].record_id,span) for ident in ids for span in self.facts[ident].catalyst_spans})}
                for key,ids in sorted(self.clusters.items())]
