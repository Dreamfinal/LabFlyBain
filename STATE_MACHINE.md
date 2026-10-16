# State Machine

The lab lifecycle is sequential. `current_state.md` stores the single active state.

| State | Name | Allowed work | Exit gate |
|---|---|---|---|
| S00 | UNINITIALIZED | repository creation only | lab skeleton exists |
| S10 | LAB_READY | refine protocol, research dependencies, inventory data; no benchmark claims | hypothesis, competitors, metrics, dataset plan, and stop criteria frozen |
| S20 | EXPERIMENT_LOCKED | implement harness and acquisition only | reproducible dataset/schema available |
| S30 | DATA_READY | validate labels/splits; no tuning on holdout | data quality checks pass |
| S40 | BASELINES_READY | implement/tune classical code and LLM baseline on development split | baselines reproducible and frozen |
| S50 | FLY_READY | implement fly encoder/circuit and freeze parameters | fly path reproducible and frozen |
| S60 | BENCHMARK_READY | dry-run measurement harness only | all systems consume equivalent permitted inputs |
| S70 | RUNNING | execute frozen benchmark | complete raw results + run manifests |
| S80 | ANALYZING | calculate Cost/Time/Quality; no retuning | analysis reproducible |
| S90 | DECISION | decide continue / redesign / stop | decision + evidence recorded |
| S99 | ARCHIVED | preservation only | terminal |

## Transition rules

- Never tune any system on the final holdout set.
- Any material protocol change after S20 requires returning to S10/S20 and documenting why.
- Any material feature/schema change after S40 invalidates comparable frozen baseline results.
- A failed prerequisite blocks transition; record it in `current_state.md`.
- Results must distinguish measured facts from interpretation.

## LAB-001 D-073 sole-active A5 scope

D-073 supersedes D-070's combined characterization/dedup S10 gate. Owner/GPT
approved the exact D-072 content as A5 Protocol V1; canonical state transitions
S10 -> S20 for **A5 Habituation/Re-novelty only**, the sole active experiment.
The [freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
pins unchanged content; hypotheses, competitors, dataset plan, metrics, budgets
and stop criteria meet the S10 protocol-freeze exit gate.

There is exactly one active canonical state. Dedup/Novelty B is planned/deferred
and unfrozen, with no simultaneous active S10. Reopening it requires owner
selection and new protocol work from S10 under the canonical lifecycle. Other
characterization arenas remain backlog, not active S20 scopes.

D-073 itself is documentation/state only: no implementation in the freeze session.
Next S20 acquisition/generator/schema/harness work starts in a new Codex session,
according to frozen choices. S20 does not authorize Code/Fly contestant implementation,
calibration or benchmark execution. Preserve remaining sequential state gates.
Freeze is not a benchmark result, local reproduction proof or advantage claim.

Binding pauses and fairness retained from D-070:
- Luna is not a contestant;
- the D-063–D-069 angle route is paused;
- Code and Fly must consume equivalent permitted online sensory input;
- a Code baseline is frozen before the paired evaluation rather than continually
  improved after observing Fly results.
- A5-Engineered is not a contestant; LPLC2 v3.1 is not main A5-Fly and no reference
  or fusion contestant is added to frozen V1.
- Generic S40 LLM wording does not require Luna in this A5 protocol; its approved
  pair is Code-Adaptive24 vs Fly-AL2020-PN24 only.

Structural stop rule: if strong bounded Code matches or dominates Fly on Cost,
Time, Quality and resource use in the regimes selected as Fly's best-fit tasks,
stop forcing Fly into that role. Continue only for a non-dominated point or useful
Code+Fly complementarity.


## LAB-001 D-075 S20 exit review and S30 transition

D-075 independently revalidated D-074 against the exact frozen A5 Protocol V1:
protocol/runtime/source pins, sealed split registry, exact recipe/normalization,
contestant/evaluator boundary, whole-file regeneration and allowed-prefix target
consistency all pass. The S20 exit gate, **reproducible dataset/schema available**,
is satisfied. Canonical A5 state is therefore **S30 — DATA_READY**.

S30 is limited to data quality and integrity work: final evaluator-label
adjudication, 128-known-OBS stable-context eligibility, materiality/raw-loss
accounting, UNKNOWN history, family/gap/twin weighting, minimum evidence and
dev/locked split integrity. No Code/Fly implementation, threshold selection,
calibration, controller execution or locked outcomes are authorized in S30.

The sealed bundle's dev-only Python accessor is not an OS/process sandbox.
Locked-data process isolation must be proven before calibration/runtime use; this
later gate does not invalidate the completed S20 reproducibility/schema exit.
Any contradiction with frozen V1 blocks progression and requires documented
versioned protocol work rather than a silent repair.


## LAB-001 D-076 S30 exit review and S40 transition

D-076 independently validated final A5 Protocol V1 evaluator labels and split
semantics on both sealed D-074 builds. The S30 validator derives materiality from
stationary regime prototypes, applies the 128-consecutive-known-OBS stable-context
rule, preserves known-gap reappearance and UNKNOWN-history semantics, audits
representation loss/ambiguity, and verifies all family/gap/twin weighting and
minimum-evidence requirements.

Both builds produce byte-identical final label overlays and validation reports.
All seven main material families exceed the >=32 locked-onset minimum; all twelve
stable families exceed the >=512 eligible locked-tick minimum; F09 has 16 locked
regular runs in each declared gap stratum. F05/F13 remain zero-material
representation tests; F13 has zero controller denominator. No identical allowed
stream has conflicting controller labels.

The S30 exit gate, **data quality checks pass**, is satisfied. Canonical A5 state
is therefore **S40 — BASELINES_READY**.

For frozen A5 V1, S40 authorizes A5-Code-Adaptive24-V1 only. Luna remains paused
despite the generic S40 table wording. Calibration must run on dev only inside a
boundary that exposes sealed dev contestant bytes and pinned dev labels while
making D-074 locked data and D-076 locked audit labels inaccessible. No Fly
implementation before S50 and no locked controller outcome before S70.


## LAB-001 D-077 S40 exit and S50 transition

One isolated dev-only A5-Code-Adaptive24-V1 cycle covers all32 frozen tuples and
336 streams. Exact selection, qualified baseline, source/config/runtime/input
pins, two selected score/state/quality replays, numeric and measured resource
acceptance satisfy **Code baseline reproducible and frozen**. Canonical sole A5
state transitions **S40 -> S50 — FLY_READY**. Read the D-077 checkpoint/journal.

Fly was not implemented in the S40-only session. Exact next action is independent
Rex/GPT D-077 review before a separate S50 Fly implementation session. Code remains
immutable; no new calibration/selection, no locked controller outcomes before
S70, no Luna/extra contestant/Dedup/angle route. S50/S60/S70 sequential gates remain.
Local quantized S40 timings do not replace locked resource/measurement gates.


## LAB-001 D-078 independent D-077 review

Rex/GPT independently reviewed D-077 from remote/local commit
`1fb9d81e273a133b555aae512edb999171e2d028`. Frozen protocol/S20/S30 bytes are
unchanged; all D-077 evidence/source pins match. Fresh 14/14 conformance tests,
independent re-ranking of all 3,824 threshold candidates, post-freeze threshold
pool/scheduler verification and a new selected AppContainer replay all reproduce
the frozen config21/theta/state/quality evidence with zero numeric violations.

The new replay again proves zero-capability AppContainer execution, no inherited
handles, one-process/single-core confinement and native ACCESS_DENIED=5 on all 27
forbidden locked/evaluator/label/repository probes. Windows process CPU timing
remains quantized, so no speed/comparative claim is accepted here; S60/S70 retain
measurement-validity/resource duties.

**D-077 S40 exit remains accepted. State stays S50 — FLY_READY.** D-078 performs
no new transition. Exact next work is a separate S50 implementation/freeze of
A5-Fly-AL2020-PN24-V1 on dev only. D-077 Code is immutable; no Code recalibration
or selection, no locked controller outcomes before S70, and all paused scopes
remain paused.


## LAB-001 D-079 S50 exit and S60 transition

Exact PN24 Fly with frozen .05/.01,KC OFF completes one isolated dev threshold
cycle and freezes qualified selection/source/runtime/pins. Two fresh selected
state/score/quality replays,full semantic diagnostics,all candidate causal
objectives,conformance/numeric/resources and SILENCE/UNKNOWN/jitter PASS.
**Fly path reproducible and frozen** satisfies S50 exit; canonical
**S50 -> S60 — BENCHMARK_READY**. Code D077/D078 remains completely immutable.

No S60 work or S70 locked execution in this S50 session. Rex/GPT independent
D079 review is next, before NEW S60 dev-only fair-input/conformance/measurement
work. No calibration repeat,Code/Fly repair,KC or extra contestant. Locked
outcomes stay closed until S70. No comparative win follows from passing S50.


## LAB-001 D-080 independent D-079 review

Rex/GPT independently reviewed D-079 from remote/local commit
`33fbd00b6f57d2f5cea7c3560f1968fda5660c9c`. Frozen protocol/S20/S30 and
the D-077/D-078 Code baseline are unchanged; every D-079 committed/source/protocol
pin and immutable Code pin matches. Fresh Fly-specific tests pass 13/13 and the
complete A5 suite passes 27/27.

Independent review rederives M=325,105, 110 threshold candidates, 26 qualified
candidates and the exact frozen Fly theta/objective. The post-freeze verifier
reconstructs every candidate objective with an independent full scheduler and
checks 688,128 replay diagnostic rows. A new selected AppContainer replay with a
new suffix is byte/state/quality-identical to D-079, has zero numeric violations,
and again proves 36/36 native ACCESS_DENIED=5 plus revoked metadata/raw-proof/
release-channel controls.

**D-079 S50 exit remains accepted. State stays S60 — BENCHMARK_READY.** D-080
performs no new transition and no S60 harness work. Both Code and Fly baselines
are immutable. Next work is a NEW S60 dev-only fair-input/conformance/measurement
harness session; no recalibration/selection and no locked controller outcomes
before S70. Windows process CPU timing remains quantized, so no speed/comparative
claim is accepted from S50 evidence.

## LAB-001 D-081 local S60 timer prerequisite blocker

Five fresh zero-capability/single-core synthetic diagnostic processes on the
complete D-079-pinned CPython3.14.4 runtime observe 15.625ms positive CPU steps
despite advertised100ns resolution. Sparse raw p99=0 does not qualify the frozen
10ms per-tick limit, and CPU deltas exceed enclosing wall intervals. This is a
measurement validity failure on this host, not a Code/Fly ceiling/quality failure.

**State remains S60 — BENCHMARK_READY; S60 -> S70 is BLOCKED.** No controller,
dataset or locked execution occurs in D-081. Final shared input/runtime/scheduler/
logging/controller replay/resource/timing-order conformance is incomplete and
unfrozen. Both accepted baseline freezes and exact Protocol V1 remain immutable.
Independent Rex/GPT D-081 review is next. Resolve the unchanged Section8 method
before finishing the dev-only harness; if unsupported, seek explicit versioned
S10 protocol/runtime handling instead of silently substituting a timer or retuning.

## LAB-001 D-082 independent D-081 review

Rex/GPT independently reviewed D-081 from remote/local commit
`f0cb639ca971a103ddbf31e9b9b87e02df246321`; startup was clean and
`main == origin/main`. The D-080 -> D-081 diff changes no frozen protocol,
dataset/labels, Code/Fly source/config/theta, metric, budget or gate. The exact
D-077 Code and D-079 Fly baselines remain immutable.

The committed timer evidence independently reconstructs 2,628,838 raw clock rows
and 170 native ACCESS_DENIED=5 probes; 7/7 rejection tests pass. A new D-082
synthetic-only recheck reconstructs 2,696,865 rows and 170 denials, and all five
fresh CPython3.14.4 processes again show a 15.625ms positive process-CPU step/GCD.
This validates D-081's environment-specific timer diagnosis, not a controller
failure or comparative result. Frozen Protocol Section9 explicitly classifies
resolution-limited timing and timer-limited denominators as INCONCLUSIVE, so D-082
rejects the timer finding as a standalone prohibition on S70 execution. The
frozen `process_time_ns` method remains unchanged; unresolved cost evidence may
not support a speed/cost advantage.

**S60 exit remains FAIL; state stays S60 — BENCHMARK_READY.** The actual blocker
is the unfinished shared runtime-input/decoder/guard/reset contract, paired byte
equivalence, common scheduler, deterministic logging, frozen-output shared-harness
replays, controller isolation, RSS/resource accounting and S70 warm-up/order/
five-repetition wiring, all NOT_RUN/NOT_FROZEN. No Code/Fly controller, dataset or
locked outcome is executed in D-082. Finish those dev-only S60 gates under the
unchanged protocol, retain the resolution caveat as INCONCLUSIVE, and perform
another independent S60 exit review before S70.

## LAB-001 D-083 owner business-priority S60 replan

Owner explicitly directs that millisecond timer resolution must not stop A5.
Exact Protocol V1 remains frozen: the 10ms p99/100ms maximum, `process_time_ns`
numerator, resource ceilings and all scientific gates are unchanged. When the
local CPU clock cannot resolve the declared statistic, retain raw evidence and
apply the protocol's existing **INCONCLUSIVE** disposition; never substitute a
new timer, batch work or infer a speed/cost advantage from unresolved timing.

The practical business lens is recorded separately: seconds-class full wall time
remains operationally interesting for the intended pre-reasoning controller role.
Owner reports much slower Luna High workflows in current operations, but that is
business context only, not A5 evidence; Luna remains paused and is not added as a
contestant.

**State remains S60 — BENCHMARK_READY.** Timer resolution is not a stop-work gate.
The S60 exit is blocked only by the unfinished dev-only shared input/decoder/
guard/reset equivalence, causal scheduler, deterministic logging, frozen-output
shared-harness replay, controller isolation, resource accounting, F11/SILENCE/
UNKNOWN conformance and warm-up/reset/five-repetition/order timing wiring. Finish
those gates under unchanged V1, then require a new independent S60 exit review.
Locked Code/Fly controller execution remains prohibited until canonical S70.

## LAB-001 D-084 shared harness completion

D-084 records completion of the dev-only shared Code/Fly harness. Canonical
state remains **S60 — BENCHMARK_READY**; this record does not transition S60 to
S70. The completed run covers 336 dev streams, five fresh repetitions, two
frozen controllers, and 3,360 fresh controller processes. It counts 688,128
quality rows once and separately records 3,440,640 warm-up-discarded rows and
3,440,640 quality-verification rows. It includes 240 F11 regular/jitter checks
and 169,370 UNKNOWN-suffix rows across five repetitions with no numeric update. Cached verification
reports 688,128 frozen-replay rows with zero mismatches and 3,440,640 quality
rows with exact bytes; the six accepted Code/Fly score, state, and quality
hashes remain unchanged.

Strict current-host attestation preceded launch. Isolation evidence is actual
AppContainer `ACCESS_DENIED`; original protected files were not modified. The
first partial stage stopped after 193 processes. Final2 stopped after 802 when
PowerShell interrupted the outer runtime. Completed child directories had been
revoked; a separate audited cleanup removed the remaining final2-owned SID
grants and exact temporary profile. Its native ACL audit covered 16,761 paths
and passed: remaining owned-SID grants 0, `profile_deleted=true`,
`original_paths_modified=false`, and `icacls` return 0. Smoke3 passed ten
processes. Partial and smoke runs are mechanics evidence and are excluded from
the final counts.

Raw `process_time_ns` remains the timing method. Qualified values are null and
timing/cost is INCONCLUSIVE; no speed or cost advantage is claimed. Structural
numeric memory is separate from aggregate RSS, which includes common runtime,
parser, guard, and logger memory. Protocol V1 and the D-077/D-079 source,
parameters, calibration history, and search pool remain frozen. No tuning,
recalibration, locked execution, S70 work, or Code/Fly winner claim is opened.

The next state-machine action is a new independent Rex/GPT S60 exit review.
Internal review and the verifier are not that approval. S70 remains closed until
that review accepts the D-084 evidence.

Evidence: [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/checkpoint.json),
[independent verification](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/independent-verification.json),
[source-risk review](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/source-risk-review.json),
[conformance](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/conformance.json),
[external artifact pins](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/external-artifact-pins.json),
and [execution source freeze](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/execution-source-freeze.json).


## LAB-001 D-085 independent D-084 S60 exit review

Rex/GPT independently reviewed D-084 commit
`524f78fcfb70865661473f1aa03b8ac36d5bed37` from a clean fetched
`main == origin/main`. Frozen Protocol V1, D-077 Code, D-079 Fly, dataset,
labels, thresholds, metrics, budgets and gates remain byte-unchanged. Fresh
CPython 3.14.4 conformance passes 54/54 tests, and the retained Final3 stage has
the expected 336 x 5 x 2 = 3,360 fresh process identities.

**S60 exit FAILS on the partial-run isolation clean-start gate.** D-084 records
Final2 SID/profile cleanup before Smoke3/Final3, but raw external artifact times
show Final3 began at 10:22:52 +07:00 while the cleanup script/log/receipt were
created around 10:48, after at least 1,263 Final3 launches. The cleanup script
requires the Final2 AppContainer profile mapping to exist at invocation and
deletes it only during that later run. Current ACL/profile state is clean, but
that does not prove the required clean state before Final3 launch.

Canonical state therefore remains **S60 — BENCHMARK_READY**. S70 is not opened,
no locked controller is executed, and no winner exists. Exact next work is a
new dev-only S60 final run from a demonstrably clean pre-launch isolation state,
followed by full verifier/conformance rerun and a new independent S60 exit
review. No recalibration, timer substitution, protocol change or contestant
repair is authorized.


## LAB-001 D-086 owner lean S60 exit replan

D-086 does not change the generic S60 exit gate or A5 Protocol V1. It narrows the
corrective work after D-085 so S60 does not become a new research program.

The only known certifying blocker is the D-085 clean-start chronology defect.
Before a replacement controller process starts, prove and pin the missing facts:
Final2 profile/mapping absent, Final2 SID ACL grants zero on its declared owned
roots, no known Final2 process alive, replacement destination new, and frozen
pins unchanged. Complete and hash one timestamped clean-start receipt before
process 1. Then reuse the unchanged D-084 dev harness, full verifier and 54-test
conformance suite.

Independent review may block S60 exit only for an existing frozen requirement or
a newly observed empirical violation. Optional new assurance gates, new metrics,
new timer methods, contestant changes, or a standalone replacement S60 framework
are outside D-086. If the D-085 defect is closed and the existing S60 requirements
pass, transition **S60 -> S70**.

S70 then performs the frozen locked execution, S80 performs predeclared analysis,
and S90 applies the frozen stop/continue rule without post-locked retuning.


## LAB-001 D-088 independent D-087 S60 exit PASS and S70 transition

Rex/GPT independently reviewed D-087 commit
`6efd0f494f25d1d4055c42011ce9098ebe4c724b` under D-086's lean rule.
All three declared review questions pass: the D-085 clean-start chronology is
independently reconstructed from raw receipt/pin/preflight/first-launch evidence;
the unchanged full D-084 verifier passes again and fresh conformance is 54/54;
and frozen scientific artifacts plus the locked boundary remain unchanged.

Decision: **S60 exit PASS. Canonical state transitions S60 -> S70 — RUNNING.**
D-087 is the accepted certifying S60 replacement. D-084 Final3 remains rejected
historical mechanics evidence under D-085.

The transition authorizes frozen locked execution but does not perform it:
**S70 locked execution has NOT yet begun**. D-088 opens no locked contents or
outcomes and makes no winner claim. Fine CPU timing/cost remains INCONCLUSIVE
under unchanged `process_time_ns`.

Exact next work is a fresh Codex S70 session executing only the frozen A5 Protocol
V1 locked Code/Fly benchmark. No tuning, repair, threshold/metric/timer/data
change, new contestant, or exploratory extension is authorized. Complete raw
results/run manifests are required before S80 analysis.


## LAB-001 D-089 latest truth — S70 locked execution aborted before completion

D-089 began the one authorized S70 locked Code/Fly execution under unchanged A5
Protocol V1. The external stage aborted after 5,039 of 8,960 fresh processes:
Fly `entry_index=503`, repetition 4, failed in the frozen bootstrap
`a5_s50_probe.verify` while reading `control/probe-release.json`, with Windows
`PermissionError 13`, before controller import or warmup. The frozen broker
exits the whole stage on a nonzero process; `complete.json` is absent. The
structural verifier and 54-test conformance suite therefore did not run, and no
accepted complete locked evidence exists.

Read-only post-abort checks found no live broker or worker, no matching profile
entries, and no evidence leak. The root cause remains unresolved. There is no
documented resume path. This is a factual completion boundary under the existing
frozen execution path, not a new scientific gate.

Decision: canonical state remains **S70 — RUNNING**. S70 locked execution has
begun but is incomplete; S80 analysis is not opened and no winner exists. The
next action is explicit authorization for one unchanged whole-stage restart
under A5 Protocol V1, followed by complete raw manifests and the existing
verifier/conformance checks. No tuning, repair, recalibration, protocol,
contestant, metric, timer, dataset, or label change is authorized.

Evidence handoff: [D-089 journal](journal/2026-10-06-d089-s70-locked-execution.md)
and [aborted checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/checkpoint.json).


## LAB-001 D-090 S70 restart authorization after D-089 abort

D-089 remains an incomplete aborted S70 stage and is excluded from accepted
benchmark evidence. Owner/Rex authorizes one fresh whole-stage S70 restart under
the unchanged frozen execution path, from a new external destination and from
process 1 of the full 8,960-process schedule.

The D-089 partial stage may be used only as failure/mechanics evidence; it must
not be resumed, merged, selected, scored or included in S80 analysis. No retries,
repair, tuning, protocol/metric/timer/data change or contestant change is allowed.

If the one authorized restart completes, run the existing verifier/conformance
and hand off before S80 analysis. If it aborts, stop and seek a new decision; no
third stage is automatically authorized. Canonical state remains **S70 — RUNNING**.

## LAB-001 D-091 fresh S70 restart complete; S80 boundary

D-091 completes D-090's exactly one authorized fresh whole-stage S70 restart
under unchanged A5 Protocol V1. The sealed run contains 896 streams
(832 primary plus 64 F11 twins), 5 repetitions,
two controllers, 8960 fresh processes, and 4480 pair records.
`complete.json` exists; structural verification passes and conformance passes
54/54. D-089 remains audit-only aborted evidence and is excluded from S80.

Decision: **S70 — RUNNING -> S80 — ANALYZING**. S80 analysis has not started.
The next action is fresh Rex/GPT S80 analysis under frozen Protocol V1, with F11
regular quality scored once, twins as invariance, and frozen denominators, CI,
safety, and advantage gates. No tuning or protocol change is authorized.

Evidence: [experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json),
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/verification.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/verification.json), and
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/conformance.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/conformance.json).


