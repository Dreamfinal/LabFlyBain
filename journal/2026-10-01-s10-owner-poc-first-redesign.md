# 2026-10-01 - S10 owner POC-first redesign

## Intent

Apply the owner's explicit material redesign before inspecting any new source evidence.

The owner clarified that LAB-001 is a first proof-of-concept, not a production-data qualification exercise. The POC source-selection hard gates are reduced to:

1. the news stream is investment-related; and
2. mandatory source/API/license access costs $0.

The purpose is to get to the actual FlyBrain experiment without repeating an open-ended search for a production-perfect news architecture.

## New frozen artifacts

- `experiments/LAB-001-market-loom/poc_redesign_plan_v3.json`
- `experiments/LAB-001-market-loom/S10_POC_REDESIGN_V3.md`

v3 SHA-256:
- `c48120b18c311401233ff5f0c7be429a4c79d3e40fe45d77fab65748c0bfe922`

## Decision boundary

D-029 supersedes D-021 only for future LAB-001 POC source selection and qualification.

It does not delete or rewrite prior evidence.

D-012 through D-028 remain valid statements about the earlier production-like architecture and source-screen contracts.

In particular:

- D-018 remains valid that the direct GDELT + D-016 + D-017 path cannot support the old intended 100-issuer universe.
- D-028 remains valid that the 26-edition Wikinews federation cannot support the old historical source-independence/dedup contract.
- Those failures no longer block a small POC because the owner changed the question before any new v3 evidence was inspected.

## Owner hard gates

### 1. Investment-related news

The POC stream must be tied deterministically to investing, markets, securities, or publicly traded companies.

For the initial POC, freeze a small ten-company universe already present before the broad GDELT failure:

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

A GDELT row is POC investment news when the existing hand-reviewed D-014 PAGE_TITLE or decoded-URL surface rule matches one of these ten public companies.

Do not:
- switch to the seven D-018 qualifiers;
- add aliases after seeing new POC outcomes;
- use raw ticker substring matching.

### 2. Free source access

All source/API/license access required by the POC must cost $0.

No:
- paid API;
- paid historical add-on;
- subscription;
- payment-linked trial;
- promotional credit;
- discretionary vendor evaluation entitlement.

Normal local compute/storage/internet are not source-access fees.

## Lawful-use baseline

The lab still obeys source terms.

The owner removed production-commercial suitability as a POC hard gate, not the obligation to use data lawfully.

Production licensing will be revisited only if the POC produces enough evidence to justify production engineering.

## Why GDELT is selected

Do not resume open-ended source discovery.

Prior evidence already established that GDELT:

- is available at $0;
- permits the relevant use;
- has a defensible 15-minute provider observation clock;
- exposes source metadata;
- already has repo instrumentation/cache;
- provides public-company news under the existing D-014 surface matcher.

The old GDELT failure was a scale/qualification failure against the 100-issuer D-016/D-017 contract.

That is no longer the POC question.

## POC experiment direction

The initial POC source is:
- GDELT GKG observation stream.

Causal clock:
- 15-minute GDELT observation timestamp.

POC universe:
- the fixed ten pre-broad pilot issuers.

Investment-news filter:
- existing hand-reviewed D-014 surface matcher only.

The POC should use a smaller causal feature vector rather than preserve protocol v1.0's full 12-feature schema just because it already exists.

Candidate feature directions:
- mentions in 15 minutes;
- mentions in 60 minutes;
- recent growth;
- acceleration;
- unique sources when reliable;
- novelty when reliable.

The exact schema is not frozen by D-029. It belongs in protocol v2.

## Ground truth direction

Preferred external anchor:
- free official SEC Form 8-K acceptance events for the ten pilot issuers.

The exact label contract and acquisition mechanics must be frozen in protocol v2.

If SEC operational acquisition cannot be used lawfully/reproducibly, any fallback must be declared before benchmark execution rather than selected after performance is seen.

## Scientific rules that remain

Simplifying the source gate does not permit a sloppy experiment.

Protocol v2 must still freeze before S20:

- causal input semantics;
- chronological development/tuning/holdout separation;
- target labels;
- competitor definitions;
- Cost-Time-Quality metrics;
- no-future-data leakage rules;
- equivalent permitted inputs;
- numeric stop/continue criteria.

No benchmark, training, tuning, or final performance computation is authorized yet.

## Anti-loop rule

Do not restart an unlimited source search while GDELT remains technically usable for this POC.

The next work is protocol design, not source discovery.

If the simplified GDELT POC later fails for a reason intrinsic to the POC, record that failure and return to an explicit owner/design decision rather than silently reopening an unbounded source hunt.

## Exact next action

Stay in S10.

Draft LAB-001 protocol v2 using:

1. GDELT 15-minute observation-time stream;
2. the fixed ten-company POC universe;
3. existing D-014 surface matching as the investment-news rule;
4. a simplified causal feature schema;
5. a free external ground-truth contract;
6. chronological dev/tuning/holdout separation;
7. strong Code, LLM, Fly, and Hybrid comparators;
8. Cost-Time-Quality metrics;
9. fairness/leakage rules;
10. numeric POC continuation/kill criteria.

Freeze protocol v2 before entering S20.
