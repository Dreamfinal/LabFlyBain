# Atomic shadow qualification and staged relation contract

2026-10-04, D-065. This is a development qualification checklist, not a frozen
competition protocol. AtomicFact remains shadow/diagnostic. Increasing its count
is not an optimization target. Candidate discovery, ranking, cap24, angle schema
and the two-distinct-record/two-distinct-headline output gate are unchanged.

## Extractor evidence to collect before a semantic consumer

| Check | Measurement and required evidence | Failure / unknown |
|---|---|---|
| Literal provenance | Every emitted fact and every bound field has exact headline offsets/text; verify all measured outputs | Any invented field span or swallowed unrelated clause is a defect |
| Binding | Review subject, predicate, object, metric, instrument, period, scope and direction separately against the headline; retain unknown values | Nearest company or a noun called “release” is insufficient; missing field is not automatically a false assertion |
| Distinct fact roles | Synthetic and real cases keep disclosure/forecast apart from market reaction | A market cluster may not delete the disclosure/forecast or substitute for two news sources |
| Identity/versioning | Positive rewrite pairs cluster; direction/instrument/explicit phase changes stay separate; retain every source/version and catalyst annotation | Availability day is only a proxy; missing exchange session is unknown. Conservative nonmarket identity is not rewrite qualification |
| Direction | Predicate acts on the bound subject/metric; negative synthetics have zero false facts/directions | Global sentiment, dropping a suit, cutting energy use or an index move cannot set issuer-share direction |
| Real-news coverage | Fixed sample strata, raw annotations and per-field/per-fact judgments; classify asserted misses, actor gaps, unsupported grammar and intentional abstentions | Zero output cannot qualify through precision alone. Count gains cannot compensate for wrong binding or missing core classes |

Gate reporting uses PASS / FAIL / UNRESOLVED for each row and lists counterexamples.
No row can be silently skipped. Literal span checks must all pass; synthetic
negative cases must emit zero false facts. A known material binding error blocks
promotion. Real-field judgments are AI opinions on headline entailment, not human
gold, full-feed precision/recall or external factual verification. Qualification
needs evidence across core financial/forecast/reaction and operating/product/legal
cases, not a high total count concentrated in one actor. Unknown session identity,
missing classes or unreviewed misses keep the identity/coverage gates unresolved.
The current stage has no semantic consumer and does not claim qualification.

The frozen D-065 sample has 46 distinct titles: six per lexical bucket except
operations (four). Bucket priority and hashed selection are implemented in
`atomic_probe_v4.py`; buckets are inspection strata, not event labels. It was
frozen before extractor edits. Preserve baseline, raw annotations, each new source
snapshot and actual field-review revisions separately. The known corpus remains
development data even if sample indices were selected before this edit.

## Next stage: structured relation evidence, then rendering

Only after extractor/identity qualification, introduce an internal relation object:

```text
mechanism_family       generic mechanism category
source_fact_ids        grounded facts participating in this mechanism
affected_party         bound actor/party plus provenance, or explicitly unknown
decision_variable      specific quantity/constraint/choice under examination
verification_target    structured evidence task: party, variable, scope/period,
                       evidence type and what observation would test the link
relation_status        WATCH by default; directly reported link needs spans
```

Every structured field must trace to facts or a declared generic mechanism rule.
The evidence task may request new reporting; it must not invent a result. “Check
whether the stories relate” fails specificity. Actor equality and compatible role
labels alone do not supply a mechanism. Render angle and writer_question from
qualified fields afterwards; wording cannot rescue a weak relation. No teacher
question, regex, lens, relation hypothesis or expected answer is runtime input.

## Later stage: structural drop-one novelty

Construct an accepted AB signature from mechanism stages, affected parties,
decision variables, temporal phase and contradictions, with field provenance.
For an already bounded graph extension ABC, remove C's contributions and compare
the substantive signature with AB. Raw IDs, wording, extra source citations and
role-tag changes alone must not create novelty. If the reporting task is the
same, C is context. A new supported stage/party/decision/contradiction/phase may be
novel, including same-role progression. Unknown phase cannot become a new phase
by assigning a label. Do not enumerate all pairs/subsets of the corpus.

## Execution cadence

Use synthetic counterexamples and fixed real-news shadow measurements while
editing extraction/identity. Do not run a full Code/Fly replay for each small
change. At a coherent checkpoint, decide from gate evidence whether semantic
changes are ready; if they are, freeze source and run one fresh audited 40/686
cap24 per contestant, actual-card quality review, duplicate/hub diagnosis, then
separate matrix-v11 regression. Preserve intentional misses with reasons; do not
force 40/40 through exceptions. Full usable counts require full editorial review.

Shared EventGraph remains development scaffold. A formal independent-discovery or
attention-versus-ranking competition question still requires the owner to freeze
it. Luna/holdout stay paused; this checklist changes neither contestant meaning
nor the ≥687 usable-nonduplicate goal.