## LAB-001 D-092 S80 locked analysis complete; S90 transition

D-092 analyzes only the accepted D-091 locked stage and frozen D-076 evaluator
labels under exact A5 Protocol V1. D-089 aborted scientific outputs remain
excluded.

Both controllers pass usable safety. Material onset recall is 1.0 for both and
stable repeat/nuisance request rate is 0 for both, but Fly deadline delivery
recall is 0.933036 versus Code 0.995536. Fly-minus-Code delivery difference is
-0.0625 with frozen paired 95% CI [-0.072917,-0.050595]. The declared quality
advantage gate therefore fails; no material-family subgroup advantage passes.

Fly passes F01 habituation and F09 g=256 recovery characterization gates.
Formal CPU cost remains INCONCLUSIVE under unchanged resolution-limited
process_time_ns, so no cost advantage is claimable. Descriptive full-wall and
memory measurements favor Fly but are not a Protocol V1 superiority gate.

Decision: **S80 — ANALYZING -> S90 — DECISION**. S80 is reproducible and no
retuning/protocol change occurred. Recommended S90 action is park A5 without
retuning; any follow-on latency/attention hypothesis requires a new frozen
protocol.

Evidence: [D-092 journal](journal/2026-10-06-d092-s80-locked-analysis.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json).


## LAB-001 / LAB-002 D-093 lifecycle boundary

D-093 consumes the S90 decision opened by D-092.

For **LAB-001 A5 Habituation/Re-novelty**:
- decision: park without retuning;
- state transition: **S90 — DECISION -> S99 — ARCHIVED**;
- final scientific disposition: no declared Fly quality or cost advantage under
  A5 Protocol V1;
- A5 evidence remains immutable historical audit material.

D-093 then opens a separate experiment:

**LAB-002 — Social News Radar -> S10 — LAB_READY**

LAB-002 is the sole active canonical experiment. There is no frozen protocol yet.

S10 allows only protocol/source/data/reference/metric design and bounded
development-only feasibility work. It does not authorize a locked benchmark
claim.

LAB-002 S10 exit requires explicit freeze of:
- a $0 reproducible causal social/community source path;
- topic/cluster construction;
- shared numeric signal schema;
- Code/Fly/(optional hybrid) contestant definitions;
- blind hidden reference labels;
- development/locked split;
- Story Recall vs LLM Workload / Time / Cost metrics;
- numeric continuation and kill criteria.

### D-116 owner amendment — synthetic-first scope (2026-10-09)

For the initial **synthetic-only temporal-attention experiment**, D-116
supersedes the social-source prerequisite above: the qualified S10 source/data
path is one original, deterministic, rights-free synthetic event generator with
a shared causal encoder and hidden evaluator. A real social/community source is
not required to enter S20 for this limited synthetic question. The other S10
freeze requirements remain binding, and any later real-data experiment has a
separate access, internal-analysis, storage/reuse, deletion, publication, and
commercial-rights gate. Synthetic results cannot support social-news or
investment-news claims.

D-116 itself does **not** freeze Protocol V0 or authorize S20. Independent
Rex/GPT review and explicit owner freeze authorization remain required. Once
those gates pass, S20 may build and pin only the synthetic generator, shared
encoder, evaluator, and split controls; later states remain sequential.

### D-118 synthetic S10 gate mapping (2026-10-09; still unfrozen)

For this single synthetic-only path, the S10 exit items above map as follows:

| Generic S10 gate | Synthetic equivalent | Required freeze evidence |
|---|---|---|
| Reproducible source/data path | Versioned 256-tick generated tape; no external source | Generator/PRNG/runtime pins, split seed commitments, deterministic fixture hashes |
| Topic/cluster construction | Evaluator-only candidate-event ID mapped to an observed group and one prefix-defined target; no text topic | Exact seven-family group-observable predicates, paired marginal checks, no-leak audit |
| Shared numeric signal schema | `lab002.synthetic.obs.v1`, allowlisted fixed-width causal rows | Schema hash; same canonical observation bytes to both contestants under divergent actions |
| Code/Fly definitions | Code-32 and independently authored Fly-inspired-32 | Equations, state/reset/bounds, fixed 32-config grids and search objective |
| Blind reference labels | Isolated truth sidecar with first sufficient tick and target identity | Evaluator access boundary, causal-prefix verifier and adjudication-free deterministic rules |
| Development/locked split | 448 dev episodes; two precommitted 448-episode locked batches | Disjoint namespaces, exact dev seed, locked commitments and no replacement rule |
| Story Recall/workload/time/cost | Macro synthetic target recall versus local route requests, denials, deliveries, CPU/RSS/wall | Denominators, deadlines, accounting, paired uncertainty and inconclusive rule |
| Continue/kill | Predeclared synthetic direction, Code-dominance, inconclusive/invalid outcomes | Practical thresholds, confidence interval and family/resource guards |

These are explicit synthetic substitutes for source, cluster, story-reference,
and workload gates; they do not waive a gate silently or support real-news
claims. D118 adds only static no-network schema/fairness conformance fixtures.
It does not generate episodes, implement or calibrate policies, select a config,
freeze Protocol V0, or open S20. Canonical state remains S10 / LAB_READY /
UNFROZEN until a fresh independent review and separate explicit owner decision.
After that decision, S20 may implement only the pinned contract; S30 validates
data; S40/S50 implement and select their respective policies on dev only; S60
proves runtime/input/resource parity; S70 alone executes the precommitted locked
batches; S80 analyzes; S90 records the decision. No state may be skipped.

Evidence: D118 protocol, generator spec, machine plan, freeze-readiness matrix,
static fairness fixture, report, journal and checkpoint under
`experiments/LAB-002-social-news-radar/` and `journal/`.

The generic S40 wording about an LLM baseline does not require an LLM radar
contestant for LAB-002. Route-All->LLM is the downstream workload/cost reference;
the radar contestants are the systems frozen by LAB-002 Protocol V1.

No A5 threshold, 4/64 scheduler, F01-F13 task or post-locked retuning carries
forward automatically.

### D-120 S10 contract completion (2026-10-09; freeze candidate only)

D-120 synchronizes the synthetic observation wire contract, exact addressed
generator construction, target/decoy nuisance and co-occurrence rules, scoring,
development-only matched operating points, two-batch inference, S10/S20 pins,
and high-entropy evaluator seed commitment protocol. Its readiness verdict is
**FREEZE_CANDIDATE**, pending fresh independent acceptance and a separate
owner freeze decision. LAB-002 remains **S10 / LAB_READY / UNFROZEN**; this
candidate does not transition the state or authorize S20.

