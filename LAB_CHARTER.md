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

## Active scope after D-093

**Current D-136 amendment (2026-10-14):** LAB-002 remains the sole active
experiment at **S20 / EXPERIMENT_LOCKED**, but the corrected D135 evidence has
now received a fresh independent **S20 EXIT ACCEPTANCE**. D136 reran Gate 1 on
both the canonical tree and a clean detached D135 worktree with no DEV corpus,
reran 130/130 inherited regressions, regenerated/verified the 448-episode /
114,688-row DEVELOPMENT corpus, and independently checked frozen
mask-position-to-tick semantics plus schema/provenance without importing the
generator or earlier checker.

D136 records no technical S20 blocker. It also records two non-blocking
findings: isolated candidate source work occurred before D134 owner authority,
which is a lifecycle/process deviation that must not be repeated; and one
historical raw-news test is stale because it asserts D-049 in current state.
Neither finding invalidates the corrected D135 DEVELOPMENT evidence.

No Code/Fly implementation, tuning, locked LAB-002 generation, scientific
benchmark, real social data or FlyWire work is authorized. **S30 remains
closed until a separate owner decision explicitly accepts D136 and authorizes
S20 -> S30.** A5 remains S99 archived.

The sole active canonical experiment is **LAB-002 — Social News Radar**
at **S20 — EXPERIMENT_LOCKED**. Protocol V1 remains frozen; no scientific
Code/Fly winner result or real-news performance claim exists.

The business role is pre-reasoning attention allocation for social/community
activity:

> watch a large social stream cheaply, notice which topics deserve expensive
> investigation now, and route only that shortlist to LLM/editorial AI.

North Star:

> **Minimize downstream LLM workload while preserving story recall.**

Fly is not assumed to understand raw language, verify facts, explain causality or
write articles. The intended path is cheap shared normalization/clustering →
shared numeric topic signals → Code/Fly/(optional frozen hybrid) radar → LLM/editor.

LAB-002 carries forward the owner's experimental source constraint: acquisition
and reproduction needed by the experiment must cost **$0**. Paid plans, trials,
credits, historical add-ons and sales-evaluation access do not qualify.

S10 must freeze the source, causal collection semantics, cheap topic/cluster
construction, shared signal schema, contestants, blind reference labels,
dev/locked split, Story Recall vs LLM Workload metrics and numeric stop criteria
before S20.

A5 Habituation/Re-novelty completed its frozen lifecycle through D-092 and is
archived at S99 by D-093. A5 showed valid habituation/recovery dynamics but no
declared Fly quality/cost advantage. It must not be retuned. Its useful mechanism
evidence may motivate LAB-002 design, but A5 metrics, thresholds, F01-F13 arena
and 4/64 scheduler do not transfer automatically.

Read:
- [LAB-002 S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md)
- [D-093 journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)
- [D-092 A5 result](journal/2026-10-06-d092-s80-locked-analysis.md)

### Historical Arena A — Fly Characterization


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

### Historical Arena B — Dedup / Novelty

Status: **planned/deferred + unfrozen**, with no active canonical state. Returning
to Dedup requires an owner decision and new S10 protocol work; it is not active
S10 alongside A5 S20. The following is planning background only.

Test whether Fly-like familiarity/novelty dynamics can help answer the newsroom
decision:

> Is this incoming story familiar enough to suppress, or does it contain material
> new information that deserves UPDATE / NEW_STORY attention?

The arena must distinguish False Suppress from duplicate leakage and must not reduce
the problem to headline string similarity.

## Historical competitors during D-070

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
blocker; D-083 made that non-blocking treatment the explicit owner business
priority; D-084 completed the dev-only shared harness; D-085 independently
found a Final3 clean-start ordering blocker; D-087 completed the lean corrective
replacement; and D-088 independently passed S60 exit. D-091 completed
D-090's one authorized fresh whole-stage restart under unchanged A5 Protocol V1;
the sealed run is complete, structural verification and conformance passed 54/54.
D-092 completes the frozen S80 analysis and advances the canonical state to
**S90 — DECISION** with no declared Fly quality or cost advantage.

The A5 protocol freeze locks the following, without rewriting D-072 content:
- input/schema;
- contestant definitions;
- labels/reference outcomes;
- budgets;
- dev/evaluation split;
- metrics and numeric go/no-go interpretation.

S60 authorizes dev-only conformance/fair-input/measurement harness after D-080
accepted D-079. D-083 removes timer resolution from the stop-work path while
preserving the frozen INCONCLUSIVE rule and `process_time_ns` method. D-084
records the shared input/guard/scheduler/logging/replay/resource/timing-order
harness completion. Code/Fly source/config/theta are immutable; no recalibration
or selection repeat. Luna remains paused; no locked Code/Fly outcomes before S70.
Keep all later gates and make no comparative claim from S50 freeze.
Any substantive contradiction/change requires documented versioned protocol work;
do not repair it through silent algorithm, recipe, threshold, budget or metric changes.

The old >=687 usable-angle target remains an unresolved business target of the
paused angle route, not a D-070 qualification metric.


## D-084 shared-harness completion boundary

