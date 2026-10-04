# Fly Characterization Plan v1

Decision: **D-070**
Historical design state at D-070: **S10 — LAB_READY / protocol design only**
Competitors in this phase: **Classical Code vs Fly**. Luna is paused.

Current scope at D-073: A5 Habituation/Re-novelty is the **sole active experiment,
canonical S20 — EXPERIMENT_LOCKED**, under the
[exact A5 Protocol V1 freeze](manifests/a5-protocol-v1-freeze.json).
This broad D-070 plan is background/history, not a second active state or authority
to implement other hypotheses. Other arenas remain backlog; frozen A5 choices
are unchanged. No implementation occurs in the D-073 freeze session.

## 1. Why this plan exists

The D-063–D-069 angle-generation route improved the deterministic Python/EventGraph
stack and produced two carefully qualified narrow fact scopes, but it did not answer
the more basic research question: **what operating regime, if any, gives Fly a
measurable advantage or complementary value over strong deterministic code?**

D-070 freezes further angle-pipeline expansion while this characterization work is
designed. This is not a claim that Code or Fly has won. The old angle artifacts,
qualified Workforce/Product bundles, and D-064 replay remain evidence/history.

## 2. Research question

> Under equal structured sensory input and equal resource budgets, where does a
> Fly/connectome controller outperform, degrade more gracefully than, or add
> useful non-overlapping detections to a bounded classical-code controller?

The goal is **characterization**, not making Fly win.

## 3. What is frozen / paused

- The active angle-production Code/EventGraph route is frozen at the D-069
  checkpoint for research comparison purposes.
- No third AtomicFact scope, mechanism layer, structural drop-one, or 686 full
  angle replay is active under D-070.
- Workforce/Product qualified bundles stay immutable historical assets.
- The >=687 usable-angle target remains a business target of the paused angle
  route; it is **not** a characterization metric.
- Luna is not a contestant and is not invoked in either D-070 arena unless the
  owner explicitly authorizes it later.
- A Code baseline may be built for each characterization protocol, but it gets
  one declared development/calibration cycle and is then frozen. Do not keep
  improving Code after seeing Fly evaluation results. A stronger later Code is a
  new baseline version and requires a fresh paired run.

## 4. Common sensory contract

The contestants must not receive EventGraph-generated candidate relations.

They receive the same online stream of minimal structured observations,
provisionally called `SensoryEventV1`, containing only fields required by the
specific experiment, for example:

- observation timestamp / sequence index;
- actor/entity token or stable synthetic entity id;
- event/stimulus type;
- object/category token where the protocol needs it;
- direction/magnitude only when explicitly part of the frozen stimulus;
- source id / source class;
- optional novelty/repetition markers if those are raw observable inputs.

The final schema must be frozen before benchmark execution. Raw text understanding
is not what this characterization phase is testing. Synthetic/frozen structured
streams are allowed when they isolate the hypothesis better.

Both systems process observations **online** in the same order. No future events,
future labels, post-event market outcomes, teacher questions, or matrix answers may
enter contestant input.

## 5. Hypotheses to test

All are **UNTESTED under a clean paired characterization protocol** at D-070.

| ID | Hypothesis |
|---|---|
| H1 | Weak signals arriving over time can accumulate in Fly state and trigger useful detection without enumerating every explicit if/then combination. |
| H2 | Under a fixed attention budget, Fly selects useful observations/signals at least as well as Code or contributes useful selections Code misses. |
| H3 | Fly quality degrades more gracefully under duplicate bursts, irrelevant noise, missing observations, and out-of-order updates. |
| H4 | Fly can respond usefully to unseen combinations of already-known stimulus components without adding combination-specific rules. |
| H5 | Fly exhibits useful habituation: repeated familiar stimuli are suppressed while a materially changed stimulus restores attention. |
| H6 | Under bounded memory/state, Fly retains useful temporal signal with a favorable quality/latency/memory tradeoff. |
| H7 | Code and Fly are complementary: the union captures useful signals that either system alone misses at acceptable extra cost. |
| H8 | Local Fly execution has a useful latency/throughput operating point relative to Code under the same task. Historical timing observations are not a formal proof of this hypothesis. |