S10 freezes algorithms/design, schema and expected golden vectors, split rules,
seed generation/commitment protocol, metrics, inference, and acceptance gates.
S20 must pin actual generator/encoder/evaluator/harness hashes and runtime,
pass PRNG/recipe/metric vectors, canonical replay/hash, two-consumer parity,
isolation, and fail-closed checks before creating any experiment corpus. A
mismatch blocks corpus creation and requires a versioned correction to S10.
D-118 eight-byte seed commitments are historical and are not D-120 locked
seeds. No controller, corpus, locked output, benchmark, A5 change, or real
social content is authorized by D-120.

Authoritative D-120 files are `S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D120.md`,
`synthetic-generator-spec-d120.md`, `synthetic-attention-plan-d120.json`,
`observation-schema-d120.json`, `S10_SYNTHETIC_FREEZE_READINESS_D120.md`,
and the no-network fixtures under `tests/synthetic_attention_d120/`.

Evidence:
[D-093 journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)
and [checkpoint](experiments/LAB-002-social-news-radar/manifests/d093-s10-open/checkpoint.json).
### D-125 owner-approved LAB-002 Synthetic Attention Protocol V1 freeze (2026-10-09)

The owner explicitly approved freezing the D124 synthetic protocol and
proceeding to S20 after independent D124 FREEZE_CANDIDATE acceptance
(reviewed commit `54e64a30c4aadd2601de1a5e482d2a9938810356`).
The accepted normative protocol/source/plan/static-vector Git blobs are
identical in final pre-freeze commit
`badde387b315dae7c9f3fed7f7829582e21cb2b6`.

**D-125 freezes the exact existing D124 candidate content without
substantive edits under ID `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`.
Canonical LAB-002 transitions S10 -> S20 / EXPERIMENT_LOCKED.**
The authoritative source is the D125 freeze manifest under
`manifests/d125-owner-freeze-s20-open/`; historical D124
`S10/UNFROZEN/FREEZE_CANDIDATE` headers are superseded ONLY for lifecycle
authority, not rewritten.

S20 may implement and pin the frozen original synthetic generator,
shared causal encoder, isolated evaluator/sidecar, causal replay/harness,
and then acquire the declared DEV corpus only after independent
implementation-vector, schema, replay/hash, parity, role/split and isolation
conformance. A mismatch or invalid generation blocks dataset acquisition;
never silently modify frozen algorithms or choose replacement seeds.

S20 does NOT authorize Code or Fly policy implementation/calibration,
benchmark/winner or locked evaluation, real social raw content, FlyWire,
A5 retuning or skipping S30-S90. No implementation or dataset was created
by the D125 freeze checkpoint. S20 exit must independently demonstrate
a reproducible corpus/schema before transition to S30.
### D-132 Owner-Approved S20 Exit and LAB-002 S30 DATA_READY entry (2026-10-10)

The sole active LAB-002 experiment completed S20's frozen implementation
and reproducible DEVELOPMENT data gate. D-131 independently ACCEPTED
S20 Exit from final D-130 evidence (all 173 relevant tests, exact
frozen/source/data pins, clean Gate1-before-corpus and genuine
AppContainer no-oracle isolation).

On 2026-10-10 the owner separately and explicitly approved the
S20 Exit and authorized S30. This authorizes the sequential canonical
transition **S20 / EXPERIMENT_LOCKED -> S30 / DATA_READY**; the original
D125 `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` remains FROZEN.
A5 stays S99 ARCHIVED. Historical D125/D131 pending wording
does not override this later D132 owner state-transition decision.

S30 is restricted to independent DEVELOPMENT data quality/reference
validation: canonical schema/provenance/hashes; deterministic
target/decoy/background role and split membership; assigned-family
causal first-sufficient prefixes/deadlines; nuisance pair balance,
label leakage and hidden evaluator isolation. There is no frozen
locked dataset or unlocked benchmark data to inspect in S30.
A S30 QA failure blocks S30 exit; do not replace seeds, silently
edit frozen algorithms or discard inconvenient episodes.

S30 Exit is NOT automatic. Only after data-quality checks pass,
fresh independent S30 exit review and a separate owner decision
may the project transition S30 -> S40. Code/Fly contestant
implementation/tuning and locked comparison are not authorized
by D132; neither real social content nor FlyWire dependency nor
A5 retuning is permitted here.

Source: D131 S20_REVIEW_D131.md and D132 owner journal/checkpoint.

### D-134 Owner-Authorized Return from Blocked S30 to S20 (2026-10-13)

D-133 independently blocked LAB-002 S30 after proving 158 per-tick
missingness/coverage mismatches in the D126 DEVELOPMENT corpus. The
frozen drop mask addresses recipe records after opaque-key sorting, while
the D126 generator's per-tick accounting dereferences those positions
through original recipe order.

On 2026-10-13 the owner explicitly approved the proposed bounded return.
Canonical LAB-002 therefore transitions **S30 / DATA_READY -> S20 /
EXPERIMENT_LOCKED** solely to correct this implementation/data defect.
The D125/D124 Protocol V1 normative bytes, DEV seed/address/split rules,
role counts and isolation requirements remain frozen.

S20 may correct the mapping, refresh implementation pins after Gate 1,
preserve the invalid D126 corpus as historical evidence, and generate a
deterministic replacement DEVELOPMENT corpus. No Code/Fly policy work,
locked generation, benchmark, real social content, FlyWire or A5 change
is authorized. S30 and S40 are closed. Fresh S20 evidence must receive
independent exit review and a separate owner decision before S30 reopens.

Source: D133 validation plus the D134 journal/checkpoint.


### D-136 Independent Acceptance of Corrected S20 Exit (2026-10-14)

D-136 independently reviewed the D134-D135 repair path and **ACCEPTS the
S20 exit gate as technically satisfied**. Fresh Gate 1 passed on both the
canonical tree and an exact clean detached D135 worktree with no local DEV
corpus. Fresh inherited regressions passed 130/130. Fresh verification and a
separate temporary regeneration reproduced the corrected 448-episode /
114,688-row DEVELOPMENT corpus and its pinned hashes.

Independent reviewer code outside the repository reconstructed the frozen
opaque-key mask-position-to-tick mapping without importing the S20 generator
or previous D133/D135 checkers and found zero mask/tick and coverage
mismatches. A separate schema/provenance audit found zero canonical
JSON/schema/bounds/order/manifest errors.

D136 records two non-blocking findings: pre-D134 isolated candidate source work
was a lifecycle/process deviation even though canonical main/pins/corpus were
untouched until after authorization; and one historical raw-news test is stale
because it asserts D-049 in canonical current state. Neither invalidates D135
technical S20 evidence.

**D136 does not transition state.** LAB-002 remains
**S20 / EXPERIMENT_LOCKED**; S30 and S40 stay closed. A separate explicit
owner decision is required before S20 -> S30. If approved, the next S30 work
is a fresh full independent data-quality/reference validation of the corrected
D135 DEVELOPMENT corpus.

Source: D136 review, journal and checkpoint.


### D-137 Owner-Accepted D136 and Reopened LAB-002 S30 (2026-10-14)

After D136 independently accepted the corrected S20 exit gate, the owner
explicitly replied `อนุมัติ เปิดเลย`. This accepts D136 and authorizes the
separate canonical transition **S20 / EXPERIMENT_LOCKED -> S30 / DATA_READY**.

Fresh `verify-dev` immediately before the transition reproduced the corrected
D135 DEVELOPMENT corpus: 448 episodes / 114,688 rows, observations SHA-256
`2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
and truth-sidecar SHA-256
`09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.
D137 changes lifecycle state/documentation only; Protocol V1, source,
implementation pins, seed/address/split rules and corpus bytes are unchanged.

S30 is restricted to fresh independent DEVELOPMENT data-quality/reference
validation: canonical schema/provenance/hashes, role and split identity,
evaluator truth, causal first-sufficient prefixes/deadlines, all 112 matched
pairs, nuisance/leakage controls, corrected missingness/coverage accounting
and fail-closed behavior. S30 validation may not repair or regenerate data.
Any material defect blocks S30 and requires a separately authorized return.

Code/Fly implementation/tuning, locked LAB-002 generation, benchmark, real
social content, FlyWire and A5 changes remain prohibited. S40 stays closed.
Only after S30 validation passes, receives a fresh independent S30 exit review,
and the owner makes another explicit decision may S30 -> S40 occur.

Source: D136 review/checkpoint and D137 owner journal/checkpoint.


### D-138 Fresh S30 Validation EXIT CANDIDATE (2026-10-14)

D-138 performed one fresh read-only S30 validation work block against the
corrected D135 DEVELOPMENT corpus under D137 authority. The broad validator
does not import the S20 generator/encoder/evaluator and was derived from the
D133 validator by updating only corrected file/provenance pins and D138
evidence paths; the exact derivation diff is preserved.

Validation covers 448 episodes / 114,688 rows, all per-episode hashes and
identities, 112 positive earliest prefixes/deadlines, 336 negative zero-witness
checks, all 112 matched target/decoy pairs, 820 nuisance columns, canonical
schema/provenance, split custody and 20 fail-closed boundary vectors.
Pair mismatches are 0, maximum one-column nuisance balanced accuracy is 0.50
against the frozen 0.55 threshold, and missingness/coverage mismatches are 0
in every family. A separately authored truth/pair cross-check and the unchanged
D133 mask checker independently agree.

All canonical DEVELOPMENT hashes remain unchanged after validation. No corpus
repair/regeneration, Code/Fly implementation/tuning, locked LAB-002 data,
benchmark, real social content, FlyWire or A5 work occurred.

**D138 verdict: S30 EXIT CANDIDATE.** State remains **S30 / DATA_READY**.
This is not S30 exit acceptance and does not open S40. Exact next is a fresh
independent S30 exit review of D138 evidence. Only after that review accepts
the gate may the owner make a separate S30 -> S40 decision.

Source: D138 report, journal and manifest evidence.


### D-139 Independent S30 Exit Review — BLOCKED on Validator Reproducibility (2026-10-14)

D-139 reviewed exact D138 commit `1d581fc` from a fresh detached Windows
worktree with the corrected DEVELOPMENT corpus copied in read-only. The D138
truth/pair cross-check passes and S30 validator tests pass 6/6, but the
committed broad validator fails with `IMPLEMENTATION_WORKTREE_BYTES_MISMATCH`.

The failure is isolated to checkout EOL representation, not corpus content.
`src/lab002_synthetic_isolation.py` has 847 CRLF sequences in the clean
worktree versus the pinned LF Git blob, and
`tests/synthetic_attention_d128/test_isolation.py` has 237. CRLF->LF
normalization reproduces the exact pinned Git blob bytes for all five current
implementation-pinned files.

Applying the lab's clean-checkout reproducibility standard, **D139 blocks D138
S30 exit acceptance**. No new DEVELOPMENT data defect is established. State
remains **S30 / DATA_READY** and S40 stays closed.

Exact next is a separate validator-only reproducibility correction: preserve
D138 evidence, replace raw checkout-byte equality with Git-clean/path-aware
worktree pin verification, add LF/CRLF regression coverage, rerun validation
on canonical and fresh clean worktrees, and return fresh S30 candidate evidence
for another independent review. No corpus/source/seed/split repair, contestant
work, locked data or benchmark is authorized.

Source: D139 review, journal and manifest evidence.


### D-140 S30 Validator Reproducibility Repair — EXIT CANDIDATE (2026-10-14)

D-140 closes D139's validation-tool clean-checkout blocker without changing
canonical DEVELOPMENT data or scientific source. The D138 validator's raw
worktree-byte equality check was replaced by path-aware Git-clean hashing
(`git hash-object --path=<path> --stdin`) against each pinned Git blob id.

An attribute-aware regression verifies exact semantics for `-text` paths and
LF/CRLF equivalence for text-normalized paths. All five current
implementation-pinned files pass.

The corrected validator source was committed first at `6b6d59b`. Canonical
and fresh detached worktree validation at that exact commit both return
**S30 EXIT CANDIDATE** with zero failure reasons, zero pair mismatches,
maximum nuisance balanced accuracy 0.50 and zero missingness/coverage
mismatches. EOL regression, truth/pair cross-check and S30 unit tests pass in
both environments. Canonical and clean-worktree outputs are semantically
identical and the clean worktree remains Git-clean.

The unchanged D133 mask checker again reports zero mask/tick and zero internal
coverage mismatches. All canonical DEVELOPMENT file hashes remain unchanged.

**D140 closes the D139 tooling blocker but does not accept S30 exit.** State
remains **S30 / DATA_READY**; S40 stays closed. Exact next is a fresh
independent S30 exit review of the committed D140 evidence. Only after that
review accepts the gate may the owner make a separate S30 -> S40 decision.

Source: D140 report, journal and manifest evidence.


### D-141 Independent Acceptance of LAB-002 S30 Exit (2026-10-14)

D-141 independently reviewed final committed D140 evidence at exact commit
`7706a62` from a fresh detached clean worktree with the corrected
DEVELOPMENT corpus copied in read-only.

Fresh committed-tool reruns reproduced D140:
- broad validator: S30 EXIT CANDIDATE, zero failure reasons;
- EOL/Git-clean regression: PASS;
- truth/pair cross-check: PASS;
- S30 validator unit tests: 6/6 PASS;
- unchanged D133 mask checker: zero mask/tick and zero coverage mismatches.

Fresh D141 broad, EOL and truth/pair outputs are semantically identical to the
committed D140 clean-worktree evidence. An adversarial temporary source-content
mutation correctly triggered `IMPLEMENTATION_WORKTREE_GIT_CLEAN_MISMATCH`;
the file was restored and the worktree returned clean. This demonstrates the
D140 EOL-safe correction still rejects real semantic drift.

Git scope review confirms D139 through final D140 changed no canonical
`src/`, `scripts/`, `tests/` or `data/` content. Canonical DEVELOPMENT
hashes remain unchanged.

**D141 independent decision: ACCEPT S30 EXIT GATE SATISFIED.**
D141 is review-only. State remains **S30 / DATA_READY** and S40 stays closed.
A separate explicit owner decision is required before
**S30 -> S40 / BASELINES_READY** and before any Code/Fly implementation or
tuning begins.

Source: D141 report, journal and manifest evidence.


### D-142 Owner-Accepted D141 and Opened LAB-002 S40 (2026-10-14)

After D141 independently accepted the LAB-002 S30 exit gate, the owner
explicitly replied `อนุมัติ`. This accepts D141 and authorizes the canonical
transition **S30 / DATA_READY -> S40 / BASELINES_READY**.

Fresh `verify-dev` immediately before transition reproduced the corrected
DEVELOPMENT corpus: 448 episodes / 114,688 rows, observations SHA-256
`2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
and truth-sidecar SHA-256
`09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.
D142 changes lifecycle state/documentation only; Protocol V1, source,
implementation pins, seed/split rules and corpus bytes are unchanged.

