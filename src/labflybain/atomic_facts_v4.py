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

_DOWN = r"falls?|fell|drops?|dropped|slumps?|plunges?|tumbles?|declines?|sinks?|slips?|slides?|cuts?|lowers?|reduces?|halts?|restricts?|eliminates?|lays off|laid off"
_UP = r"rises?|rose|gains?|climbs?|rallies|rebounds?|raises?|increases?|expands?|resumes?|adds?"
_MOVE = rf"(?:{_DOWN}|{_UP})"
_MARKET_MOVE = r"falls?|fell|drops?|dropped|slumps?|plunges?|tumbles?|declines?|sinks?|slips?|slides?|rises?|rose|gains?|climbs?|rallies|rebounds?"
_MARKET = re.compile(rf"\b(?P<metric>shares?|stocks?|equities|index)\s+(?:price\s+)?(?P<predicate>{_MARKET_MOVE})\b", re.I)
_FINANCIAL = re.compile(rf"\b(?P<metric>revenue|earnings|profits?|sales|margin|income)\s+(?P<predicate>{_MOVE})\b(?!\s+short\b)", re.I)
_FINANCIAL_VALUE = re.compile(r"\b(?P<metric>revenue|earnings|profits?|sales|margin|income)\s+(?P<predicate>reaches?|totals?)\s+\$?\d+(?:[,.]\d+)*\s*(?:%|percent|billion|million|bn)?",re.I)
_ESTIMATE = re.compile(r"\b(?P<predicate>misses|missed|beats|beat|meets|met)\s+(?P<object>estimates?|expectations?)\b",re.I)
_SHORTFALL = re.compile(r"\b(?P<metric>revenue|earnings|profits?|sales|margin|income)\s+(?P<predicate>falls? short of)\s+(?P<object>estimates?|expectations?)\b",re.I)
_FORECAST = re.compile(rf"\b(?P<predicate>{_MOVE}|maintains?|reaffirms?|releases?|issues|issued|updates?|revises?|provides?)\s+(?:(?:its|the|Q[1-4]|20\d{{2}}|revenue|sales|earnings|profit)\s+){{0,5}}(?P<metric>outlook|forecast|guidance)\b", re.I)
_CLAUSE_WORDS = r"and|but|while|whereas|after(?![- ]hours\b)|because|due to|following|amid|as|despite|although"
_STRUCTURAL = r"(?<!\d)[,:]|[,:](?!\d)|\s[-–—]\s|[;|]"
_CLAUSE = re.compile(rf"\b(?:{_CLAUSE_WORDS})\b|{_STRUCTURAL}", re.I)
_SUBJECT_RESET = re.compile(rf"\b(?:but|while|whereas|after(?![- ]hours\b)|because|due to|following|amid|as|despite|although)\b|{_STRUCTURAL}", re.I)
_DISCLOSURE = re.compile(rf"\b(?P<predicate>reports?|posts?|discloses?)\b(?:(?!\b(?:{_CLAUSE_WORDS})\b|{_STRUCTURAL}).){{0,90}}?\b(?P<metric>revenue|earnings|profit|results|sales)\b", re.I)
_CAPACITY = re.compile(rf"\b(?P<metric>production|capacity|deliveries|output)\s+(?P<predicate>{_MOVE})\b|\b(?P<action>{_MOVE})\s+(?:its\s+)?(?P<object>production|capacity|deliveries|output)\b", re.I)
_PRODUCT = re.compile(r"\b(?P<predicate>launches|launched|releases|released|unveils|unveiled|introduces|introduced|rolls out|rolled out|adds support)\b", re.I)
_PRODUCT_OBJECT = re.compile(r"\b(?:software|hardware|tools?|services?|features?|updates?|versions?|builds?|models?|platforms?|devices?|phones?|chips?|processors?|browsers?|support|operating system|apps?|cameras?)\b",re.I)
_WORKFORCE = re.compile(r"\b(?P<predicate>cuts?|eliminates?|reduces?|adds?)\s+(?:(?:its|the|more than|about|nearly|up to)\s+)?(?:[\d,.]+\s+)?(?P<metric>jobs?|positions?|workforce|headcount)\b|\b(?P<action>lays off|laid off)\s+(?:[\d,.]+\s+)?(?P<object>employees?|workers?|staff)\b",re.I)
_LEGAL = re.compile(r"\b(?P<predicate>drops?|files?|settles?)\s+(?:(?:a|the|its)\s+)?(?:\$?[0-9,.]+\s+million\s+)?(?P<metric>lawsuit|suit|complaint)\b", re.I)
_REGULATORY = re.compile(r"\b(?P<predicate>approves?|restricts?|bans?|certifies|clears?)\b", re.I)
_CATALYST = re.compile(r"\b(?:after(?![- ]hours\b)|because|due to|following|amid|as)\b", re.I)
_CONTEXT = re.compile(r"\b(?:after(?![- ]hours\b)|because|due to|following|amid|as|despite|although)\b",re.I)
_QUANTITY = re.compile(r"(?<!\w)\$?\d+(?:[,.]\d+)*\s*(?:%|percent|billion|million|bn)?", re.I)
_PERIOD = re.compile(r"\b(?:Q[1-4](?:\s+20\d{2})?|20\d{2}|first quarter|second quarter|third quarter|fourth quarter)\b", re.I)
_UNCERTAIN = re.compile(r"\b(?:could|would|may|might|will|plans? to|set to|expected to|upcoming|should|not|never|no|whether)\b",re.I)
_NONASSERTED_PREFIX = re.compile(r"\b(?:if|unless|whether|assuming|expects?|predicts?|hopes?|rumors?|rumoured|rumored|how to)\b",re.I)
_EPISTEMIC_HEADER = re.compile(r'^\s*(?:rumors?|rumoured|rumored|hypothetical|prediction|scenario|what if)\s*:',re.I)
_SUBJECT_LINK = re.compile(r"(?:\s|'s|’s|\b(?:inc|corp|corporation|ltd|plc|finally|quietly|officially|today|now|just|recently|also|again)\b|[.]|\((?:NASDAQ|NYSE|AMEX):[A-Z.]+\)|\bQ[1-4](?:\s+20\d{2})?\b|\b20\d{2}\b)*",re.I)
_TICKER = re.compile(r'\((?:NASDAQ|NYSE|AMEX):[A-Z.]+\)',re.I)