The prior owner hypothesis "Fly is slower than Code but faster than Luna" is
preserved as a historical expectation, not a benchmark conclusion. Luna is not
rerun in D-070.

## 6. Characterization arenas

### A1 — Weak-signal temporal accumulation

Construct streams where each isolated stimulus is below the useful-signal
threshold, but a temporally distributed combination constitutes the frozen target.

Measure detection latency, miss rate, false alarms, and state usage.

### A2 — Fixed attention budget

Give both contestants many observations but a fixed number of ROUTE/inspect slots.
The evaluator scores which frozen useful signals were selected.

Measure useful recall/precision at the same budget and time-to-route.

### A3 — Noise robustness curve

Take the same underlying target streams and progressively add duplicate bursts,
irrelevant entities, dropped observations, source bursts, and reordering.

Measure how quality changes as noise increases, not only a single endpoint score.

### A4 — Unseen combinations

Development exposes component patterns but withholds selected combinations.
Evaluation introduces those combinations without changing contestant rules.

Measure useful detection, false alarms, and whether Code required a new explicit
combination rule.

### A5 — Habituation and re-novelty

Repeat a known stimulus enough to create a stable familiar pattern, then inject
a materially changed component.

Measure duplicate suppression, recovery of attention to the changed stimulus,
latency, and false reactivation.

### A6 — Bounded memory / long stream

Run the same task with explicit state/memory ceilings and increasing stream length.

Measure peak state, throughput, missed useful signals, and stale-memory errors.

### A7 — Complementarity

Compare:
- Code only;
- Fly only;
- deterministic Code+Fly union/disagreement policy.

Measure overlap, Code-only correct cases, Fly-only correct cases, union quality,
and added compute. No Luna arbitration in this phase.

## 7. Metrics

Every run reports at least:

- useful-signal recall and precision for the frozen task;
- false alarms and misses;
- detection/route latency;
- CPU wall time and throughput;
- peak memory/state size;
- budget utilization;
- degradation under noise where applicable;
- Code/Fly overlap and unique-correct contributions;
- deterministic reproducibility information.

Do not collapse these into one winner score unless a scoring rule was frozen
before evaluation. Prefer a Cost–Time–Quality / Pareto view.

## 8. Fairness and anti-overfitting rules

- Same permitted sensory stream and ordering for Code and Fly.
- Same explicit attention/memory budgets where the experiment uses them.
- Separate development/calibration data from locked evaluation data.
- Freeze Code rules/thresholds before Fly evaluation and freeze Fly
  encoder/circuit parameters before the paired run.
- A material rule/schema change creates a new protocol/baseline version.
- Do not tune either contestant on evaluation failures.
- Do not add company/headline/record exceptions.
- Keep measured facts separate from interpretations.

## 9. Continue / stop interpretation

Fly is interesting if it creates a **non-dominated** operating point or useful
complementarity: for example better weak-signal recall at the same false-alarm and
budget level, slower degradation under noise, materially lower state cost at
similar quality, or correct detections Code systematically misses.

If bounded strong Code matches or dominates Fly on quality, latency, and resource
use in the regimes that should favor Fly, record that negative result and stop
forcing the connectome into that job.

## 10. S10 exit work for this arena

Before implementation/benchmark claims, freeze:

1. exact `SensoryEventV1` schema per arena;
2. Code and Fly contestant definitions;
3. development vs locked evaluation generators/data;
4. budget definitions;
5. labels/reference outcomes;
6. numeric metrics and go/no-go interpretation;
7. seeds/configs and artifact naming.

D-070 authorizes protocol design only. No benchmark result is claimed here.