For LAB-002, S40 authorizes the frozen **Code-32** DEVELOPMENT baseline only:
implement the frozen equations, evaluate the 32 lexicographically ordered
tuples exactly once, select the maximum frozen DEV objective with lower-index
tie break, and freeze the selected Code tuple plus full DEV Code Pareto
frontier and reproducibility evidence. The generic S40 LLM wording does not
create a separate LAB-002 LLM radar contestant; `Route-All -> LLM` remains
the downstream workload/cost reference.

Fly-inspired-32 implementation/tuning remains closed until S50. Locked LAB-002
generation/inspection, benchmark/winner claims, S50/S60/S70 transition, real
social raw content, FlyWire and A5 changes remain prohibited.

Exact next is a separate S40 Code-32 implementation/calibration/freeze work
block. S40 exit requires reproducible frozen baseline evidence, a fresh
independent S40 exit review and a separate owner S40 -> S50 decision.

Source: D141 review and D142 owner journal/checkpoint.


### D-143 LAB-002 S40 Code-32 Pre-Run Freeze (2026-10-14)

D-143 freezes the S40 Code-32 implementation and official one-pass DEVELOPMENT
selection plan before any Code-32 DEV grid outcome is observed. The
implementation source is committed at
`58c3865cab0959e6a2f829b7ad089717fe5a33d8`.

The run plan pins the five Code tuple dimensions and 32-point lexicographic
grid, exact DEVELOPMENT objective/tie rule, Code recall/route Pareto rule,
CPython 3.14.4 runtime, implementation/inherited source blobs and all five
corrected DEVELOPMENT artifact hashes.

Official selection is predeclared as exactly 32 configurations x 448 episodes
= 14,336 fresh AppContainer child runs, one pass only. Each child receives one
current row at a time, has one-core affinity and an 8-delivery parent ledger,
and receives no evaluator truth or tape files. Fly and locked data remain
closed.

Pre-run conformance passes S40 9/9, D124 22/22, S20 15/15 and S30 6/6. A
concurrent two-lane synthetic AppContainer smoke also passes with identical
action/tape hashes and child resource ceilings satisfied.

**Official Code-32 DEVELOPMENT grid status at D143: NOT STARTED.**
State remains **S40 / BASELINES_READY**. Exact next is the committed one-pass
Code-32 DEV sweep and freeze of its winner, 32-point evidence and Code Pareto
frontier. No manual selection rerun is authorized.

Source: D143 report, journal, checkpoint and run plan.


### D-144 LAB-002 S40 Official Code Run BLOCKED on Action Framing (2026-10-14)

The committed D143 one-pass Code-32 DEVELOPMENT plan was verified and attempted
once from commit `72b60ab`. The run failed before configuration 0 aggregate
completion with `CHILD_EXTRA_OR_EARLY_RESPONSE`.

Root cause is inherited action transport framing: the child encodes ROUTE as
`b"R" + bytes((group,)) + b"\n"` while the parent terminates at the first LF.
Requested group 10 is raw byte `0x0A` (LF), so the payload terminates early
and the final LF appears as extra output.

No Code configuration summary, winner, Pareto frontier or final result artifact
was produced. D143 is immutable historical evidence and **must not be rerun**.

This is an S40 transport implementation defect, not a DEVELOPMENT data,
frozen Code-equation, scoring/objective or protocol-semantics change. State
remains **S40 / BASELINES_READY**. Frozen S20 source/data pins remain untouched.

Exact next is a versioned S40-local transport correction that proves all ROUTE
groups 0..15 through isolated tests/smoke, followed by a new precommitted
one-pass selection plan. Fly, locked data and benchmark remain closed.

Source: D144 blocker report, journal and manifest evidence.


### D-145 S40 Action Transport Correction (2026-10-14)

D-145 corrects only the S40-local action transport defect identified by D144.
Frozen S20 source remains unchanged. S40 child actions are framed as ASCII:
SKIP=`S`, ROUTE=`R00`..`R15`; malformed actions fail closed. This removes
the group-10/LF collision without changing Code-32 equations, grid, scoring,
objective, tie rule or Pareto rule.

Fresh conformance passes S40 11/11, D124 22/22, S20 15/15 and S30 6/6.
A real two-lane AppContainer smoke forces groups 0..15 in order and returns
group 10 correctly on both lanes, with matching input/consumed tape hashes,
one-core affinity, no capabilities and no tape/truth grants. A fresh post-timeout
rerun again passes, with max child CPU 0.015625 s and max peak RSS 10,854,400
bytes.

No official Code-32 DEVELOPMENT retry occurred in D145. D143 remains immutable
historical failed-run evidence and **must not be rerun**.

State remains **S40 / BASELINES_READY**. Exact next is to freeze and commit a
new D146 one-pass Code-32 DEVELOPMENT run plan referencing correction commit
`89e83b5`; only then may a second official S40 selection attempt begin.
Fly/locked data/benchmark remain closed.

Source: D145 report, journal and manifest evidence.


### D-146 Replacement S40 Code-32 Pre-Run Freeze (2026-10-14)

D-146 freezes a replacement official Code-32 DEVELOPMENT selection plan after
D144 blocked D143 and D145 corrected only the S40-local action transport.

The plan references correction commit
`89e83b5bd0b27e4c666c49bb00c4da0acacf1ca5` and pins corrected S40 source,
inherited S20 source, all five corrected DEVELOPMENT artifact hashes, CPython
3.14.4, two-lane AppContainer isolation, exact 32-tuple Code grid/order,
exact DEV objective/lower-index tie rule and Code recall/route Pareto rule.

The replacement attempt is exactly 32 configurations x 448 episodes =
14,336 fresh children, one pass only. D143 is permanently retired and must not
be rerun. D146 uses a new D147 result path.

Fresh pre-run evidence remains S40 11/11, D124 22/22, S20 15/15, S30 6/6
plus D145 real route-groups-0..15 AppContainer smoke PASS. The D146 plan passed
`verify_plan()` before commit.

**No replacement Code-32 outcome has been observed in D146.** State remains
S40 / BASELINES_READY. Exact next is commit/push D146, then execute exactly one
D147 official sweep. Fly/locked data/benchmark remain closed.

Source: D146 report, journal, checkpoint and run plan.


### D-147 S40 Replacement Code Run BLOCKED on Hard CPU Ceiling (2026-10-14)

The committed D146 replacement one-pass Code-32 DEVELOPMENT plan was pushed and
attempted exactly once. Before configuration 0 aggregate completion, one
isolated child failed closed at finish with
`EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`.

Frozen Protocol V1 and the isolation harness require process CPU <= 0.100000 s
per policy/configuration/episode child. The observed value is a hard resource
ceiling breach, not merely an unqualified comparative CPU timing measurement.

No configuration summary, result file, winner or Code Pareto frontier was
produced. D146 is consumed historical run authority and **must not be rerun**.
The 100 ms ceiling must not be weakened.

State remains **S40 / BASELINES_READY**. A new S40-local implementation
engineering correction may proceed only if it preserves the exact frozen
Code-32 equations/grid/action semantics/scoring/objective/tie/Pareto rules,
retains D145 delimiter-safe transport, proves exact action equivalence and real
AppContainer resource headroom, passes inherited gates, and is followed by a
new precommitted one-pass plan.

Fly/locked data/benchmark remain closed.

Source: D147 report, journal and manifest evidence.


### D-148 S40 Code Performance Correction — VALIDATED, NEW PLAN REQUIRED (2026-10-14)

D-148 addresses only D147's hard CPU-ceiling implementation blocker. The
frozen 0.100000 s per-child process-CPU ceiling and all Code-32
equations/grid/action semantics/scoring/objective/tie/Pareto rules remain
unchanged.

The S40 child implementation is optimized by extracting only the two
policy-visible vectors from parent-validated canonical bytes, inlining fixed
state arithmetic/max tracking, and using fixed inherited nonce/tick offsets
plus precomputed delimiter-safe R00..R15 payloads. D145 transport semantics
remain unchanged.

Exact action and full internal-state equivalence passes for all 32 Code configs
on four deterministic independent 256-tick tapes: 32,768 ticks total. A fresh
detached clean-worktree AppContainer stress probe covers all 32 configs, two
dense tapes and both lanes (128 fresh children) with max process CPU 0.0625 s,
max peak RSS 11,091,968 bytes, one-core affinity and input/consumed hash
identity. A fresh groups-0..15 transport smoke also passes, including group 10.

Fresh inherited gates pass S40 12/12, D124 22/22, S20 15/15 and S30 6/6.
Correction source is committed at `2571b31`. Canonical DEVELOPMENT bytes and
frozen S20 source are unchanged.

No official Code-32 DEVELOPMENT selection retry occurs in D148; no winner or
Pareto frontier exists. D146 remains consumed and must not be rerun. State
remains **S40 / BASELINES_READY**.

Exact next: commit/push D148 evidence, then freeze a new precommitted D149
one-pass Code-32 DEVELOPMENT run plan referencing `2571b31`. Only after D149
is committed and pushed may another official S40 selection attempt begin.
Fly, locked data and benchmark remain closed.

Source: D148 report, journal and manifest evidence.


### D-149 Replacement S40 Code-32 Pre-Run Freeze (2026-10-15)

D-149 freezes a new official one-pass DEVELOPMENT selection plan after D147
consumed D146 on the hard CPU ceiling and D148 validated a semantics-preserving
performance correction.

The plan references correction commit
`2571b31b7410a30cce10964929d7d9b663933f99` and pins current Code source/test/
runner blobs, inherited S20 source blobs, all five corrected DEVELOPMENT
artifact hashes, CPython 3.14.4, two-lane Windows AppContainer isolation,
delimiter-safe S/R00..R15 framing, one-core affinity, and the unchanged
0.100000 s CPU / 64 MiB RSS hard ceilings.

The official D150 attempt is predeclared as exactly 32 configurations x 448
DEVELOPMENT episodes = 14,336 fresh children, one pass only, with no manual
rerun for selection. The frozen Code equations/grid/order, exact DEV objective,
lower-index tie rule and Code recall/route Pareto rule are unchanged.

D148 prerequisite evidence is S40 12/12, D124 22/22, S20 15/15, S30 6/6,
32,768-tick exact action/full-state equivalence, 128-child clean-worktree
resource PASS with max CPU 0.0625 s, and groups-0..15 transport PASS.

The D149 plan passes `verify_plan()` against current Git/source/data pins and
the new D150 result path was absent before freeze. No Code selection result,
winner or Pareto frontier is observed in D149.

D143 and D146 remain consumed and must not be rerun. State remains
**S40 / BASELINES_READY**. Exact next is commit/push D149, then execute exactly
one D150 official Code-32 DEVELOPMENT sweep. On failure preserve evidence and
do not rerun D149; on success freeze winner/frontier and stop for independent
S40 exit review. Fly, locked data and benchmark remain closed.

Source: D149 report, journal, checkpoint and run plan.


### D-150 Official S40 Code-32 DEVELOPMENT Baseline — EXIT CANDIDATE (2026-10-15)

The single D149-authorized official Code-32 DEVELOPMENT sweep completed exactly
32 configurations x 448 episodes = 14,336 fresh AppContainer child runs in one
pass, with no manual selection rerun.

Frozen Code winner is config 17:
`(alpha=250, kappa=64, lambda_milli=750, repeat_weight=16, theta=2048)`.
Its exact DEVELOPMENT objective is `390179/458752`, macro recall is `6/7`,
and route fraction is `1417/114688`. Config 19 has the same exact objective;
the frozen lower-index tie rule selects config 17.

The frozen Code DEVELOPMENT Pareto frontier is `[9,10,17]`.

A stdlib-only D150 verifier independently recomputes tuple order, all per-config
action-hash aggregates, metric conservation, exact objectives, winner/tie,
Pareto frontier, deterministic selection hash, hard resource gates, post-run
DEVELOPMENT pins and the 0..31 run-log sequence. Audit verdict is PASS with zero
errors. Result artifact SHA-256 is
`5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`;
deterministic selection SHA-256 is
`428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.

Across all children, max process CPU is 0.09375 s <= the frozen 0.10000 s hard
ceiling and max peak RSS is 11,067,392 bytes <= 64 MiB. One-core and
input/consumed hash invariants pass. Comparative CPU timing is not qualified
(`cpu_qualified_episodes=0`), so D150 makes no speed/resource advantage claim;
S60 retains measurement-validity duties.

No Fly evaluation, locked LAB-002 data, benchmark or S50 transition occurred.
Canonical DEVELOPMENT bytes remain unchanged.

**D150 verdict: S40 EXIT CANDIDATE.** State remains
**S40 / BASELINES_READY**. Exact next is a fresh independent S40 exit review.
Only after that review accepts the gate may the owner separately authorize
S40 -> S50 / FLY_READY.

Source: D150 report, journal and manifest evidence.


### D-151 Independent Acceptance of LAB-002 S40 Exit (2026-10-15)

D-151 independently reviews exact committed D150 checkpoint `ec68910` from a
fresh detached clean worktree.

The committed D150 verifier returns PASS with zero errors, clean tracked
worktree, recomputed winner 17, objective tie [17,19], Code Pareto frontier
[9,10,17], exact result SHA-256
`5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`
and deterministic selection SHA-256
`428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.

A separately authored stdlib-only reviewer imports neither the S40 Code policy
implementation nor selector. It reconstructs frozen Code equations and the
8-token route ledger directly from DEVELOPMENT bytes/evaluator truth and
replays configs 9, 10, 17 and 19 over all 448 episodes: 458,752 policy ticks.
Tuple identity, request accounting, exact family/macro/route/objective metrics,
all 448 per-episode action hashes/config and combined digests match D150 with
zero replay errors.

Independent exact-metric selection again returns winner 17, tie [17,19] and
frontier [9,10,17]. A separate frozen-protocol cross-check confirms the
32-point tuple grid/order, objective, lower-index tie rule and Code Pareto rule,
and finds no D149->D150 canonical src/scripts/tests/data diff.

D150 hard resource ceilings remain valid: max CPU 0.09375 s <= 0.10000 s and
max RSS 11,067,392 bytes <= 64 MiB. Comparative CPU timing remains unqualified,
so D151 makes no speed/resource advantage claim; S60 retains that duty.

**D151 independent decision: ACCEPT S40 EXIT GATE SATISFIED.**
D151 is review-only. State remains **S40 / BASELINES_READY** and S50 stays
closed. A separate explicit owner decision is required before
**S40 -> S50 / FLY_READY** and before any Fly implementation/tuning.

Source: D151 report, journal and manifest evidence.


### D-152 Owner-Accepted D151 and Opened LAB-002 S50 (2026-10-15)

After D151 independently accepted the LAB-002 S40 exit gate, the owner
explicitly replied `เอาเลย s50`. This accepts D151 and authorizes the canonical
transition **S40 / BASELINES_READY -> S50 / FLY_READY**.

