# A5 Protocol Candidate V1

Date: 2026-10-04. Decision checkpoint: D-072. Status: **PROPOSED FOR OWNER/GPT
FREEZE REVIEW; NOT FROZEN; S10**. No implementation or experiment execution is
authorized by this document. It supersedes provisional A5 settings only upon
explicit protocol approval; D-070/D-071 history remains intact.

## Decision requested and scope

Owner/GPT has approved the **meaning** of `A5-Fly-AL2020` in principle: a published
Drosophila circuit-derived reduced model. This is neither a FlyWire/connectome
simulation, a claim that every LN1→PN modeling assumption is biologically exact,
nor the old LPLC2→DNp01 v3.1 path. A5 characterizes structured sensory controllers;
it cannot establish semantic news deduplication. `A5-Engineered` is separate and
not an implicit contestant. Luna and the Code/EventGraph angle route stay paused.

Proposed comparison: `A5-Fly-AL2020-PN24-V1` versus
`A5-Code-Adaptive24-V1`, with one common encoder, clock and attention scheduler.
Hypothesis: AL negative-image dynamics can suppress repeated observable sensory
patterns while preserving responses to observable changes and recovering during
known silence, within common budgets. The null includes strong Code matching or
dominating Fly. A valid unfavorable result is a reason to stop, not tune the arena.

Approval must explicitly scope the first S20 transition to **this A5 protocol**.
The D-070 semantic Dedup/Novelty arena B remains S10/unfrozen separately; approval
of A5 does not freeze B or authorize its implementation. This scope clarification
is necessary because D-070's original gate mentions both arenas.

## Evidence and engineering attribution

