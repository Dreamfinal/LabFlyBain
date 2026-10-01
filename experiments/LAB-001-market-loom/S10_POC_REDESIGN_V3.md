# S10 LAB-001 POC Redesign v3

## Why this redesign exists

LAB-001 was spending more effort qualifying a production-like news-data architecture than testing the actual FlyBrain hypothesis.

The owner has explicitly changed the immediate objective:

> For the first proof-of-concept, the source-selection hard gates are only:
> 1. the news is investment-related; and
> 2. the source access costs $0.

The lab still obeys source terms and basic experimental validity, but production-scale source qualification is deferred.

Machine-readable contract:
- `experiments/LAB-001-market-loom/poc_redesign_plan_v3.json`

## What v3 removes from the POC hard gates

The POC no longer requires:

- exactly 100 issuers;
- 2018-2020 as a mandatory source-selection chronology;
- the 889-candidate broad pool;
- D-016 recurring multi-source qualification thresholds;
- D-017 broad alias-registry scalability;
- 24 distinct sources per issuer;
- production-commercial suitability as a source-selection gate;
- perfect original-publisher identity;
- historically complete translation/repost deduplication;
- a universal 15-minute clock for every possible source.

D-016 through D-028 remain valid audit evidence under the contracts that produced them. They are not deleted or rewritten.

## What remains mandatory

### Owner hard gate 1 — investment news

The experimental stream must be deterministically tied to investing, markets, securities, or publicly traded companies.

For the initial POC this is satisfied by using the existing hand-reviewed D-014 surface rules against a fixed ten-company pilot universe:

- INTC
- GILD
- GOOG
- BABA
- BA
- DIS
- T
- WMT
- FDX
- MU

Do not shrink this set to the seven issuers that passed D-018 after seeing old coverage. The ten-company set predates the broad failure and is reused unchanged.

### Owner hard gate 2 — free access

Mandatory source/API/license access for the POC must cost $0.

Paid plans, paid historical add-ons, paid APIs, payment-linked trials, promotional credits, and discretionary evaluation access are out.

### Lawful-use baseline

The lab must still obey the selected source's terms/license.

Commercial-production suitability is no longer a POC hard gate. The POC is not permission to use a source in a way its terms prohibit.

## Initial POC source — GDELT

Do not resume open-ended source hunting.

Use the existing GDELT GKG observation stream as the initial POC source because prior evidence already established:

- $0 access;
- permitted use;
- a defensible provider observation clock;
- 15-minute observation cadence;
- usable publisher/source metadata;
- existing repo instrumentation and cache.

D-018 remains true: GDELT failed the old 100-issuer D-016/D-017 architecture.

That does not prevent a small POC because the owner has explicitly removed the 100-issuer production-like requirement from the first experiment.

## POC investment-news rule

A GDELT row is in the POC primary stream only when the existing hand-reviewed D-014 issuer surface rule matches one of the ten pilot public companies using PAGE_TITLE or decoded URL-path evidence.

This is intentionally narrow.

The POC does not need to prove that every investment story on the internet is captured. It only needs a reproducible investment-news stream suitable for comparing detection systems.

## Temporal design

Use the already-supported GDELT 15-minute observation timestamp as the causal availability clock.

No system may inspect future bins.

The exact chronological development/tuning/holdout split must be frozen in protocol v2 before S20.

## Feature redesign

Protocol v1.0's 12-feature schema is audit-only and must not silently control v2.

Protocol v2 should prefer a smaller causal feature vector, starting from signals such as:

- mentions in the recent 15 minutes;
- mentions in the recent 60 minutes;
- recent growth;
- acceleration;
- unique sources when reliably available;
- item/headline novelty when reliably available.

A feature that recreates a production-source qualification problem should be dropped rather than blocking the POC.

## Labels / ground truth

The preferred path remains free official SEC Form 8-K acceptance events for the ten pilot issuers because they are investment-relevant and provide an external event anchor.

The exact label contract, acquisition mechanics, and fallback must be frozen in protocol v2 before S20.

Market returns must not be used as future-looking detector inputs.

## What this POC is trying to answer

The question is now deliberately small:

> On a free, investment-related temporal news stream, can a fly/connectome, fly-inspired, or hybrid detector add a useful Cost-Time-Quality operating point versus strong classical code and an LLM baseline?

This POC is not trying to prove:

- 100-issuer coverage;
- production newsroom source readiness;
- complete publisher independence;
- perfect global duplicate handling;
- production licensing architecture.

Those questions are deferred until the POC shows enough value to justify the engineering cost.

## Anti-loop rule

Do not resume open-ended source discovery while GDELT remains technically usable for this POC.

If the GDELT POC later fails for a reason intrinsic to the simplified experiment, record that failure and make a new owner/design decision. Do not automatically return to unlimited source hunting.

## Exact next design step

Stay in S10.

Draft and freeze LAB-001 protocol v2 around:

1. the fixed ten-company POC universe;
2. GDELT 15-minute observation-time stream;
3. the existing D-014 surface relevance rule;
4. a simplified causal feature schema;
5. a free external label/ground-truth contract;
6. chronological dev/tuning/holdout separation;
7. Code, LLM, Fly, and Hybrid competitors;
8. Cost-Time-Quality metrics;
9. leakage/fairness rules;
10. numeric POC stop/continue criteria.

Only after protocol v2 is frozen may LAB-001 enter S20.
