# Lab Charter

## Business context

The target newsroom must scale toward roughly 2,000 investment-news articles per
day while maintaining very high editorial quality for traders.

A major operational risk is spending scarce writer/reasoner capacity on low-value
or duplicate work when discovery and writing are distributed across many agents.

## Research question

Where, if anywhere, can a fly connectome or fly-inspired neural mechanism replace
or complement deterministic code as a cheap fast **attention / state / novelty
controller** without unacceptable quality loss?

FlyBrain is not assumed to understand raw language or to beat Code. A negative
result is valid.

## Active D-070 research arenas

### Arena A — Fly Characterization

Test Code vs Fly on operating regimes that plausibly depend on temporal state and
attention rather than symbolic language reasoning:

- weak-signal accumulation;
- fixed attention budgets;
- noise/duplicate/missing-event robustness;
- unseen stimulus combinations;
- habituation and re-novelty;
- bounded memory / long streams;
- Code/Fly complementarity;
- latency and throughput under the same task.

### Arena B — Dedup / Novelty

Test whether Fly-like familiarity/novelty dynamics can help answer the newsroom
decision:

> Is this incoming story familiar enough to suppress, or does it contain material
> new information that deserves UPDATE / NEW_STORY attention?

The arena must distinguish False Suppress from duplicate leakage and must not reduce
the problem to headline string similarity.

## Competitors during D-070

- strong bounded **Classical Code** baseline;
- **Fly / Connectome** controller;
- deterministic **Code+Fly** combination for complementarity analysis.

**Luna is paused and is not a contestant in D-070.** Later LLM/hybrid tests require
a new owner decision.

The Code baseline is not a moving target: after the declared development/calibration
cycle it is frozen for the paired evaluation. A materially stronger later Code
becomes a new version and requires a fresh paired run.

## Lab principles

1. Measure Cost, Time, and Quality together.
2. Give Fly a fair task aligned with temporal attention/state behavior before
   harder semantic tasks.
3. Always include a strong classical-code baseline.
4. Do not make the benchmark easier merely to produce a Fly win.
5. Equivalent permitted inputs, ordering, and budgets must be frozen before a
   paired run.
6. Do not use future market movement, future events, hidden labels, or post-event
   evidence as contestant input.
7. Preserve reproducibility: fixed datasets/generators, frozen parameters,
   logged seeds/configs, immutable outputs.
8. Separate development/calibration from locked evaluation.
9. A negative result is useful if it shows simpler Code is sufficient.
10. Historical observations motivate hypotheses but do not become benchmark claims
    without an equivalent frozen protocol.

## EventGraph boundary

The D-063–D-069 Raw EventGraph/AtomicFact angle route is paused historical work.
It may supply historical evidence or carefully frozen sensory facts, but D-070
contestants must not receive EventGraph-generated candidate relations as answers.

The characterization phase begins from a common minimal structured sensory stream.
This isolates the controller question from raw-language understanding.

## State discipline

D-070 is back in **S10 — LAB_READY** for protocol design.

No benchmark implementation/claim is authorized until the active arena freezes:
- input/schema;
- contestant definitions;
- labels/reference outcomes;
- budgets;
- dev/evaluation split;
- metrics and numeric go/no-go interpretation.

The old >=687 usable-angle target remains an unresolved business target of the
paused angle route, not a D-070 qualification metric.