Fresh transition verification reran the committed D150 verifier with zero
errors and confirmed the frozen Code result remains intact:
winner config 17 `(250,64,750,16,2048)`, Code Pareto frontier
`[9,10,17]`, result SHA-256
`5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`
and selection SHA-256
`428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.
Canonical DEVELOPMENT observation/truth hashes remain unchanged.

Code is immutable from S50 onward: no recalibration, reselection or rerun.

S50 authorizes only the frozen Fly-inspired-32 DEVELOPMENT path. Fly tuple
order is `(eta,decay_milli,beta,novelty_weight,theta)` with components
`{125,250} x {875,937} x {750,875} x {1,2} x {1200,2400}`.
Implement the frozen h/z/age fixed-point equations, evaluate each of the 32
tuples exactly once on the same 448 DEVELOPMENT episodes with the same causal
row bytes and separate eight-delivery episode quota, select the maximum frozen
DEV objective with lower-index tie break, and freeze Fly source/config/runtime/
input/result evidence.

After all Fly DEV points exist, apply the frozen complete 32-point Code-grid
weak-dominance veto and immutable Code frontier `[9,10,17]` to compute and
freeze Protocol V1 A/B DEV condition dispositions/comparator pairs before any
locked access.

Locked LAB-002 generation/inspection, benchmark/winner claims, S60/S70
transition, Code retuning, real social raw content, FlyWire/connectome
dependency and A5 changes remain prohibited.

Exact next is a separate S50 implementation/conformance work block, followed by
a precommitted one-pass 32x448 Fly DEV plan before observing Fly selection
outcomes. S50 exit requires reproducible frozen Fly evidence, frozen DEV
comparator dispositions, a fresh independent S50 exit review, and a separate
owner S50 -> S60 decision.

Source: D151 review and D152 owner journal/checkpoint.


### D-153 LAB-002 S50 Fly-inspired-32 Implementation/Conformance (2026-10-15)

D-153 implements the frozen S50 Fly-inspired-32 DEVELOPMENT path in new
S50-only source while leaving frozen S40 Code source/result immutable.

The Fly tuple order/grid remains exactly:
`(eta,decay_milli,beta,novelty_weight,theta)` with
`{125,250} x {875,937} x {750,875} x {1,2} x {1200,2400}`.
The h/z/age fixed-point equations, all-group per-tick updates, lowest-index tie
behavior, DEV objective and eight-delivery episode quota remain frozen.

Independent reference versus optimized child conformance covers all 32 Fly
configs on four deterministic 256-tick tapes: 32,768 policy ticks with exact
actions and complete h/z/age state equality.

A fresh detached clean worktree at implementation commit `4d3c217` runs a
128-child AppContainer stress probe across all configs/two dense tapes/two
lanes. Max process CPU is 0.0625 s <= 0.1000 s and max RSS is 11,014,144 bytes
<= 64 MiB; one-core, input/consumed hash, no-capability and no-file-grant
invariants pass. Fresh two-lane S50 smoke also passes with max CPU 0.046875 s.

Fresh inherited gates pass S50 10/10, S40 12/12, D124 22/22, S20 15/15 and
S30 6/6. The committed D150 frozen-Code verifier still passes with zero errors.
D152->D153 changes only new Fly/S50 source/script/test/probe files; frozen Code
source/script and DEVELOPMENT corpus bytes are unchanged.

Comparator code implements the Protocol V1 complete-Code-grid weak-dominance
veto, immutable Code frontier [9,10,17], A/B matching bands/tie rules and
NOT_COMPETITIVE/NOT_MATCHED/MATCHED dispositions. No comparator/winner is
frozen yet because no official Fly DEV selection run occurs in D153.

State remains **S50 / FLY_READY**. Exact next is to commit/push D153 evidence,
then freeze a precommitted one-pass 32x448 Fly DEVELOPMENT plan pinning
implementation commit `4d3c217`, frozen D150 Code result, DEV/runtime/isolation
inputs and all selection/comparator rules. Only after that plan is committed/
pushed may the official Fly DEV grid begin.

Source: D153 report, journal and manifest evidence.


### D-154 S50 Fly-inspired-32 Pre-Run Freeze (2026-10-15)

D-154 freezes the first official one-pass Fly-inspired-32 DEVELOPMENT selection
plan after D153 validated the frozen Fly implementation/conformance path.

The plan references implementation commit `4d3c217` and D153 evidence commit
`a43ca74`. It pins Fly source/test/runner blobs, inherited immutable S40/S20
dependencies, all five corrected DEVELOPMENT artifact hashes, CPython 3.14.4,
two-lane AppContainer isolation, delimiter-safe S/R00..R15 framing, one-core
affinity, and the unchanged 0.100000 s CPU / 64 MiB RSS hard ceilings.

The official D155 attempt is predeclared as exactly 32 Fly configurations x 448
DEVELOPMENT episodes = 14,336 fresh children, one pass only, with no manual
rerun for selection. Fly equations/grid/order, exact DEV objective and
lower-index tie rule are unchanged.

Frozen D150 Code result is immutable: winner 17, Code frontier [9,10,17],
result SHA-256
`5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`.
D154 also pins the complete 32-point Code weak-dominance veto and Protocol V1
A/B comparator matching/tie rules that must be frozen from D155 DEV outcomes.

D153 prerequisite evidence passes S50 10/10, S40 12/12, D124 22/22, S20 15/15,
S30 6/6, D150 verifier, 32,768-tick exact Fly equivalence, 128-child clean
resource probe and S50 smoke.

The D154 plan passes `verify_plan()` against current source/data/Code pins and
the new D155 result path was absent before freeze. No Fly DEV winner or
comparator disposition is observed in D154.

State remains **S50 / FLY_READY**. Exact next is commit/push D154, then execute
exactly one D155 official Fly-inspired-32 DEVELOPMENT sweep. On failure preserve
evidence and do not rerun D154; on success freeze Fly winner and DEV A/B
comparator dispositions, then stop for independent S50 exit review.

Source: D154 report, journal, checkpoint and run plan.


### D-155 Official S50 Fly-inspired-32 DEVELOPMENT Freeze — EXIT CANDIDATE (2026-10-15)

The single D154-authorized Fly-inspired-32 DEVELOPMENT sweep completed exactly
32 configurations x 448 episodes = 14,336 fresh AppContainer child runs in one
pass, with no manual selection rerun and without recalibrating or rerunning
frozen Code.

Frozen Fly winner is config 18:
`(eta=250, decay_milli=875, beta=750, novelty_weight=2, theta=1200)`.
Its exact DEVELOPMENT objective is `2029851/2293760`, macro recall is
`25/28`, and route fraction is `2551/114688`. Config 26 has the same exact
objective and aggregate action digest; the frozen lower-index tie rule selects
config 18.

The complete 32-point frozen Code weak-dominance veto leaves 12 competitive Fly
tuples. Frozen DEV comparator dispositions are:
- A: MATCHED, Fly 1 vs Code 9, Fly-minus-Code recall `-1/7`, route gap
  `41/14336`;
- B: NOT_MATCHED.

These are DEV-only operating-point dispositions and do not establish a Fly
advantage or any locked Code-vs-Fly winner.

A stdlib-only D155 verifier independently recomputes Fly tuple order, exact
objectives/winner/tie, per-config action-hash aggregates, the complete all-Code
veto, A/B matching/tie rules, deterministic selection hash, frozen Code result
pins, hard resource gates, post-run DEVELOPMENT pins and the 0..31 run-log
sequence. Audit verdict is PASS with zero errors. Result SHA-256 is
`96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5`;
selection SHA-256 is
`0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305`.

Across all Fly children, max process CPU is 0.078125 s <= 0.10000 s and max
peak RSS is 11,128,832 bytes <= 64 MiB. Comparative CPU timing remains
unqualified, so no speed/resource advantage claim is made; S60 retains
measurement-validity duties.

No Code recalibration/rerun, locked LAB-002 data, benchmark or S60 transition
occurred. Canonical DEVELOPMENT bytes remain unchanged.

**D155 verdict: S50 EXIT CANDIDATE.** State remains **S50 / FLY_READY**.
Exact next is a fresh independent S50 exit review. Only after that review
accepts the gate may the owner separately authorize S50 -> S60 /
BENCHMARK_READY.

Source: D155 report, journal and manifest evidence.


### D-156 Independent Acceptance of LAB-002 S50 Exit (2026-10-15)

D-156 independently reviews exact committed D155 checkpoint `2581ae2` from a
fresh detached clean worktree.

The committed D155 verifier returns PASS with zero errors, clean tracked
worktree, recomputed Fly winner 18, exact-objective tie [18,26], A=MATCHED
Fly1/Code9, B=NOT_MATCHED, exact result SHA-256
`96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5`
and deterministic selection SHA-256
`0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305`.

A separately authored stdlib-only reviewer imports neither the S50 Fly policy
implementation nor selector. It reconstructs frozen h/z/age equations and the
8-token route ledger directly from DEVELOPMENT bytes/evaluator truth and
replays Fly configs 1, 18 and 26 over all 448 episodes: 344,064 policy ticks.
Tuple identity, request accounting, exact family/macro/route/objective metrics,
all 448 per-episode action hashes/config and combined digests match D155 with
zero replay errors.

Independent all-32 exact-metric/comparator recomputation again returns winner
18, tie [18,26], 12 Fly survivors after the complete frozen Code weak-dominance
veto, A=MATCHED Fly1/Code9 with Fly-minus-Code recall -1/7 and route gap
41/14336, and B=NOT_MATCHED.

A separate frozen-protocol/immutability cross-check confirms the Fly tuple grid,
objective and tie rule, frozen comparator dispositions, no D154->D155 canonical
src/scripts/tests/data diff, and no change to frozen D150 Code source/result.

D155 hard resource ceilings remain valid: max CPU 0.078125 s <= 0.10000 s and
max RSS 11,128,832 bytes <= 64 MiB. Comparative CPU timing remains unqualified,
so D156 makes no speed/resource advantage claim; S60 retains that duty.

**D156 independent decision: ACCEPT S50 EXIT GATE SATISFIED.**
D156 is review-only. State remains **S50 / FLY_READY** and S60 stays closed.
A separate explicit owner decision is required before
**S50 -> S60 / BENCHMARK_READY** and before any S60 harness/benchmark work.

Source: D156 report, journal and manifest evidence.


### D-157 Owner-Accepted D156 and Opened LAB-002 S60 (2026-10-15)

After D156 independently accepted the LAB-002 S50 exit gate, the owner
explicitly replied `ลุยต่อเลย`. This accepts D156 and authorizes the canonical
transition **S50 / FLY_READY -> S60 / BENCHMARK_READY**.

Fresh transition verification reran the committed D150 Code and D155 Fly
verifiers with zero errors. Frozen Code winner config 17/frontier [9,10,17],
frozen Fly winner config 18, frozen A=MATCHED Fly1/Code9 and B=NOT_MATCHED,
and all result/selection hashes remain unchanged.

Code and Fly are immutable from S60 onward. No LAB-002 deterministic hybrid was
frozen by Protocol V1 or the S40/S50 DEVELOPMENT evidence; S60 therefore does
not authorize inventing a new Code+Fly contestant.

S60 authorizes DEVELOPMENT-only shared-harness and measurement-readiness work:
prove identical permitted canonical row bytes and causal release order, common
runtime/interpreter/parser/guard/logging/isolation boundaries, separate private
policy/quota state, fresh-child one-core execution parity, hard child CPU <=100
ms and peak RSS <=64 MiB, wall/CPU/RSS measurement ordering, timing
qualification, and reproducible source/config/runtime/input/output/logging pins
needed before S70.

Locked seed/salt generation, locked batch/tape generation or inspection, S70
execution, benchmark winner/superiority claims, Code/Fly retuning/reselection,
hybrid rescue, protocol/data changes, real social raw content, FlyWire and A5
work remain prohibited.

Exact next is a separate S60 DEV-only shared-harness/conformance/
measurement-readiness work block. S60 exit requires reproducible evidence,
fresh independent S60 exit review and a separate owner S60 -> S70 decision
before any locked execution.

Source: D156 review and D157 owner journal/checkpoint.


### D-158 S60 Shared Harness Implementation/Conformance — VALIDATED (2026-10-15)

D-158 adds only S60 shared-harness source/test/runner at implementation commit
`3f24f28`. Frozen Code, frozen Fly, Protocol V1 and DEVELOPMENT bytes remain
unchanged.

The harness replays only the already-frozen condition A operating point:
Code config 9 and Fly config 1. Condition B remains NOT_MATCHED. No LAB-002
hybrid is retained or created.

The harness loads DEVELOPMENT tapes only from contestant manifest/observations,
does not read evaluator truth for replay, validates each canonical tape once,
then releases identical raw row bytes to Code/Fly in causal one-row-then-action
order with separate private policy/quota state. The full planned run alternates
AppContainer lanes by episode ordinal so each policy uses each lane 224 times.

Measurement accounting is explicit:
- encoder CPU: process_time_ns;
- encoder wall: perf_counter_ns;
- child CPU: inherited GetProcessTimes launch-through-exit;
- child wall: monotonic launch-through-exit;
- end-to-end CPU: encoder CPU + child CPU;
- end-to-end wall: encoder start through policy child completion;
- peak RSS: whole-child peak working set;
- CPU comparison qualification: at least 20 positive clock steps and positive-
  step GCD <1 ms; otherwise comparative CPU is UNQUALIFIED, not a hard failure.

Clean detached-worktree evidence at exact `3f24f28` passes S60 5/5, S40 12/12,
S50 10/10, D124 22/22, S30 6/6, D150 Code verifier and D155 Fly verifier.
S20 15/15 passed before source freeze. A two-run AppContainer lane-swap smoke
passes identical input/consumed SHA, AppContainer identity, one-core affinity,
no capabilities, hard resource ceilings and lane symmetry. CPU comparison is
correctly UNQUALIFIED.

No full 448-episode S60 DEV readiness run, locked-data access, S70 execution or
winner/superiority claim occurs in D158.

State remains **S60 / BENCHMARK_READY**. Exact next is a precommitted D159
full-448 DEVELOPMENT shared-harness plan referencing `3f24f28`; only after
D159 is committed and pushed may one D160 full DEV readiness run execute.

Source: D158 report, journal, checkpoint, tests and clean smoke evidence.


### D-159 Precommitted S60 Full-DEV Readiness Plan (2026-10-15)

D-159 freezes the one-pass certifying S60 DEVELOPMENT shared-harness run before
any full-run outcome is observed.

The plan pins S60 implementation commit `3f24f28`, D158 evidence commit
`a599fd3`, S60/frozen contestant/isolation source blobs, all five DEVELOPMENT
artifact hashes, frozen D150/D155 result hashes, CPython 3.14.4, hard resource
ceilings and the explicit measurement contract.

The D160 run is fixed at 448 DEVELOPMENT tapes and frozen condition A only:
Code config 9 and Fly config 1. It creates 896 fresh AppContainer children, one
pass only, with no manual rerun, no hybrid and no locked data. Lane assignment
alternates by presentation ordinal for exact 224/224 use of each lane by each
policy.

Every episode must reproduce frozen Code9/Fly1 action hashes, identical
input/consumed tape SHA, AppContainer identity, one-core affinity and hard child
CPU/RSS ceilings. Comparative CPU remains subject to the frozen timer-step
qualification rule; unqualified timing forbids a comparative CPU claim but is
not by itself a hard failure.

Before freeze, run-plan JSON parses, `verify_plan()` passes against current
Git/source/data pins, the D160 result path is absent and no full-run outcome is
observed.

No D160 run, locked data access, S70 execution or winner claim occurs in D159.

State remains **S60 / BENCHMARK_READY**. Exact next is commit/push D159, then
execute exactly one D160 full-448 DEVELOPMENT readiness run. On failure preserve
evidence and do not rerun D159.

Source: D159 report, journal, checkpoint and run plan.


### D-160 Full DEVELOPMENT Shared-Harness Readiness — EXIT CANDIDATE (2026-10-15)

The single D159-authorized certifying S60 run completed all 448 fixed
DEVELOPMENT tapes using frozen condition A only: Code config 9 and Fly config 1.
It executed 896 fresh AppContainer children in one pass with exact 224/224 lane
balance per policy, no manual rerun, no hybrid and no locked data.

Independent D160 verification reconstructs all 448 contestant tape hashes,
checks every frozen Code9/Fly1 action hash, verifies input/consumed SHA parity,
lane assignment, AppContainer identity, one-core affinity, hard CPU/RSS gates,
measurement summary, all five DEVELOPMENT artifact pins, run-log ordering and
the deterministic harness hash. Audit verdict: PASS with zero errors.

Result artifact SHA-256:
`70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab`.
Deterministic harness SHA-256:
`1456a8b20910028417cf481e34ddfe34b7240b61861d176f5cf6293d203ecd58`.

Observed maxima:
- Code/Fly child CPU: 0.078125 s;
- Code/Fly end-to-end CPU: 0.09375 s;
- Code peak RSS: 11,010,048 bytes;
- Fly peak RSS: 11,014,144 bytes.

Hard ceilings pass. CPU-qualified episodes are 0/448 for both policies, so
comparative CPU timing is UNQUALIFIED under the frozen rule and no speed
advantage claim is made.

Frozen Code/Fly remain unchanged. No hybrid, locked seed/salt/data, S70
execution or winner/superiority claim occurs.

**D160 verdict: S60 EXIT CANDIDATE.** State remains
**S60 / BENCHMARK_READY**. Exact next is a fresh independent S60 exit review.
Only after that review accepts the gate may the owner separately authorize
S60 -> S70 / RUNNING and locked execution.

Source: D160 report, journal and manifest evidence.


### D-161 Independent Acceptance of LAB-002 S60 Exit (2026-10-15)

D-161 independently reviews exact committed D160 checkpoint `f9f7ead` from a
fresh detached clean worktree.

The committed D160 verifier returns PASS with zero errors, 448 DEV tapes / 896
fresh AppContainer children, exact 224/224 lane balance per policy, frozen
Code9/Fly1 action-hash replay, input/consumed byte parity, hard CPU/RSS gates,
result SHA-256
`70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab`
and deterministic harness SHA-256
`1456a8b20910028417cf481e34ddfe34b7240b61861d176f5cf6293d203ecd58`.

A separately authored stdlib-only reviewer imports no S60 harness
implementation. It independently recomputes all 448 contestant-visible DEV tape
hashes, all frozen Code9/Fly1 action hashes, alternating lane assignment,
input/consumed SHA parity, AppContainer/one-core/resource gates,
encoder/child/end-to-end CPU arithmetic, encoder/end-to-end wall ordering,
summary maxima, CPU qualification, source/data pins and deterministic harness
hash. Review verdict is PASS with zero errors.

A separate protocol/boundary cross-check confirms the D159 DEV-only S60
purpose, frozen condition A Code9/Fly1 pair, condition B NOT_MATCHED, no hybrid,
no D159->D160 canonical src/scripts/tests/data diff, no change to frozen D150
Code or D155 Fly source/results, and no LAB-002 locked data path.

D160 hard gates remain valid: max encoder CPU 0.015625 s, max Code/Fly child CPU
0.078125 s, max Code/Fly end-to-end CPU 0.09375 s, Code RSS 11,010,048 bytes,
Fly RSS 11,014,144 bytes. CPU-qualified episodes remain 0/448 for both policies,
so comparative CPU remains UNQUALIFIED and no speed advantage claim is made.

**D161 independent decision: ACCEPT S60 EXIT GATE SATISFIED.**
D161 is review-only. State remains **S60 / BENCHMARK_READY** and S70 stays
closed. A separate explicit owner decision is required before
**S60 -> S70 / RUNNING** and before any locked seed/batch generation or locked
execution.

Source: D161 report, journal and manifest evidence.


### D-162 Owner-Accepted D161 and Opened LAB-002 S70 (2026-10-15)

After D161 independently accepted the LAB-002 S60 exit gate, the owner
explicitly replied `เอาเลยลุย`. This accepts D161 and authorizes the canonical
transition **S60 / BENCHMARK_READY -> S70 / RUNNING**.

Fresh transition verification reran committed D150 Code, D155 Fly and D160 S60
verifiers with zero errors. Frozen Code/Fly results, frozen condition A
Code9/Fly1 pair and the S60 shared-harness evidence remain unchanged.

D162 is transition-only. No locked seed, salt, commitment, batch, tape,
controller output or S80 analysis is created in this checkpoint.

After D162 is committed and pushed, S70 authorizes the frozen locked protocol:
generate exactly two independent >=32-byte seed masters and two exactly-32-byte
salts under evaluator-only custody outside Git/shared workspace; publish the two
domain-separated commitments for LAB002-D120-LOCKED-A/B before any locked
generation; commit/push that commitment-only checkpoint and exact frozen
generation/execution pins; then generate exactly two 448-episode locked batches
with no replacement/top-up/outcome selection and execute only frozen condition A
Code9/Fly1 under the frozen S60 harness.

Condition B remains NOT_MATCHED and is not eligible for locked execution.
No Code/Fly/hybrid retuning, frontier recomputation, rematching, locked batch
replacement, S80 inference, real social raw content, FlyWire or A5 work is
authorized.

Locked tape/output/result/log hashes must be sealed before seed/salt reveal.

Source: D161 review and D162 owner journal/checkpoint.


### D-163 S70 Locked Adapter Implementation / Conformance (2026-10-15)

D-163 adds only versioned S70 generation, locked-execution and sealing helpers
at implementation commit `8749d51`. Frozen Protocol V1, S20 generator,
Code/Fly contestants, S60 harness and DEVELOPMENT bytes remain unchanged.

Clean detached-worktree conformance at exact `8749d51` passes S70 5/5:
literal seed-commitment and PRNG-master derivation vectors, fail-closed secret
shape validation, a complete dummy-secret 448-episode locked generation,
frozen pair/leakage quality checks, deterministic regeneration, and public-seal
secret exclusion. Running the S70 materializer with the frozen DEVELOPMENT
master reproduces canonical D135 observation and truth byte hashes exactly.

A real AppContainer DEV-only execution probe on ordinals 0, 1, 223 and 447
retains 256 raw actions/episode and reproduces frozen D150 Code9 and D155 Fly1
action hashes exactly with zero errors. D150, D155 and D160 committed verifiers
also pass from the same clean implementation checkpoint.

No real locked seed, salt, commitment, batch, tape or controller output exists
in D163. State remains **S70 / RUNNING**.

Exact next is D164 commitment-only: generate evaluator secrets outside
Git/shared workspace without echoing secret bytes, publish only the two frozen
commitments and exact S70 source/runtime/frozen-result pins, commit/push D164,
then and only then permit locked batch generation.


### D-164 S70 Real Seed Commitment / Run-Plan Freeze (2026-10-15)

D-164 generates two independent real 32-byte seed masters and two independent
exactly-32-byte salts under evaluator-only external custody. ACL inheritance is
removed and custody is restricted to the local user and SYSTEM. Secret bytes
and derived 64-bit PRNG masters are not printed/read into the conversation and
are absent from Git and contestant context.

Published commitments:
- LAB002-D120-LOCKED-A:
  `62c059b7c8c6032498d48e757a3806105dffb277f1c284aed8b959ac675d2538`
- LAB002-D120-LOCKED-B:
  `78dbe657ae23eb2b84f3ce8056a2aaa3acedc0f9977264609366ff89368e40b7`

A second implementation-based check reads the external custody files and
recomputes both commitments with exact matches, without printing seed/salt/master.

The D164 plan pins implementation commit `8749d51`, D163 evidence
`64f9027`, frozen Protocol/S20/Code/Fly/S60 files/results, CPython 3.14.4,
exact batch IDs and 448-episode counts, no retry/replacement/top-up, condition A
Code9/Fly1 only, B=NOT_MATCHED, one-pass raw-action retention, hard resource and
timer rules, generation seals before execution, and output/analysis-input seals
before secret reveal. `verify_plan()` passes under the pinned runtime.

No locked batch, tape, controller output or S80 analysis exists in D164.
State remains **S70 / RUNNING**.

Exact next: commit/push D164. Only after remote publication may locked A and B
be generated exactly once. Any frozen generation failure is INVALID and must
not be repaired by another seed.


### D-165 S70 Locked A/B Generation Seal (2026-10-15)

After D164 commitments and the frozen S70 plan were committed/pushed, the two
precommitted locked batches were generated exactly once from evaluator-only
external secrets. No retry, replacement, top-up, exclusion or outcome-based
batch selection occurred.

Batch A: 448 episodes / 114,688 rows; visible SHA-256
`3902d93ed8102344ef8d97f6d17d3bb76fbbdd2a34abbd08e48d8983725887d9`;
truth SHA-256
`c4c62df9c997134e6859a868dbae120daa66b523cf0dc1a1c629cc92e7991658`.

Batch B: 448 episodes / 114,688 rows; visible SHA-256
`63e04289e4a03c292ffd818ebcb2ae0a162580ceaaf461f73dbab6a204786138`;
truth SHA-256
`c5c0732ee3f8eece23b424d3dc7c0d87c292dfa64514031670d5569fbc1b8d78`.

Both batches pass 112 pair checks, 112 prefix witnesses, role/family counts and
max one-column nuisance balanced accuracy 0.5.

Independent generation-seal verification reads external custody without
emitting seed/salt/master and confirms commitment matches, visible/truth and
manifest hashes, internal generation hashes/quality, deterministic 448/448
regeneration and distinct A/B bytes with zero errors.

Raw locked data and secrets remain outside Git under evaluator custody. Seed,
salt and derived PRNG master remain unrevealed. Controller execution has not
started.

State remains **S70 / RUNNING**. Exact next: commit/push D165 generation seals,
then execute only frozen condition A Code9/Fly1 exactly once on A and B and seal
raw output hashes before secret reveal.


### D-166 LAB-002 S70 Locked Execution — INVALID HARD CPU CEILING (2026-10-15)

After D165 generation seals were committed/pushed, the first and only
D164-authorized locked condition-A execution attempt began on batch A with
frozen Code9/Fly1.

The attempt failed closed with
`EPISODE_CPU_LIMIT_EXCEEDED:0.109375s` against the frozen per-child hard
ceiling of 0.100000 s. The exception arose from the Code future before an
accepted batch result existed, so the failing policy is frozen Code9.

Protocol V1 classifies any hard resource-ceiling breach as **INVALID**. This is
distinct from coarse/unqualified CPU timing, which only blocks comparative speed
claims.

Atomic-output boundary:
- accepted batch-A run output absent;
- A output seal absent;
- batch B execution not started;
- B output/seal absent;
- no partial scientific controller output accepted.

D164 freezes one-pass-only and manual-rerun-prohibited execution authority.
Therefore that authority is consumed: no same-plan retry, no continuation to B,
no ceiling change and no contestant retuning/replacement is authorized.

D165 locked generation seals remain valid. Seed/salt/derived master material
remains unrevealed. No locked quality, continuation, dominance or winner metric
was computed and S80 remains closed.

State remains **S70 / RUNNING**, incomplete/invalid. Exact next is a fresh
independent D166 failure review without rerunning locked controllers. Any future
execution attempt requires a new explicit owner decision and new versioned
authority; D164 cannot be silently reused.

Source: D166 report, journal and manifest evidence.


### D-167 Independent Acceptance of D166 INVALID Classification (2026-10-15)

D-167 independently reviews exact committed D166 checkpoint `d9345cd`
without rerunning any locked controller.

D167 accepts the numeric 0.109375 s Code9 CPU failure as the preserved process
observation recorded by D166. It independently verifies the frozen rules that
govern that observation:
- D164 one-pass-only = true;
- D164 manual-rerun-prohibited = true;
- frozen child CPU hard ceiling = 0.100 s;
- Protocol V1 states CPU must be <=100 ms/episode;
- Protocol V1 states a hard ceiling breach is INVALID;
- executable isolation pins CPU_LIMIT_SECONDS = 0.100;
- executable isolation has fail-closed CPU checks during sampling and final exit;
- S70 awaits the Code future before the Fly future, consistent with the preserved
  Code9 attribution.

Review verdict is PASS with zero errors.

D165 generation A/B seals remain preserved. D165->D166 has no canonical
src/scripts/tests/data diff. Committed Git contains no accepted A/B action
output, run seal, analysis-input manifest or secret-reveal artifact. No S80
analysis exists.

**D167 independent decision: ACCEPT D166 INVALID CLASSIFICATION.**

D164 execution authority is consumed. Same-plan retry is not authorized, batch B
may not start under D164, the CPU ceiling may not be weakened, contestants may
not be retuned/replaced, secrets remain unrevealed, and S80 remains CLOSED.

Canonical state remains **S70 / RUNNING**, invalid/incomplete.

Exact next is an owner decision:
1. terminate/archive the current S70 run as INVALID; or
2. explicitly authorize a new versioned recovery design/authority, which must be
   reviewed before any further locked execution and cannot silently reuse D164.

Source: D167 report, journal and manifest evidence.


### D-168 Owner-Authorized LAB-002 Protocol V2 Recovery (2026-10-15)

After D167 independently accepted the historical V1/D166 INVALID
classification, the owner explicitly authorized a versioned recovery V2 with a
10-minute hard CPU ceiling while requiring V1/D166/D167 to remain fully
preserved and new rules to be frozen before the next locked run.

Historical Protocol V1 remains immutable and authoritative for its run:
Code9 0.109375 s > 0.100000 s remains INVALID, D164 one-pass authority remains
consumed, and no same-plan retry is permitted.

Authorized V2 minimal amendment:
- target protocol ID: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2;
- child process-CPU validity hard ceiling: 600.0 s/episode;
- peak RSS hard ceiling remains 64 MiB;
- frozen condition A remains Code9/Fly1;
- condition B remains NOT_MATCHED;
- no Code/Fly retuning, reselection, rematching or hybrid;
- causal input/isolation/one-core rules unchanged;
- CPU measurement/qualification/reporting rules unchanged;
- inference/continuation gates unchanged;
- one-pass/no-manual-rerun discipline unchanged;
- per-tick watchdog remains a safety/hang detector, not a scientific latency
  budget.

V2 must use fresh independent commitments and fresh locked A/B batches. V1
locked A/B and V1 secrets are not reused or revealed.

D168 is authorization-only: no V2 freeze, source, secret, commitment, locked
data or controller run is created.

Exact next: formally freeze and independently review Protocol V2 before any V2
locked secret/batch/run.

Source: D168 owner checkpoint and journal.


### D-169 LAB-002 Protocol V2 Recovery Freeze Candidate (2026-10-15)

D-169 freezes `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2` as a minimal recovery
amendment before any V2 secret, commitment, locked batch or controller run.

Historical V1 remains immutable: D166 stays INVALID under its 0.100000 s CPU
ceiling and D164 authority remains consumed.

The sole scientific validity change in V2 is:
- child process-CPU hard ceiling = **600.0 s/episode**.

This is a safety validity ceiling, not a performance target.

Unchanged from V1:
- condition A Code9/Fly1; B=NOT_MATCHED;
- frozen policy source/tuples; no retuning/reselection/rematching/hybrid;
- generator equations/draw addressing/schema/serialization;
- causal input/private state/eight-token quota;
- fresh one-core AppContainer process per policy/episode;
- peak RSS hard ceiling = 64 MiB;
- CPU/wall/RSS measurement and timer qualification;
- inference/continuation gates;
- hard resource breach => INVALID;
- one-pass-only/manual-rerun-prohibited discipline.

The existing 10 s per-tick watchdog remains a fail-closed hang/safety watchdog
and is not a scientific latency budget.

V2 locked custody is fresh and independent:
- batch IDs LAB002-V2-LOCKED-A/B;
- new independent evaluator-only secrets;
- V2-specific commitment and PRNG-master domains;
- commitments before generation;
- fresh A/B generation with no replacement/top-up/outcome selection;
- exact one-pass Code9/Fly1 execution;
- run-output and analysis-input seals before reveal.

V1 A/B and V1 secrets are not reused or revealed.

D169 is a freeze candidate pending fresh independent D170 review. No V2 source,
secret, commitment, batch or run exists at D169.

Source: D169 report/spec/checkpoint/journal.


### D-170 Independent V2 Freeze Review — BLOCKED ON PIN NORMALIZATION (2026-10-15)

D-170 independently reviews the D169 Protocol V2 recovery freeze candidate.

The review accepts:
- owner V2 authority;
- exact allowed change set;
- child CPU hard ceiling 600.0 s;
- RSS hard ceiling 64 MiB;
- frozen Code9/Fly1 pair and B=NOT_MATCHED;
- fresh V2 batch/custody rules;
- preserved historical V1 INVALID state;
- no D168->D169 scientific source/data diff;
- no V2 locked artifact before review.

Activation is blocked because D169 historical tracked-artifact pins used
checkout/worktree bytes. Git EOL normalization makes those pins representation-
dependent and non-portable across clean checkouts.

This is an evidence-normalization blocker only. No scientific V2 rule, policy,
generator, inference rule, custody rule or one-pass rule is rejected.

Exact next: D171 versioned correction to Git-clean committed-blob byte/hash pin
semantics for all historical tracked artifacts, then fresh independent review.

V2 remains inactive; no V2 source, secret, commitment, batch or run exists.

Source: D170 report/checkpoint/tests/review/journal.


### D-171 LAB-002 Protocol V2 Historical Pin Correction (2026-10-15)

D-171 corrects only the historical evidence pin representation blocked by D170.

Every tracked historical artifact in the V2 freeze is now pinned as:
- Git-clean committed blob byte length;
- SHA-256 of Git-clean blob bytes;
- Git blob SHA-1;
- fixed pin commit `2d5c39e`.

Verification must use `git cat-file` / `git rev-parse`, never checkout or
worktree bytes.

Scientific Protocol V2 rules are unchanged from D169:
- child CPU validity ceiling 600.0 s;
- RSS 64 MiB;
- Code9/Fly1 A and B=NOT_MATCHED;
- no retuning/reselection/rematching/hybrid;
- frozen generator/schema/causal/isolation/quota rules;
- measurement and timer qualification unchanged;
- inference/continuation unchanged;
- hard breach INVALID;
- one-pass/no-manual-rerun;
- fresh V2 identities/domains/secrets/batches;
- no V1 reuse/reveal.

D171 creates no V2 implementation, secret, commitment, batch or run.

Exact next: fresh D172 review must prove D169->D171 scientific semantic
equivalence and verify every historical pin from Git-clean blobs before V2
activation.

Source: D171 report/spec/builder/checkpoint/journal.


### D-172 Independent Acceptance of LAB-002 Protocol V2 Freeze (2026-10-15)

D-172 independently reviews exact corrected freeze commit `a3833ec`.

Review verdict: **PASS_ACCEPT_V2_FREEZE**, errors=[].

D172 proves:
- D169 and D171 scientific semantics are identical after removing only
  correction/pin metadata;
- all 8 historical pins verify from Git-clean committed blobs;
- D168 owner authority is valid;
- V2 CPU hard ceiling is 600.0 s;
- RSS hard ceiling is 64 MiB;
- condition A remains Code9/Fly1;
- B remains NOT_MATCHED;
- D170->D171 has no src/scripts/tests/data diff;
- no V2 locked data existed before activation;
- no V2 secret/seed/salt artifact exists in Git.

**Decision:** activate `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2` for recovery
work.

Historical V1/D166/D167 remains immutable and D164 remains consumed.

D172 creates no V2 implementation, secret, commitment, batch or run.

Exact next: implement and conformance-test a versioned V2 execution adapter that
changes only the child CPU hard gate from 0.100 s to 600.0 s while preserving
frozen Code/Fly and S60 mechanics. No V2 locked custody before implementation
review.

Source: D172 report/checkpoint/tests/review/journal.


### D-173 LAB-002 Protocol V2 Implementation/Conformance PASS (2026-10-15)

D-173 implements the active Protocol V2 recovery adapter at source commit
`bd8e607` without modifying frozen historical Code/Fly/S60/S20 files.

The V2 runner scopes the inherited process-CPU validity limit from 0.100 s to
600.0 s only while the V2 runner context is active and restores the historical
0.100 s value on close/failure. Peak RSS remains 64 MiB. The inherited 10 s
per-tick watchdog remains a fail-closed hang/safety watchdog and is not a
scientific latency budget.

Clean detached conformance at `bd8e607` passes 5/5 V2 tests, including fresh
V2 domain/master vectors, full 448-episode dummy generation, public seal
secret-exclusion and scoped CPU-limit restoration.

A full DEV-only replay covers all 448 tapes / 896 fresh AppContainer children:
- Code9 action hashes match frozen D150 448/448;
- Fly1 action hashes match frozen D155 448/448;
- input/consumed parity PASS;
- lane balance 224/224 per policy;
- AppContainer/one-core/RSS gates PASS;
- CPU limit before/inside/after = 0.1 / 600 / 0.1 s;
- max child CPU Code 0.078125 s, Fly 0.0625 s;
- max RSS about 11 MiB;
- replay triplet SHA-256
  `4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`;
- errors=[].

Inherited D150, D155 and D160 verifiers pass from the same clean checkpoint.
CPU timing remains unqualified for comparative claims.

No V2 secret, commitment, locked batch or locked run exists. Historical
V1/D166/D167 remains immutable.

D173 is an implementation/conformance candidate only. Exact next is a fresh
independent D174 implementation review before any V2 locked custody.

Source: D173 report, tests, full DEV replay and checkpoint.


### D-174 Independent Acceptance of LAB-002 Protocol V2 Implementation (2026-10-15)

D-174 independently reviews final committed D173 checkpoint `0246498` from a
fresh detached clean worktree.

The independent reviewer verifies that implementation commit `bd8e607` adds
only new V2 files and does not modify frozen historical V1 Code/Fly/S60/S20/S70
source. Static source audit confirms Protocol V2 CPU validity ceiling 600.0 s,
RSS 64 MiB, scoped CPU-limit set/restore paths and inherited frozen Code9/Fly1
source path.

Without importing the V2 adapter, D174 recomputes the full DEVELOPMENT replay
digest directly from raw contestant DEV tape bytes plus frozen D150 Code9 and
D155 Fly1 per-episode action hashes. Independent SHA-256
`4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`
exactly matches D173.

D173 full replay remains 448 tapes / 896 fresh children with exact action/input
parity and CPU-limit scope 0.1 / 600 / 0.1. Review errors=[].

No V2 secret, commitment, locked batch or locked execution artifact existed at
review time. Historical V1/D166/D167 remains immutable.

**D174 independent decision: ACCEPT V2 IMPLEMENTATION.**

Fresh V2 evaluator commitment-only custody may now begin. Only commitments and
an exact frozen generation/execution plan may enter Git; the commitment
checkpoint must be committed/pushed before any V2 locked generation.

Source: D174 report, reviewer, tests and checkpoint.


### D-175 Protocol V2 Fresh Commitment Freeze (2026-10-15)

After D174 independently accepted the V2 implementation, D175 creates fresh V2
evaluator custody and freezes the exact one-pass locked generation/execution
plan before any V2 locked batch exists.

Two independent 32-byte V2 seed masters and two independent exactly-32-byte
salts were generated with a CSPRNG outside Git/shared workspace. Secret bytes
and derived masters were not emitted. ACL custody is restricted to the local
owner account and SYSTEM.

Published commitments:
- LAB002-V2-LOCKED-A:
  `2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007`
- LAB002-V2-LOCKED-B:
  `07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95`.

Second-pass library verification returned A_match=true and B_match=true.

The frozen D175 plan pins Protocol V2 implementation/frozen evidence, fresh V2
batch IDs and domains, Code9/Fly1 only, B=NOT_MATCHED, exactly 448 episodes per
batch, one-pass/no-manual-rerun, 600 s child CPU, 64 MiB RSS, unchanged timer
qualification, required generation/run/analysis-input seals and no S80 inference
in S70. `verify_plan()` passes under pinned CPython 3.14.4.

Historical V1 D166/D167 remains immutable; V1 batches/secrets are not reused or
revealed.

At D175 no V2 locked batch or controller execution exists.

Exact next: commit/push D175. Only after remote publication may fresh V2 A/B be
generated exactly once and sealed before controller execution.

Source: D175 report, commitments, run plan and checkpoint.


### D-176 Protocol V2 Pre-Generation Manifest-Label Blocker (2026-10-15)

D-176 blocks V2 locked generation before any locked batch is created.

The D175 plan pins V2 implementation `bd8e607`. Pre-generation audit found that
the V2 adapter reuses historical V1 `build_material()`, whose contestant and
evaluator manifests hard-code
`protocol_id=LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`. The V2 public
generation seal would identify the same batch as Protocol V2.

This inconsistent metadata is unacceptable for a V2 locked corpus.

No V2 batch or controller run exists. External custody contains only the D175
secret A/B files. Therefore D175 commitments remain valid and may be retained:
no generation occurred, no outcome was observed and the required correction does
not alter seed/salt commitment or PRNG-master derivation.

**D176 decision: BLOCK D175 PLAN BEFORE GENERATION.**

Exact next is a versioned V2-local correction that sets both materialized
manifest protocol IDs to Protocol V2, adds tests, proves generator/policy bytes
remain otherwise unchanged, passes independent review and freezes a replacement
plan using the same still-secret D175 commitments.

Do not reveal or regenerate the secrets.

Source: D176 report/checkpoint/journal.


### D-177 Protocol V2 Manifest-Label Correction — VALIDATED (2026-10-15)

D-177 corrects only the pre-generation metadata blocker recorded by D176.

Correction commit `c4a241b` leaves inherited generator bytes, truth bytes,
policy behavior, commitment derivation and execution path unchanged. After V1
materialization returns, V2 copies the contestant/evaluator manifests and
changes only their `protocol_id` fields to
`LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2`.

Clean detached validation under pinned CPython 3.14.4:
- V2 tests 6/6 PASS;
- full dummy 448-episode byte/metadata proof PASS;
- visible/truth bytes identical before/after relabel;
- deterministic regeneration 448/448;
- 112 pair checks, nuisance BA 0.5;
- inherited manifest IDs V1/V1, corrected IDs V2/V2;
- all other manifest fields unchanged.

A real DEV AppContainer probe on ordinals 0,1,223,447 reproduces frozen
Code9/Fly1 action hashes and verifies CPU limit scoping 0.1 -> 600 -> 0.1,
one-core/AppContainer/resource parity and errors=[].

No V2 locked batch exists. D175 commitments remain valid and unrevealed.
D175 plan remains blocked because it pins pre-correction implementation
`bd8e607`.

Exact next is a fresh independent D178 review. Only after acceptance may a
replacement V2 one-pass plan reference `c4a241b` and reuse the still-secret
D175 commitments.

Source: D177 report/checkpoint/tests/proofs/journal.


### D-178 Independent Acceptance of D177 V2 Manifest Correction (2026-10-15)

D-178 independently reviews committed D177 checkpoint `3ac3dd5` from a fresh
detached clean checkout.

The review does not use D177's relabel helper as its source of truth. It
regenerates the full deterministic dummy batch using frozen S20 plus historical
V1 materialization, manually applies the expected V2 protocol-label rule and
reproduces D177 visible/truth hashes exactly.

Independent findings:
- source scope is only `src/lab002_s70_v2.py` and its V2 test;
- no post-correction scientific drift through D177 evidence;
- dummy visible/truth hashes match D177;
- inherited labels V1/V1 manually become V2/V2;
- D177 DEV probe hashes match frozen D150 Code9 / D155 Fly1 evidence;
- CPU limit scope remains 0.1 -> 600 -> 0.1;
- D175 commitments remain unchanged and secret;
- no V2 locked batch exists.

Review verdict: **PASS_ACCEPT_D177_CORRECTION**, errors=[].

D175 plan remains blocked because it pins pre-correction source `bd8e607`.

Exact next: freeze a replacement V2 one-pass plan referencing corrected
`c4a241b`, retaining D175 commitments and all D175 scientific/execution rules.
Commit/push that plan before any V2 locked generation.

Source: D178 report/checkpoint/tests/independent review.


### D-179 Replacement Protocol V2 One-Pass Plan Freeze (2026-10-15)

D-179 replaces blocked D175 after D178 independently accepted corrected V2
source `c4a241b`.

The plan is mechanically derived from D175. All scientific, custody, execution
and sealing sections compare equal to D175. Only authority/provenance pins
change:
- implementation commit `bd8e607` -> `c4a241b`;
- D176 blocker, D177 correction and D178 review evidence are pinned.

The still-secret D175 commitments are retained unchanged.

Frozen execution remains Code9/Fly1, B=NOT_MATCHED, fresh V2 A/B, 448 episodes
per batch, one-pass/no-manual-rerun, 600 s CPU, 64 MiB RSS, unchanged timer
qualification, generation seals before execution and run/analysis-input seals
before reveal.

Pinned CPython 3.14.4 `verify_plan()` passes. Plan SHA-256:
`cfdc4ea99c545c8c8fc537e1604e0dbb45e1f4c7566e23915e68ec50ed707df0`.

No V2 locked batch or controller run exists at D179.

Exact next: commit/push D179. Only after remote publication may V2 A/B be
generated exactly once and sealed before controller execution.

Source: D179 report/run-plan/checkpoint/journal.


### D-180 Protocol V2 Locked A/B Generation Seal (2026-10-15)

After D179 replacement plan was committed/pushed, fresh V2 locked batches A and
B were generated exactly once from the retained D175 evaluator commitments and
external secret custody. No retry, replacement, top-up, exclusion or
outcome-based batch choice occurred.

Batch A:
- 448 episodes / 114,688 rows;
- contestant/evaluator manifest protocol = V2/V2;
- visible SHA-256
  `d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830`;
- truth SHA-256
  `e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712`.

Batch B:
- 448 episodes / 114,688 rows;
- contestant/evaluator manifest protocol = V2/V2;
- visible SHA-256
  `3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d`;
- truth SHA-256
  `688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff`.

Each batch has 112 pair checks and max nuisance balanced accuracy 0.5.
Independent external-custody verification confirms commitments, visible/truth
bytes, manifest hashes, internal generation hashes/quality, deterministic
generation evidence and distinct A/B outputs with errors=[].

Secret bytes and derived masters were not emitted. Raw locked data remains
external evaluator-only. Controller execution has not started and S80 remains
closed.

Exact next: commit/push D180. Only after remote publication may frozen
Code9/Fly1 execute exactly once on V2 A and once on V2 B under D179. Seal raw
run-output hashes and analysis-input manifest before reveal.

Source: D180 report, seals, verification, checkpoint and journal.


### D-181 Protocol V2 Locked A/B Execution + Analysis-Input Seal (2026-10-15)

Under committed D179 authority and sealed D180 generation, frozen condition A
Code9/Fly1 completed exactly one scientific controller execution on each fresh
V2 locked batch A and B.

Public run-output seals:
- A SHA-256 e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b
- B SHA-256 a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f

The S70 analysis-input manifest is sealed at
de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2.

Independent D181 verification checks contestant-visible locked tape hashes,
448 ordinals/batch, action-trace bytes/hashes, exact lane rule,
input/consumed SHA parity, AppContainer/one-core isolation, hard 600 s CPU /
64 MiB RSS limits, run-seal resource summaries and analysis-input sealing.
Verdict PASS, errors=[].

The verifier reads no evaluator truth content and computes no locked
recall/route/continuation/dominance/winner metric.

A B-side CLI invocation first failed at Python import because an unnecessary
PYTHONPATH override caused script/library name shadowing. That failure occurred
before verify_plan/controller startup and produced no raw output/seal/failure
artifact. It is preserved as a non-scientific pre-controller invocation event
and did not consume B scientific one-pass authority. The subsequent one and
only B controller execution completed successfully.

CPU-qualified episodes remain 0/448 for both policies in both batches, so
comparative CPU remains UNQUALIFIED and no speed advantage claim is made.

Raw locked data and raw action/resource traces remain evaluator-only outside
Git. Secrets remain unrevealed. S80 remains closed.

Exact next: commit/push D181 and perform a fresh independent D182 review. Only
after D182 accepts the sealed execution may V2 seed/salt reveal occur.

Source: D181 report, journal and manifest evidence.


### D-182 Independent Acceptance of D181 Protocol V2 Sealed Execution (2026-10-15)

D-182 independently reviews exact committed D181 checkpoint `21c21de` from a
fresh detached clean worktree.

The committed D181 verifier rerun returns PASS with zero errors. A separate
stdlib-only reviewer, without importing the D181 verifier or runner, independently
recomputes both external raw output hashes, all 448 contestant-visible tape/action/
resource rows per batch, alternating lane assignment, input/consumed parity,
AppContainer/one-core execution, 600 s CPU / 64 MiB RSS gates, run-seal resource
summaries and the analysis-input manifest bytes/hash.

Independent verdict: PASS_ACCEPT_D181_SEALED_EXECUTION, errors=[].

Frozen hashes remain:
- A raw output e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b
- B raw output a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f
- analysis-input de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2

D182 independently accepts the preserved B-side pre-controller ImportError as a
non-scientific invocation event: no controller/raw output/seal existed for that
event; the subsequent B controller run is the single scientific B execution.

No evaluator truth content is read, no locked quality metric is computed, no
D180->D181 canonical src/scripts/tests/data diff exists, and no secret-reveal
artifact is tracked. CPU comparison remains UNQUALIFIED.

Protocol V2 post-seal reveal prerequisites are therefore independently satisfied.

**D182 decision: ACCEPT D181 sealed execution.**

After D182 is committed/pushed, V2 seed/salt reveal plus deterministic regeneration
is authorized for reproducibility only. S80 inference remains CLOSED.

Source: D182 report, journal and manifest evidence.


### D-183 Protocol V2 Post-Seal Reveal and Deterministic Regeneration (2026-10-15)

D-183 follows committed D182 reveal authority `89c4769`.

The retained D175 V2 seed/salt material is intentionally published only after:
1. D180 generation hashes were sealed;
2. D181 A/B run-output hashes were sealed;
3. D181 analysis-input manifest hash was sealed;
4. D182 independently accepted the sealed execution.

Public reveal SHA-256:
`b6d1a5f7e23a43dc62439135d065283fa8841a5b07b0f535b4b28d591f2c5f53`.

Commitments and derived PRNG masters recompute exactly. Deterministic regeneration
from the public reveal reproduces the already-sealed D180 hashes:
- A visible d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830
- A truth e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712
- B visible 3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d
- B truth 688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff

Reveal verification verdict is PASS_REVEAL_AND_REGENERATION with zero errors.
No controller rerun, locked quality metric or S80 inference occurs. Historical V1
secrets remain unrevealed and unused.

State remains **S70 / RUNNING**. Exact next is fresh independent D184 review of
D183 reveal/reproducibility. S80 remains CLOSED until that review and a separate
lifecycle decision.

Source: D183 report, reveal, verification, checkpoint and journal.


### D-184 Independent Acceptance of Protocol V2 S70 Exit (2026-10-15)

D-184 independently reviews exact committed D183 checkpoint `fe55385` from a
fresh detached clean worktree.

Without importing the D183 verifier or V2 adapter, D184 uses stdlib plus the
frozen S20 generator to recompute the public D183 reveal:
- both V2 commitments;
- both 64-bit PRNG masters;
- all 448 episodes per batch;
- presentation order;
- contestant-visible bytes;
- evaluator truth sidecars;
- deterministic repeat tape hashes.

All regenerated hashes exactly match D180 pre-sealed A/B visible/truth hashes.
A/B seeds, salts and derived masters are distinct. Review verdict:
PASS_ACCEPT_D183_REVEAL_REPRODUCIBILITY, errors=[].

D182->D183 has no canonical src/scripts/tests/data diff. Review worktree is
clean. No controller rerun, locked quality metric or S80 inference occurs.
Historical V1/D166/D167 remains unchanged and V1 secrets remain unrevealed.

**D184 independent decision: ACCEPT S70 EXIT GATE SATISFIED.**

D184 is review-only. State remains **S70 / RUNNING** and S80 stays closed.
A separate explicit owner decision is required before
**S70 -> S80 / ANALYZING** and before any locked recall/route/bootstrap/
continuation/dominance/winner analysis.

Source: D184 report, journal and manifest evidence.

### D-185 Owner-Accepted D184 and Opened LAB-002 S80 (2026-10-15)

After D184 independently accepted the Protocol V2 S70 exit gate, the owner
explicitly replied `โอเคงั้นต่อ s80 เลย`. This accepts D184 and authorizes the
canonical transition **S70 / RUNNING -> S80 / ANALYZING**.

D185 is transition-only. No controller rerun, batch regeneration, Code/Fly
change, locked recall/route metric, bootstrap, continuation, dominance or winner
analysis occurs inside this checkpoint.

After D185 is committed and pushed, S80 may analyze only the already sealed
Protocol V2 evidence bound by D181/D183/D184. The analysis must preserve frozen
condition A Code9/Fly1, condition B NOT_MATCHED, the V1 section 5 inference
contract retained by V2, the fixed addressed bootstrap and all predeclared
family/continuation gates.

Protocol V2 resource validity remains 600 seconds child CPU and 64 MiB peak RSS.
Comparative CPU remains unqualified when the frozen timer qualification rule
fails; that blocks CPU-speed advantage claims but is not itself a validity
failure.

No controller rerun, batch regeneration/replacement, retuning, reselection,
rematching, B promotion, post-hoc metric/threshold change or S90 transition is
authorized. S90 remains closed until the S80 analysis is frozen and independently
reviewed.

Source: D184 review plus D185 owner journal/checkpoint.


### D-186 Protocol V2 S80 Locked Analysis (2026-10-15)

Under D185 S80 authority, D186 analyzes only the sealed Protocol V2 locked
evidence. Exact D180 visible/truth and D181 action/resource hashes reproduce.
No controller rerun, regeneration, retuning, reselection or rematching occurs.

A and B each show Fly-minus-Code recall = -1/7. Pooled Code recall is 113/224,
Fly recall 81/224, and the fixed 10,000-draw 95% CI is [-1/7,-1/7]. Fly pooled
route fraction is 618/229376 versus Code 1248/229376, a 105/208 relative
reduction.

F4 is Code 32/32 versus Fly 0/32 and fails the predeclared family guard.
Condition A therefore fails. Condition B remains frozen NOT_MATCHED and cannot
be upgraded. CODE_DOMINATES is not established because Code also routes more on
A and B is not a matched operating point.

The frozen valid continuation disposition is **INCONCLUSIVE**. Hard V2 resource
gates pass; CPU comparison remains UNQUALIFIED.

D186 remains **S80 / ANALYZING**. A fresh independent review of the exact
committed D186 analysis is required before any S90 transition.

Source: D186 report, analysis, tests, checkpoint and journal.


### D-187 Independent D186 S80 Review — BLOCKED on EOL Pin (2026-10-15)

Fresh independent stdlib recomputation from exact D186 commit d96938c
reproduces all scientific metrics, bootstrap evidence, family guards and the
INCONCLUSIVE continuation disposition with scientific_errors=[].

D187 nevertheless blocks S80 exit because D186's raw analysis.json SHA was
recorded from LF bytes without pinning checkout EOL. The committed blob/canonical
JSON SHA is 050c9d...5079c, while a fresh Windows worktree checks out CRLF bytes
with SHA 65152c...b64e5.

This is an artifact reproducibility defect only. No scientific result is
rejected or changed. S80 remains active and S90 remains closed.

Exact next: narrow versioned LF/EOL byte-pin correction, then fresh independent
review. No controller rerun, regeneration, retuning or rematching is authorized.


### D-188 D186 S80 Analysis Checkout-EOL Pin Correction (2026-10-15)

D188 fixes only the D187 artifact reproducibility blocker by pinning the exact
D186 analysis JSON path to text eol=lf in .gitattributes.

Scientific analysis is unchanged: INCONCLUSIVE remains the frozen D186 result.
No controller rerun, generation, retuning, reselection or rematching occurs.

S80 remains ANALYZING. A fresh independent review of the exact committed D188
checkpoint is required before S80 exit or any S90 transition.


### D-189 Independent Acceptance of Corrected Protocol V2 S80 Analysis (2026-10-15)

D189 independently reviews exact committed D188 checkpoint 200d4a5 from a fresh
detached clean worktree. The D187 checkout-EOL blocker is closed and the D186
analysis file reproduces the frozen SHA 050c9d...5079c in worktree, Git blob and
canonical JSON.

Independent stdlib scoring/bootstrap reproduces the full D186 analysis with
scientific_errors=[] and errors=[]. The continuation disposition remains
INCONCLUSIVE.

**D189 independent decision: ACCEPT S80 EXIT EVIDENCE SATISFIED.**

D189 is review-only. State remains **S80 / ANALYZING** and S90 stays closed.
A separate explicit owner decision is required before
**S80 -> S90 / DECISION**.

No controller rerun, regeneration, retuning, rematching or new inference is
authorized.


### D-190 Owner-Accepted D189 and Opened LAB-002 S90 (2026-10-16)

The owner replied เอาสิ after D189 accepted S80 exit evidence and after the
proposed new-protocol direction was explained. This authorizes the canonical
transition **S80 / ANALYZING -> S90 / DECISION**.

D190 is transition-only. Protocol V2 remains immutable; no retuning, rematching,
controller rerun, new benchmark, pilot or new protocol implementation occurs.

S90 may decide ship/pilot, redesign as a new protocol, or stop. Material redesign
requires return to S10 before implementation. V2 locked outcomes may motivate a
new hypothesis but cannot be tuning data for that new protocol.


### D-191 LAB-002 S90 Decision — REDESIGN_AS_NEW_PROTOCOL (2026-10-16)

S90 selects redesign rather than pilot or stop. Protocol V2 remains immutable and
its INCONCLUSIVE result is preserved.

The next hypothesis is a dual-path Fly-inspired radar: conservative low-ROUTE
primary behavior plus a separate fast emergency/sudden-change path with fixed
pre-locked arbitration. V2 locked outcomes may motivate the hypothesis but may
not tune the new protocol.

D191 itself does not reopen S10 or implement V3. A separate lifecycle transition
back to S10 is required before any new protocol design can proceed to
implementation.


### D-192 LAB-002 Returns S90 -> S10 for Protocol V3 Redesign (2026-10-16)

Following D191's REDESIGN_AS_NEW_PROTOCOL decision, LAB-002 returns to
**S10 / LAB_READY** before any material implementation change.

Active protocol status is
**LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT / UNFROZEN**.

The new hypothesis is a conservative low-ROUTE Fly primary path plus a small
causal emergency/transient path with fixed arbitration and common quota.
Historical V2 locked evidence is prohibited for V3 tuning; fresh DEV and locked
material are required.

D192 opens design work only. S20 remains closed until a complete V3 S10 contract
is frozen and independently accepted.
