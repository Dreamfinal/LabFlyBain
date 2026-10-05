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

## D-083 active scope and D-070 planning background

**A5 Habituation/Re-novelty is the sole active experiment/protocol** at canonical
**S60 — BENCHMARK_READY** after D-079 froze reproducible Fly on dev only; D-076
independent S30 label/split validation remains intact,
with exact content pinned by the
[A5 Protocol V1 freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json).
Only A5-Fly-AL2020-PN24-V1 versus A5-Code-Adaptive24-V1 is in frozen V1;
A5-Engineered is not a contestant and LPLC2 v3.1 is not main A5-Fly. Other
characterization hypotheses below are backlog. No reference/fusion contestant is
silently added. Protocol freeze alone establishes neither a benchmark result nor local reproduction;
there is no comparative advantage claim. D-077 Code selected replay reproduction
is proven on dev only and D-078 independently accepts that freeze. D-079 PN24
selected dev replay reproduction is proven and D-080 independently accepts that
freeze. D-082 independently confirms D-081's synthetic process-clock evidence:
15.625ms effective accounting prevents fine 10ms p99/narrow attribution on this
host. Frozen Section 9 already calls resolution-limited timing INCONCLUSIVE.
D-083 records the owner's explicit business priority that this timer limitation
must not stop the experiment; seconds-class full wall time remains operationally
interesting. This does not relax the frozen scientific claim gates. Both baselines
stay frozen; S60 remains blocked because the final shared fair-input/conformance/
measurement harness is incomplete, and locked controller outcomes stay closed
until an S60 exit passes.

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

Status: **planned/deferred + unfrozen**, with no active canonical state. Returning
to Dedup requires an owner decision and new S10 protocol work; it is not active
S10 alongside A5 S20. The following is planning background only.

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

D-073 froze A5 Protocol V1 and advanced A5 to S20. D-074 built/sealed the
reproducible data path; D-075 independently passed the S20 exit review; D-076
independently passed S30; D-077 froze the reproducible dev-only Code baseline and
advanced to S50; D-078 independently accepted D-077; D-079 froze reproducible
Fly and advanced to S60; D-080 independently accepted D-079; D-082 independently
validated D-081's timer diagnosis and rejected it as a standalone execution
blocker; D-083 makes that non-blocking treatment the explicit owner business
priority. The sole canonical state remains **S60 — BENCHMARK_READY** because the
shared harness is incomplete.

The A5 protocol freeze locks the following, without rewriting D-072 content:
- input/schema;
- contestant definitions;
- labels/reference outcomes;
- budgets;
- dev/evaluation split;
- metrics and numeric go/no-go interpretation.

S60 authorizes dev-only conformance/fair-input/measurement harness after D-080
accepted D-079. D-083 explicitly removes timer resolution from the stop-work path
while preserving the frozen INCONCLUSIVE rule and `process_time_ns` method. The
shared S60 input/guard/scheduler/logging/replay/resource/timing-order harness is
still incomplete. Code/Fly source/config/theta are immutable; no recalibration or
selection repeat. Luna remains paused; no locked Code/Fly outcomes before S70.
Keep all later gates and make no comparative claim from S50 freeze.
Any substantive contradiction/change requires documented versioned protocol work;
do not repair it through silent algorithm, recipe, threshold, budget or metric changes.

The old >=687 usable-angle target remains an unresolved business target of the
paused angle route, not a D-070 qualification metric.