@dataclass(frozen=True)
class EvidenceSpan:
    start: int
    end: int
    text: str

def _span(title: str, start: int, end: int) -> EvidenceSpan:
    return EvidenceSpan(start,end,title[start:end])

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
    metric: str | None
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
    object_text: str | None = None
    instrument: str | None = None
    temporal_phase: str | None = None
    bindings: dict[str, EvidenceSpan] = field(default_factory=dict)
    assertion_status: str = 'HEADLINE_ASSERTED'
    market_session: str | None = None
    scope_text: str | None = None
    context_annotations: tuple[EvidenceSpan, ...] = ()
    context_kind: str | None = None
    comparison_status: str | None = None

def extract_atomic_facts(title: str, *, record_id: str, observed_at_utc: str,
                         actors: Iterable[str] = (), actor_aliases: Mapping[str, Iterable[str]] | None = None) -> tuple[AtomicFact, ...]:
    """Unknown/ambiguous subject bindings are omitted rather than guessed.

    Every fact is grounded in a literal title span. Internal facts from one
    record can never replace the separate two-record output validator.
    """
    actors = tuple(dict.fromkeys(actors))
    if _EPISTEMIC_HEADER.search(title):return ()
    aliases = actor_aliases or {}
    occurrences = []
    ticker_ranges=[m.span() for m in _TICKER.finditer(title)]
    for actor in actors:
        for surface in set((actor, *aliases.get(actor, ()))):
            for match in re.finditer(r'(?<!\w)' + re.escape(surface) + r'(?!\w)', title, re.I):
                if any(start<=match.start()<end for start,end in ticker_ranges):continue
                occurrences.append((match.start(), match.end(), actor))
    matches = []
    for kind, pattern in [('MARKET_REACTION',_MARKET),('DISCLOSURE',_FINANCIAL),('DISCLOSURE',_FINANCIAL_VALUE),
                          ('EXPECTATION_COMPARISON',_ESTIMATE),('EXPECTATION_COMPARISON',_SHORTFALL),
                          ('FORECAST_EXPECTATION',_FORECAST),('DISCLOSURE',_DISCLOSURE),
                          ('SUPPLY_CAPACITY',_CAPACITY),('PRODUCT_CHANGE',_PRODUCT),
                          ('LEGAL_ACTION',_LEGAL),('REGULATORY_ACTION',_REGULATORY),
                          ('WORKFORCE',_WORKFORCE)]:
        for match in pattern.finditer(title):
            matches.append((match.start(),kind,match))
    accepted=[]
    for _,kind,match in sorted(matches,key=lambda row:(row[0],row[1])):
        prior=[row for row in occurrences if row[1]<=match.start()]
        if not prior:continue
        nearest=max(prior,key=lambda row:(row[1],row[0]))
        subject=nearest[2]
        # A coordinated list is not a singular subject. Without a joint-subject
        # representation, abstain rather than attributing the action to the
        # final recognized name (including comparisons and alternatives).
        if any(row[1]<=nearest[0] and re.fullmatch(r'\s*(?:and|or|&|,|/|vs\.?|versus)\s*',title[row[1]:nearest[0]],re.I)
               for row in occurrences):continue
        scope_start=max([0,*(m.end() for m in _CLAUSE.finditer(title,0,nearest[0]))])
        if _NONASSERTED_PREFIX.search(title[scope_start:nearest[0]]):continue
        # An organization on the far side of a clause boundary is not
        # silently inherited by a new unnamed event.
        intervening=title[nearest[1]:match.start()]
        if _SUBJECT_RESET.search(_TICKER.sub('',intervening)):
            # Financial ellipsis after a comma is allowed only when a prior
            # bound financial fact supplies the same grammatical subject.
            commas=list(re.finditer(',',intervening))
            if kind not in {'DISCLOSURE','EXPECTATION_COMPARISON'} or not commas:continue
            last=commas[-1]
            if _SUBJECT_LINK.fullmatch(intervening[last.end():]) is None:continue
            anchor=nearest[1]+last.start()
            if not any(f.subject==subject and f.fact_class=='DISCLOSURE' and nearest[0]<=f.span_start<f.span_end<=anchor for f in accepted):continue
        elif _SUBJECT_LINK.fullmatch(intervening) is None:
            # Reuse a subject only across an explicit coordination whose
            # preceding fact was itself accepted; never nearest-name guess.
            conjunctions=list(re.finditer(r'\band\b',intervening,re.I))
            if not conjunctions or _SUBJECT_LINK.fullmatch(intervening[conjunctions[-1].end():]) is None:continue
            anchor=nearest[1]+conjunctions[-1].start()
            if not any(f.subject==subject and nearest[0]<=f.span_start<f.span_end<=anchor for f in accepted):continue
        # A predicate-to-metric match must not swallow a different actor.
        if any(row[2]!=subject and match.start()<=row[0]<match.end() for row in occurrences): continue
        data=match.groupdict()
        predicate=data.get('predicate') or data.get('action')
        metric=data.get('metric') or (data.get('object') if kind!='EXPECTATION_COMPARISON' else None)
        # Restrict/clear only qualify as regulatory facts when a regulator
        # is named or the surrounding title explicitly identifies a rule.
        clause_start=max([nearest[0],*(m.end() for m in _CLAUSE.finditer(title,0,match.start()))])
        # The span covers the bound predicate and its local qualifier/amount;
        # retain other clauses separately instead of swallowing their facts.
        start=match.start()
        separator=_CLAUSE.search(title,match.end())
        end=separator.start() if separator else len(title)
        later_actors=[row[0] for row in occurrences if row[2]!=subject and row[0]>=match.end()]
        if later_actors: end=min(end,min(later_actors))
        span=title[start:end].strip()
        end=start+len(span)
        local=title[clause_start:end]
        if '?' in title or _UNCERTAIN.search(local):continue
        if kind=='PRODUCT_CHANGE' and not _PRODUCT_OBJECT.search(title[match.end():end]):continue
        if kind=='REGULATORY_ACTION':
            if not re.search(r'\b(?:regulator|regulatory|authority|commission|FAA|FTC)\b',local,re.I):continue
            if not re.search(r'\b(?:exports?|imports?|production|merger|certification|license|rules?|flights?|operations?)\b',title[match.end():end],re.I):continue
        catalyst=()
        catalyst_evidence=()
        context_evidence=()
        context_kind=None
        if kind=='MARKET_REACTION':
            marker=(_CONTEXT.match(title,separator.start()) if separator and end<=separator.start()
                    and not title[end:separator.start()].strip() else None)
            if marker:
                boundary=re.search(rf'\b(?:and|but|while|whereas)\b|{_STRUCTURAL}',title[marker.end():],re.I)
                cause_end=marker.end()+boundary.start() if boundary else len(title)
                cause_end=len(title[:cause_end].rstrip())
                context_evidence=(_span(title,marker.start(),cause_end),)
                context_kind='CONTRAST_REPORTED' if _normal(marker.group(0)) in {'despite','although'} else 'CONTEXT_REPORTED_NOT_VERIFIED_CAUSE'
                if _CATALYST.fullmatch(marker.group(0)):
                    catalyst_evidence=context_evidence
                    catalyst=tuple(s.text for s in catalyst_evidence)
        period_match=next((m for m in _PERIOD.finditer(title,clause_start,end)
                           if not re.fullmatch(r'20\d{2}',m.group(0)) or
                           re.search(r'\b(?:in|for|during|by|through|of|since|FY)\s*$',title[clause_start:m.start()],re.I)),None)
        period=period_match.group(0) if period_match else None
        day=observed_at_utc[:10]
        direction=_direction(predicate) if kind in {'MARKET_REACTION','FORECAST_EXPECTATION','DISCLOSURE','SUPPLY_CAPACITY','WORKFORCE'} else 0
        quantities=tuple(m.group(0).strip() for m in _QUANTITY.finditer(span)
                         if not period_match or not (start+m.start()<period_match.end() and start+m.end()>period_match.start()))
        predicate_group='predicate' if data.get('predicate') else 'action'
        metric_group='metric' if data.get('metric') else ('object' if data.get('object') and kind!='EXPECTATION_COMPARISON' else None)
        bindings={'subject':_span(title,nearest[0],nearest[1]),
                  'predicate':_span(title,*match.span(predicate_group))}
        if metric_group:bindings['metric']=_span(title,*match.span(metric_group))
        if period_match:bindings['period']=_span(title,*period_match.span())
        object_text=None
        scope_text=None
        if kind in {'PRODUCT_CHANGE','REGULATORY_ACTION'}:
            object_start=match.end()
            while object_start<end and title[object_start].isspace():object_start+=1
            scope=re.search(r'\b(?:for|to|on|in|with|by|from|at|through)\b',title[object_start:end],re.I)
            object_end=object_start+scope.start() if scope else end
            object_end=len(title[:object_end].rstrip())
            if object_start<object_end:
                object_text=title[object_start:object_end]
                bindings['object']=_span(title,object_start,object_end)
            if scope:
                scope_text=title[object_start+scope.start():end]
                bindings['scope']=_span(title,object_start+scope.start(),end)
            if kind=='PRODUCT_CHANGE' and not _PRODUCT_OBJECT.search(object_text or ''):continue
        elif kind=='EXPECTATION_COMPARISON':
            object_text=data['object']
            bindings['object']=_span(title,*match.span('object'))
        elif metric_group and match.start(metric_group)>=match.end(predicate_group):
            object_text=match.group(metric_group)
            bindings['object']=bindings['metric']
        for i,evidence in enumerate(catalyst_evidence):bindings[f'catalyst_{i}']=evidence
        for i,evidence in enumerate(context_evidence):bindings[f'context_{i}']=evidence
        instrument=None
        phase=None
        comparison_status=None
        if kind=='EXPECTATION_COMPARISON':
            comparison_status=('BELOW' if re.fullmatch(r'misses|missed|falls? short of',predicate,re.I) else
                               'ABOVE' if re.fullmatch(r'beats|beat',predicate,re.I) else 'MEETS')
            bindings['comparison_status']=bindings['predicate']
        if kind=='MARKET_REACTION':
            basis='availability_day_proxy_not_verified_market_session'
            # Quantity changes are versions, not new reaction identities.
            instrument='index' if _normal(metric)=='index' else 'equity'
            bindings['instrument']=bindings['metric']
            phase_match=re.search(r'\b(?:premarket|after[- ]hours|intraday|at (?:the )?close)\b',local,re.I)
            phase=_normal(phase_match.group(0)) if phase_match else None
            if phase=='after hours':phase='after-hours'
            if phase_match:bindings['temporal_phase']=_span(title,clause_start+phase_match.start(),clause_start+phase_match.end())
            identity='|'.join((kind,subject,instrument,day,str(direction),phase or '',_normal(period or '')))
        else:
            basis='bound_fact_content_and_period_conservative'
            identity='|'.join((kind,subject,_normal(metric or ''),str(direction),_normal(period or ''),_normal(span)))
        fact_id=_sha('|'.join((record_id,kind,str(start),str(end))))
        accepted.append(AtomicFact(fact_id,_sha(identity),record_id,kind,subject,metric,predicate,direction,
                                  quantities,period,day,basis,start,end,title[start:end],catalyst,
                                  object_text,instrument,phase,bindings,scope_text=scope_text,
                                  context_annotations=context_evidence,context_kind=context_kind,
                                  comparison_status=comparison_status))
    return tuple(sorted({f.fact_id:f for f in accepted}.values(),key=lambda f:(f.span_start,f.fact_class)))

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
                 'catalyst_annotations':sorted({(self.facts[ident].record_id,span) for ident in ids for span in self.facts[ident].catalyst_spans}),
                 'context_annotations':sorted({(self.facts[ident].record_id,self.facts[ident].context_kind,span.text)
                                               for ident in ids for span in self.facts[ident].context_annotations})}
                for key,ids in sorted(self.clusters.items())]