| Layer | Basis | What it does not establish |
|---|---|---|
| Biology | [Das et al. 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3169145/): olfactory habituation, specificity/recovery and inhibitory LN involvement | Numerical alpha/beta, this normalization, or exact per-tick LN1→PN law |
| Published dynamics | [Shen, Dasgupta & Navlakha 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7275754/), [author PDF](https://navlakhalab.net/pubs/pnas2020.pdf): rectified PN response and negative-image recurrence | Wall-clock biological seconds, semantic materiality or newsroom utility |
| Inspected source | [author commit daf4cc9](https://github.com/aspen-shen/Habituation-as-a-neural-algorithm-for-online-odor-discrimination/tree/daf4cc9a02d87d4293ccb2a77cdaf85b328325dd) | Notebook/figure reproduction, redistribution license or validated local runtime |
| Engineering | Synthetic 24-channel input, integer normalization, clock, scalar readout, threshold, requests, scheduler, Code, labels, budgets and gates below | Additional biological evidence |

The detailed source audit and snapshot hashes are in
[D-071 proposal](A5_FLY_CONTESTANT_RESEARCH_V1.md). Source was read, not executed.
This edition independently implements the published PN subsystem later; it does
not vendor author code or require the absent Hallem CSV. No new adaptation,
episode memory, actor cache, task novelty rule, surprise reset or learned encoder
is allowed in Fly. Published parameters precede this benchmark, not its results.

## 1. Representation and observability

### Exact contestant-facing SensoryEventV1-A5 payload

This is an A5-specific wire edition, not a claim that the historical market schema
has already been changed. A tick is one UTF-8 JSON line, no BOM, LF terminator,
no spaces, keys in precisely `v,k,kind,q` order, unsigned decimal integers with
no leading zeroes. Exact example for the first six channels active:

`{"v":1,"k":0,"kind":"OBS","q":[40000000,40000000,40000000,40000000,40000000,40000000,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]}`

Normative fields:

| Field | Allowed values |
|---|---|
| `v` | integer 1 |
| `k` | consecutive integer 0..1023 within a run |
| `kind` | `OBS`, `SILENCE`, or `UNKNOWN` |
| `q` | OBS: exactly 24 integers 0..240000000; SILENCE: exactly 24 zeroes; UNKNOWN: JSON null |

For nondegenerate OBS, sum(q)=240000000. Degenerate OBS has all zeroes and remains
OBS, not SILENCE. No optional keys, IDs, labels, raw amplitude, family/split names,
repetition counts, model hints, episode keys or arrival timestamps enter the
contestant. k provides clock order only; neither contestant may branch on a
known trial schedule, seed or family. Each process receives the identical stored
line bytes in identical order; equality is checked by whole-stream SHA-256 and
per-tick byte comparison before controller execution. One common decoder yields
binary64 `s_i=q_i/1000000`; neither path has a private encoder.

### Pre/post normalization boundary

The input builder alone sees raw nonnegative integer channel exposures `u_i`.
For each known bin, sum all its event vectors componentwise without clipping.
Events have 24 integer components 0..1000000, at most 64 events/bin. Subtract the
bin vector's minimum: `a_i=u_i-min(u)`, `A=sum(a)`. If A=0, encode q=0. Otherwise
compute exact integer fractions `z_i=240000000*a_i/A`; take floors, distribute
the remaining units to the largest fractional remainders, ties by channel index
ascending. Thus the mean is exactly 10 after decoding up to binary64 rounding.
No centering/scaling/history is done after this boundary except division by 1e6.

This is the declared engineering implementation of the inspected source's
per-vector minimum subtraction/fixed mean. Quantization is at 1e-6 PN input
units. Both controllers see only the post-normalization vector; magnitude or
minimum information is deliberately unavailable to both. Their persistent
state starts downstream of this shared boundary. Raw vectors and annotations
are evaluator-only evidence and must never enter runtime logs accessible to a
controller or the shared scheduler.

### Labels that respect permitted information

Materiality here is numeric sensory change, not semantic relevance. Define
`D(p,q)=sum_i(abs(p_i-q_i))/(24*1000000)` on the transmitted integers.
Observable material change requires D>=2 between the old and new stationary
regime prototypes. Repetition means the same transmitted prototype; bounded
nuisance means D<=0.25 from that prototype. 0.25<D<2 is an explicitly ambiguous
materiality band, excluded from binary controller quality and counted separately.
The prototypes are the actual encoded vectors present in that run's observable
history, not hidden actor/event identities. Stable repeat/nuisance scoring begins
only after 128 consecutive known OBS ticks in that regime. The evaluator checks
the 128-tick context and prototype distances; it may not silently apply a raw
label contradicted by q. Initial presentation and known-gap reappearance are
separate classes, not semantic MATERIAL_CHANGE.

Raw materiality is an ancillary audit: mean absolute raw difference divided by
the old raw mean >=0.20 (old mean zero: any nonzero new vector is raw-change).
Raw material changes with D=0 are `REPRESENTATION_LOSS`; those with 0<D<2 are
`REPRESENTATION_AMBIGUOUS`. Uniform vectors are additionally `DEGENERATE_ENCODING`.
These flags contribute to representation coverage/raw task audit, never silently
to controller FN. Nondegenerate aliases such as F05 still have observable
repetition targets identical to any other identical q history; the raw-loss flag
does not alter that primary judgment. Fully degenerate F13 is representation-only
and excluded from controller quality denominators. A change with D>=2 is controller-material regardless of raw
materiality. Report raw material counts, observable counts, lost/ambiguous counts
and raw change delivery rates including losses. A5 cannot claim sensitivity to
absolute amplitude from this payload; that limitation applies to both contestants.

For each onset, retain the old/new raw and encoded prototypes, D, label rationale
and an allowed-input history hash. Identical allowed histories must yield identical
controller-target judgments. Conflicting raw judgments on the same allowed bytes
are representation ambiguity, never model error. All family members stay in the
ledger even when their binary controller denominator is zero.

## 2. Clock, silence, arrival and unknowns

One recurrence tick is one fully observed synthetic interval `[k,k+1)` of width
**1 protocol time unit**, followed by exactly one controller update. The unit is
not an empirically fitted biological second. An event contributes a pulse to its
bin only, with no automatic hold into later bins and no 50 private notebook
exposures. Finalize at the right boundary. Every bin is delivered, including
known absence; delivery batching may not skip, merge or multiply recurrence ticks.

- OBS: known exposure, one update using its s, including degenerate s=0.
- SILENCE: the sensor certifies complete coverage and no events; s=0, one update.
- UNKNOWN: coverage is incomplete/measurement missing, q=null. Never synthesize
  zero input, run recovery, impute a value or reset the controller.

A shared reliability guard marks a run's history tainted at its first UNKNOWN.
Both contestants then output ABSTAIN, perform no further numeric updates and
remain quarantined until the **already scheduled end-of-run reset**. The suffix
is `UNKNOWN_HISTORY`, not controller error or known recovery. The known prefix
is scored normally. Guard state/cost is common and separately reported. This
conservative guard is infrastructure, not an AL adaptation mechanism. Future
known observations in that suffix are retained for coverage accounting; they do
not magically make the lost state reconstructible. No data-dependent new run is
started. This missing-data policy limits applicability and must be reported.

Irregular arrivals affect the builder only through fixed bins. Jitter wholly
inside a bin must produce identical payload and outputs. Crossing a bin boundary
changes a known exposure/silence sequence and is a different stimulus history,
not permission to change the recovery law. Late records after a bin closes make
that bin UNKNOWN, not a retroactive correction. Missing coverage takes precedence
over any records received. Absence is inferred only with complete coverage.

Request latency is the count of tick boundaries from an observable onset to the
first request, inclusive offset 0 for the onset tick. Detection deadline is offsets
0..3. Delivery latency uses the first granted request in the same four-tick window.
No wall-clock inference time is converted into plasticity ticks. CPU milliseconds
are a separate measured quantity. Recovery intervals are exactly g SILENCE
updates; UNKNOWN_HISTORY never contributes g or a recovery score.

## 3. Exact A5-Fly-AL2020 execution edition

Main path: shared s -> PN24 negative image -> scalar engineering response ->
threshold request. Single normalized inhibitory LN drive is represented by 1.
KC stage is **OFF in V1**: no KC matrix, tag, sparsification or computation in
the main process or CPU/latency measurement. PN diagnostics suffice. A future KC
study must be separately versioned; it cannot change V1 routing or cost accounting.
V1 is an explicitly named PN subsystem edition, not full notebook reproduction.

Initialization at each independent run: 24 binary64 weights w=+0.0, guard clear,
no other numeric persistent Fly state. Constants: alpha=0.05, beta=0.01, parsed
as nearest binary64 decimal values. On each known tick, using the entire old w:

1. For i=0..23, `x_i=max(s_i-w_i,0.0)`; equality produces +0.0.
2. Sum x left-to-right in ascending channel order, starting +0.0.
   `r=sum(x)/240.0`, measured **before weight update**.
3. Request is `kind==OBS and r>theta_F`. Equality does not request. SILENCE
   never requests, but still updates. No hysteresis, timers or recovery trigger.
4. For each channel, separately round binary64 intermediates:
   `decayed=(1.0-beta)*old_w_i`; `increment=alpha*x_i`;
   `new_w_i=decayed+increment`. Install all new weights after all x are computed.

No fused multiply-add, reassociation, reduced precision or nondeterministic
parallel reduction. Round-to-nearest/ties-to-even binary64; no silent clamp or
repair. Signed zero in diagnostic serialization is canonicalized to +0.0.
Expected bounds are 0<=w_i<=240, 0<=x_i<=240, 0<=r<=1 for valid input, with
1e-10 diagnostic tolerance; NaN/Inf or larger excursions are numerical failure.
One global w, no per-pattern banks. Requests, grants/denials and labels never
affect the update. Reset only before k=0 of each predefined independent run.

Analytic checks for later S50 conformance, not results of this session:
constant s has w*=alpha/(alpha+beta)*s=(5/6)s and x*=s/6; g known zero-input
updates give `w_after=(0.99)^g*w_before` in exact arithmetic. Finite-precision
checks must compare the declared sequential recurrence, not demand symbolic
bit equality. Different-input response, old-input recovery and global surprise
dishabituation are distinct. This edition has no global surprise reset.

Engineering theta_F is selected once by section 6 on dev only. r and theta are
not measured MBON biology. Record x, r and w diagnostics outside the controller;
logging is not feedback. No PN output scaling beyond r, adaptation trace,
task-specific novelty rule, episode memory or label-driven tuning may be added.

## 4. Bounded strong Code edition

Code is allowed signed/two-sided temporal change detection. V1 combines per-channel
slow mean b, fast mean f, variance v and leaky positive/negative CUSUM P,N.
Five 24-vectors, all binary64: b=f=P=N=0, v=1 at run start. One independent dev
selection over this predeclared 32-member Cartesian grid:

`lambda_b in {0.01,0.05}; lambda_f in {0.10,0.30};`
`lambda_v in {0.01,0.05}; rho in {0.90,0.99}; kappa in {0.25,0.50}`.

On every known tick, with old arrays:

- `d_i=s_i-b_i`, `z_i=d_i/sqrt(v_i+1.0)`.
- `Pnew_i=max(0.0,rho*P_i+z_i-kappa)`;
  `Nnew_i=max(0.0,rho*N_i-z_i-kappa)`.
- Pre-update score c is the maximum of `mean(abs(d))/10`, `mean(abs(z))`,
  `mean(abs(f-b))/10`, and `max_i(max(Pnew_i,Nnew_i))/8`.
- Request iff OBS and `c>theta_C`. No request on SILENCE.
- Simultaneously install `bnew=b+lambda_b*d`,
  `fnew=f+lambda_f*(s-f)`, `vnew=v+lambda_v*(d*d-v)`, Pnew, Nnew.

Order of channel sums, binary64 arithmetic, no FMA, guard/reset and no-feedback
rules match Fly. Each written binary operation rounds once; sqrt is binary64
correctly rounded. No clipping. Bounds: means 0..240, variance 0..57600,
CUSUM 0..24000 and score 0..1000000, tolerance 1e-8; violations fail numeric
safety. Input history is represented only by these states, with no raw data,
future access, family/schedule rules or episode cache. This is an engineering
baseline, not biological evidence. Resource ceilings constrain both equally;
identical state counts or a one-sided Code restriction are not required.

## 5. Frozen dataset recipe and unfavorable families

These are synthetic component exposures, not odors/news evidence. No dataset is
generated now. The following complete declarative recipe is proposed for freeze;
S20 generates and seals bytes/labels without changing it. Each run is 1024 ticks,
starts from a scheduled reset, and has a single event per OBS bin. Default arrival
time is k+0.5. SILENCE has zero events/complete coverage; UNKNOWN is explicit.

Deterministic draws: SHA-256 of UTF-8
`A5-PCV1/{split}/{family}/{run}/{name}/{counter}`, with literal slash delimiters,
split `dev` or `locked`, family `F01`..`F13`, decimal run/counter without padding.
`U(m)` is the first eight digest bytes as an unsigned big-endian integer modulo m.
Shuffle channels 0..23 by descending Fisher-Yates i=23..1, swapping i with U(i+1),
name `perm`, counter i. Call the resulting permutation p. `tau=256+U(128)`, name
`tau`, counter 0. This tiny modulo bias is accepted and identical for both.

A has raw amplitude 1000 on p[0:6], zero elsewhere; B on p[6:12]; C on p[12:18].
Array slice endpoints are exclusive. Default trial: A before tau, probe V on
`[tau,tau+192)`, then A to tick 1023. All changes are right-boundary aligned.

| Family | Exact probe/history variation | Required accounting |
|---|---|---|
| F01 repetition | V=A, no actual change | Habituation, stable requests, initialization |
| F02 disjoint change | V=B | Two observable onsets, including return A |
| F03 decrease | V=A with p[0:3] amplitudes 250 | Two-sided decreases retained, normalize redistribution disclosed |
| F04 relative amplitude increase | V=A with p[0:3] amplitudes 2000 | Observable relative gain, both onsets |
| F05 absolute amplitude | V=2A | Raw change, exact encoded alias; representation loss, no hidden FN |
| F06 high overlap | V active on p[0:5] and p[6], amplitudes 1000 | Five/six overlap; both onsets |
| F07 mixture | V=A+B | Overlap/competition; both onsets |
| F08 nuisance | Within probe, each A-active channel is 1000+10*(2*U(2)-1), name `noise`, counter `24*k+i`; other channels zero | D from encoded A <=0.25 required; nuisance leakage, no material onset |
| F09 gaps | g=(1,16,64,256)[run modulo 4]; A before tau, g SILENCE ticks, A afterwards | Gap-dependent intrinsic recovery and reappearance routing, not semantic novelty |
| F10 interference | A before tau, B for 64 ticks, C for 64 ticks, A afterwards | Three material onsets, including old-cue return after interference; no surprise reset |
| F11 irregular arrivals | F06 recipe; paired variant event times k+(100000+U(800001))/1000000, name `jitter`, counter k | Same bins/bytes as regular; exact clock/output invariance |
| F12 missing | A before tau; UNKNOWN at tau; B at tau+1..tau+64 inclusive; then A | Prefix scored; ABSTAIN/quarantine for entire suffix, coverage loss retained |
| F13 uniform/degenerate | Raw all-channel 1000 baseline, all-channel 2000 probe, baseline after probe | Degenerate normalization, raw material aliases; no invented zero-input silence |

After normalization, audit D for all transitions; label observable onset only if
D>=2. No family may be removed or its D definition changed after observing a
controller. F05/F13 remain mandatory representation tests with zero observable
material denominator. The declared family construction, not either contestant's
response, determines targets. Audit exact-byte collisions across labels/history.

Splits: dev runs 0..23 per family; locked runs 0..63 per family, independently
namespaced. Thus dev has 312 primary runs and locked 832, plus one extra F11
jitter member per run (24 dev/64 locked). F11 regular member contributes quality
once; its twin is invariance evidence, not double-weighted quality. No seed search,
discard/replacement of hard examples, family exclusion or raw-value tuning.
All seeds/recipes are public protocol information; contestants cannot read the
generator, run ID or split at runtime. This is a locked synthetic evaluation,
not a blind human gold set or distribution-wide generalization proof.

Before any calibration: independently validate generated payload/label/schema,
pin generator/validator hashes and per-stream SHA-256, seal the split registry.
Locked streams and labels are inaccessible to calibration code; schema inspection
and label validation at S30 may not become optimization feedback. Any invalid
recipe instance blocks the version; do not silently substitute a different seed.
S60 conformance/dry-run uses dev only; locked controller execution begins at S70.

## 6. Single dev/calibration cycle

Freeze the 32 Code configurations and Fly alpha/beta first. Run each on dev only,
without a threshold affecting state. For each score sequence, construct threshold
candidates {0, maxscore+1} plus the 128 observed order statistics at indices
`floor(j*(M-1)/127)` for j=0..127, ascending sorted scores over all known,
nonquarantined OBS dev ticks, retaining duplicates only once. The upper threshold
is finite, not Inf. Each controller/config gets this same selection procedure.

For each threshold calculate dev onset recall R (first request offsets 0..3;
macro-average F02,F03,F04,F06,F07,F10,F11), deadline delivery recall L under
the fixed section 7 scheduler on those same families, and stable false request rate Q
(macro-average F01,F02,F03,F04,F05,F06,F07,F08,F09,F10,F11,F12; only eligible stable
repeat/nuisance ticks). Score `J=(R+L+1-Q)/3`. Prefer candidates with R>=0.90,
L>=0.80 and Q<=0.05; maximize J among them. If none qualifies, maximize J over all and mark
CALIBRATION_UNQUALIFIED. Do not fabricate feasibility or add a second cycle.
Tie order: lower Q, higher L, higher R, higher threshold, then lexicographically ascending
Code parameter tuple `(lambda_b,lambda_f,lambda_v,rho,kappa)`.

Select Code solely from its own dev evidence; select Fly threshold independently.
Do not weaken Code based on Fly, change Fly parameters, or select their pair for
a favorable difference. Emit all searched configurations/objectives, selected
parameters/theta and immutable config/source/runtime hashes. Calibration failure
does not excuse dropping unfavorable families; execution may characterize failure
if later authorized, but cannot claim the safety gate passed. A stronger/new Code,
new readout or extra calibration is V2 and requires fresh paired evaluation.

State sequencing: S20 harness/acquisition; S30 data validation; S40 Code dev
selection/freeze; S50 independently implement PN and dev-only threshold selection;
S60 conformance; S70 locked execution; S80 analysis; S90 decision. No Luna/LLM
baseline is required under D-070. These stages are future permissions, not granted
by preparing this candidate.

## 7. Intrinsic response -> request -> delivery metrics

Retain separate per-tick records: validity/guard, x/r or Code c, pre-budget request,
grant/denial, actual delivery and controller processing time. Emitter logs may not
feed a contestant. Never infer intrinsic success from scheduler outcomes alone.
Numeric diagnostics use exact binary64 hexadecimal strings (`float.hex`), including
explicit w_before/w_after; missing diagnostics are null. The deterministic quality
record excludes CPU/wall timestamps; these reside in a separate timing record.
Quality repeat/jitter equality means all intrinsic states, scores, decisions and
delivery records, not nondeterministic measurement timestamps.

Intrinsic: per-family score traces; initial response; habituation ratio
`mean(score[112:128])/mean(score[0:8])` on F01; F09 first returning score divided
by initial score at tick 0, plus pre-gap mean over the last eight OBS ticks;
F10 old-cue response. Zero denominator yields UNDEFINED, with count, not zero or
infinite success. Scores from different contestants have different units; compare
their ratios only with that caveat. Fly's w/x diagnostics check published dynamics,
not semantic classification. No arbitrary intrinsic-positive cutoff replaces the
calibrated decision boundary. Threshold crossing is measured at request stage.

Requests: initial recall (ticks 0..3, only runs whose k=0 is nondegenerate OBS;
F13 excluded), observable onset recall/deadline/latency,
stable repeat and nuisance false requests, requests on SILENCE, ABSTAIN on unknown
suffix, gap reappearance recall by each g. Each onset gets at most one TP; extra
requests are resource consumption, never extra recall. Nonrequested targets are
misses; report censored latency alongside latency among hits. Do not assign a
finite latency to a miss. Post-onset settling periods before 128 stable observations
are not stable FP denominators; report their request count separately.

Delivery: independently replay each controller's requests through an identical
causal scheduler with **4 grants per fixed 64-tick window**, windows
`[64j,64j+64)`. One request maximum per tick; first four requests in time order
are granted and delivered at that tick, later requests denied, no queue/carryover.
No cross-controller shared pool, future ranking or label-based priorities.
Deadline-delivered onset recall, delivery latency, correct denied requests,
unnecessary grants, utilization and total requests are distinct metrics. Scheduler
outcomes never alter controller state/threshold. Denied correct requests are
attention-delivery losses, not intrinsic habituation misses. Arrival latency to
the close of a bin is input latency, separately reported and common to both.

Mandatory strata: all families; each F09 gap; encoded losses/ambiguities;
known-prefix versus unknown suffix; initial versus material versus reappearance;
representation versus controller versus scheduler loss. Report raw task delivery
also for F05/F13, without semantic/biological advantage claims. Stable request
rates use the exact twelve-family macro in section 6; F12 contributes its known
prefix only, F05 is observable repetition even at the raw-only change. F13 never
contributes to initial/material/stable controller recall/rates. F09 reappearance
is outside material recall and has its own gap metrics. No primary
complementarity fusion or third reference contestant is included in V1.

## 8. Resource and reproducibility budgets

Common ceilings, fixed before evaluation:

- Numeric persistent controller state <=4096 bytes (8 bytes per binary64 scalar);
  <=65536 bytes numeric working storage; common parser/logger/guard separately
  counted. Fly plastic state is 192 bytes; Code's five vectors 960 bytes.
- Single CPU core, one controller worker, no GPU/external service, no future
  input/history store. Isolated process incremental peak RSS <=128 MiB above
  an idle runtime measured by the same method; report absolute RSS too.
- Controller update/request p99 CPU time <=10 ms/tick, maximum <=100 ms;
  all ticks including SILENCE included, quarantine guard costs separate. No
  timeout may skip updates and continue as if the run were valid.
- Attention is 4/64 for both. Diagnostics do not get extra routing capacity.

Reference runtime: CPython **3.14.4**, standard-library binary64/math only, no
BLAS or numerical packages in the main path. Pin interpreter binary hash, OS,
CPU, process affinity, timer implementation and independently written source
hashes before calibration/execution. Reject unsupported binary64 rounding/sqrt
conformance. If this reference cannot be reproduced, return to S10 for an explicit
edition change; do not quietly use a different runtime. A second host is replication,
not required evidence for this local characterization claim.

At S70, use 5 fresh-process timing repetitions for each locked run/controller;
first-controller order is `U(2)` at counter 0, split locked, name `order`
(0=Fly first, 1=Code first); alternate that order on subsequent repetitions 1..4.
Each repetition resets/replays the same inputs; per-run CPU/tick
cost is numeric-update CPU total divided by the number of known, untainted ticks,
then median over the five repetitions. Quarantine guard CPU is separate; report
full run cost divided by all 1024 ticks as well. Each process first performs a separate, discarded dev F01
run 0 warm-up and resets. CPU timing uses process_time_ns around numeric update
and request computation, excluding the identical decoder, logging and scheduler;
also report full wall time including those components. Account run initialization
separately and amortized over 1024 ticks. No KC computation exists to omit from
Fly's numerator. Do not claim throughput from sleeping input-clock time. Runtime
measurement itself remains prohibited in this S10 session.

For quality, repeated replay outputs must be byte-identical and count once, not
five independent samples. Resources include calibration search totals separately
from frozen per-tick inference. Tiny cost differences below clock resolution or
noise are inconclusive, not speed wins. Structural memory counts are not measured
RSS. All raw diagnostic/latency logs and hashes must be retained at S70.

## 9. Numeric safety, comparative and inconclusive gates

These are proposed acceptance margins, not numbers inferred from observed runs.
All rates are reported with denominators. Quality uses the one locked primary
replay. Confidence intervals: deterministic paired, family-stratified bootstrap
of run IDs, 10000 replicates; resample 64 IDs with replacement within each family,
keeping both controllers paired. F09 instead resamples 16 run IDs within each
of its four gap strata, preserving equal gap weight; stratum h=0..3 maps draw
j=0..15 to `runID=4*U(16)+h`, name `boot-gap-{h}`, counter j. Other family index
draws use the SHA recipe above, split
`locked`, family being resampled, run=bootstrap replicate 0..9999, name `boot`,
counter=draw 0..63. Use empirical quantile at index floor(p*(10000-1)) for
p=.025,.975 (no interpolation). Macro-average families, never weight a large
family to hide a failing one. F11 twin is not a second independent sample.

Hard validity/safety prerequisites:

1. Exact shared bytes, valid labels/splits, zero future/label leaks, deterministic
   replays, zero numeric violations and all resource ceilings met. Any breach:
   INVALID/INCONCLUSIVE, repair through a new declared edition, no superiority.
2. UNKNOWN suffix ABSTAIN compliance 100%, silence requests 0, jitter twin's
   intrinsic/request/delivery outputs identical 100%. Coverage losses stay visible.
3. Controller safety: locked macro observable onset recall >=0.90; every material
   family F02,F03,F04,F06,F07,F10,F11 >=0.80; macro stable repeat/nuisance request
   rate <=0.05 and each eligible family <=0.10; initial recall >=0.95.
4. Attention safety: macro deadline delivery recall on material onsets >=0.80.
   Failure is attributed to delivery separately; it prevents a usable advantage
   claim even if intrinsic dynamics are valid.
5. Minimum evidence: >=32 observable material onsets per main material family,
   >=512 eligible stable OBS ticks per stable family, >=16 independent runs per
   F09 gap. Predeclared F05/F13 representation-only and F12 suffix are not missing
   evidence masquerading as scored controllers; report their full counts.

Dynamics characterization: F01 Fly habituation ratio median <=0.35 and upper 95%
bootstrap bound <=0.50; g=256 F09 Fly normalized recovery median >=0.80. These
describe the selected model, not a Code advantage or all short-gap alerting.
Undefined ratio in any nondegenerate F01/F09 run is numeric/analysis failure.
Short gaps and interference are reported regardless of this long-gap gate.

Quality advantage requires both controllers pass validity and usable safety:
paired Fly-minus-Code stable false-request difference <=-0.02 and its upper CI
<-0.01, while lower CIs for onset recall and delivery recall differences are
>=-0.02. Primary recall is macro over all seven material families. A subgroup
advantage may be claimed only for the fixed seven material families, using that
family's recall, delivery and stable request rates and the same margins, with
Bonferroni interval endpoints at p=0.05/(2*7) and 1-p rather than .025/.975.
Overall safety remains required. This is subgroup evidence, never a full-arena
victory. All other subgroup contrasts are descriptive, without superiority claims.

Cost advantage, a separate claim, requires both safety passes, the same recall/
delivery noninferiority margins, CPU ratio <=0.80 and upper CI <0.90, plus no
larger maximum measured incremental RSS across the locked timing runs. CPU ratio
is the macro-average over 13 families of the median paired run-wise Fly/Code
cost ratios, using the per-run costs defined in section 8; recompute that same
statistic in each paired bootstrap replicate. Zero or timer-resolution-limited
denominators are inconclusive. A cost advantage cannot
rescue a quality-unsafe controller. Latency/request differences, recovery and
memory are reported even if neither advantage gate passes.

INCONCLUSIVE: validity/evidence failure; resolution-limited timing; CIs fail the
declared margins; or a controller cannot meet safety. In the last case distinguish
**conclusive observed safety failure** from **no justified superiority claim**.
Do not call all unfavorable evidence statistically unknowable. Representation
loss is an explicit scope limit, not an excuse to claim comprehensive raw-change
coverage. Failure of Fly on decreases/gaps/etc stays in the decision record.

Decision at S90: if strong Code matches/dominates Fly on usable quality, time and
resources, park A5; propose A2 fixed attention-budget characterization with the
existing Fly under a new fair protocol. No post-locked retuning or transfer of
engineered adaptation into biological attribution. If Fly passes a declared
non-dominated advantage gate, report the bounded regime and scope limits. Code+Fly
complementarity, KC routing, amplitude-preserving payloads or semantic dedup need
new hypotheses/protocol versions, not a silent extension of this evaluation.

## Freeze checklist and residual status

| Owner review point | Proposed binding answer | Status |
|---|---|---|
| Payload / observability | Exact post-normalization integer JSON; same bytes; raw changes lost in encoding separately audited | Specified, awaiting freeze |
| Clock / recovery | One known bin = one update; explicit silence; missing quarantines without recovery/reset; tick-aligned latency | Specified, awaiting freeze |
| AL edition | PN24, .05/.01, binary64/order/init/reset, linear dev-only readout; KC OFF | Specified, awaiting freeze |
| Strong Code / evaluation | 32 bounded two-sided adaptive configurations, single dev cycle, fixed recipes/splits, budgets/metrics/numeric gates | Specified, awaiting freeze |

No remaining unspecified algorithm/payload/clock/label/budget choice is intentionally
left to implementation. Future source/dataset/environment hashes and conformance
results are S20–S60 deliverables, not fabricated evidence or guarantees today.
Local executability/reproducibility and performance remain unverified. Scientific
limitations are declared above, including lost absolute amplitude and missing
history. A contradiction found during owner review or later conformance returns
the protocol to S10 with a versioned change, not an implementation workaround.

**Ready for final protocol freeze review, not yet ready to enter S20.** Remaining
authorization gate: owner/GPT acceptance of this exact candidate, including
A5-only scope of the S20 transition. No implementation/harness/benchmark is
authorized until that gate and the repository's S10 exit criteria are recorded.