D-084 closes the dev-only shared Code/Fly harness under unchanged A5 Protocol V1.
The run covers 336 dev streams, five fresh repetitions, two frozen controllers,
and 3,360 fresh controller processes. It counts 688,128 quality rows once and
separately records 3,440,640 warm-up-discarded rows and 3,440,640
quality-verification rows. It includes 240 F11 regular/jitter checks and 169,370
UNKNOWN-suffix no-update rows across five repetitions. Cached verification reports 688,128
frozen-replay rows with zero mismatches and 3,440,640 quality rows with exact
bytes; all six accepted Code/Fly score, state, and quality hashes are unchanged.

Strict current-host attestation preceded launch. Isolation evidence is actual
AppContainer `ACCESS_DENIED`; original protected files were not modified. The
first partial stage stopped after 193 processes. Final2 stopped after 802 when
PowerShell interrupted the outer runtime. Completed child directories had been
revoked; a separate audited cleanup removed the remaining final2-owned SID
grants and exact temporary profile. The native ACL audit covered 16,761 paths
and passed: remaining owned-SID grants 0, `profile_deleted=true`,
`original_paths_modified=false`, and `icacls` return 0. Smoke3 passed ten
processes; partial and smoke runs are excluded from final counts.

Raw `process_time_ns` remains the timing method. Qualified values are null,
timing/cost is INCONCLUSIVE, and no speed or cost advantage is claimed.
Structural numeric memory is separate from aggregate RSS, which includes common
runtime, parser, guard, and logger memory. Protocol V1 and the Code/Fly source,
parameters, calibration history, and search pool remain frozen. No tuning,
recalibration, locked run, S70 work, or winner claim is opened.

D-085 supersedes the pending-review disposition above: independent review found
that Final3 began before the documented Final2 SID/profile cleanup. Final3 is
therefore not accepted as the certifying S60 run. Canonical state remains
S60 — BENCHMARK_READY and S70 remains closed.


## D-085 independent S60 exit boundary

D-085 independently reviews D-084 without opening locked data or executing an
S70 controller. Fresh CPython 3.14.4 conformance passes 54/54 and frozen
Protocol/Code/Fly pins remain unchanged.

The S60 exit nevertheless fails. Raw artifact/process times show Final3 first
launch at 10:22:52 +07:00, but the Final2 SID/profile cleanup script was created
at 10:48:19 and its revoke log/receipt around 10:48:52–10:48:54, after at least
1,263 Final3 launches. The cleanup script itself requires the stale Final2
profile mapping to exist before deleting it. Current after-the-fact ACL/profile
state is clean, but Final3 did not begin from the required demonstrably clean
post-cleanup isolation state.

Keep exact A5 Protocol V1, D-077 Code, D-079 Fly, dataset, labels, thresholds,
budgets, metrics and `process_time_ns` unchanged. Run a new dev-only S60 final
stage only after a pinned pre-launch ACL/profile audit proves the stale Final2
state absent. Then rerun full verification and request a new independent S60
exit review. S70 remains closed and no Code/Fly winner exists.


## D-087 / D-088 S60 closure boundary

D-087 performs the lean corrective replacement required by D-086 without changing
A5 Protocol V1, the frozen contestants, dataset, labels, thresholds, metrics,
budgets, timer method, or D-084 harness sources. Its pinned clean-start proof
precedes controller process 1, the unchanged dev harness completes 3,360 fresh
processes, the full verifier passes, and conformance is 54/54.

D-088 independently reconstructs the clean-start chronology from raw external
receipt/pin/preflight/launch evidence, reruns the full verifier and full 54-test
conformance suite, and confirms frozen/locked-boundary integrity. All three D-086
review questions pass.

Therefore D-088 approves **S60 -> S70 — RUNNING**. D-087 is the accepted
certifying S60 replacement; D-084 Final3 remains rejected historical mechanics
evidence. **S70 locked execution has NOT yet begun.** No locked outcome or winner
exists at this transition, and fine CPU timing/cost remains INCONCLUSIVE.


## D-092 S80 result boundary

D-092 is the first locked comparative analysis of A5 Protocol V1. It uses only
the complete D-091 S70 stage and frozen D-076 evaluator labels; D-089 aborted
scientific outputs remain excluded.

The selected Fly mechanism demonstrates real habituation and long-gap recovery,
and both contestants meet the frozen usable-safety thresholds. However Fly does
not pass a declared advantage gate. Stable false-request rate is already zero
for both contestants, material onset recall is 1.0 for both, and Fly has lower
deadline delivery because its higher transient request volume saturates the
shared 4/64 scheduler in F10. Formal CPU cost remains INCONCLUSIVE.

Canonical state is **S90 — DECISION**. A5 must not be retuned after this locked
result. Any use of the descriptive Fly wall-time/memory signal requires a new
hypothesis/protocol rather than reinterpretation of A5.


## D-093 active Social News Radar boundary

D-093 archives A5 at S99 without retuning and opens LAB-002 Social News Radar at
S10 as the sole active experiment.

LAB-002 treats Fly as a cheap temporal attention controller over shared numeric
topic signals. It does not ask Fly to understand prose, verify facts or write
news. The primary business result is Story Recall versus downstream LLM workload.

The $0 reproducible-source rule remains binding. The radar front end must stay
cheap; expensive semantic embeddings/LLMs may not be hidden inside preprocessing
and then credited as Fly/Code savings.

LAB-002 remains unfrozen until S10 explicitly binds source, clustering, signal
schema, contestants, hidden reference process, splits, metrics and numeric
go/no-go criteria.
