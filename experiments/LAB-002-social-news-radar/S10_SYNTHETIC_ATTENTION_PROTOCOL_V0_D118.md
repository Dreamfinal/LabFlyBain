# LAB-002 Synthetic Attention Protocol V0 — D118 revision

Date: 2026-10-09 (Asia/Bangkok)
Decision: D-118
State: **S10 / LAB_READY / UNFROZEN**
Status: **REVISED FOR FRESH INDEPENDENT FREEZE REVIEW; NOT FROZEN; NO S20**

## 1. Question, A5 distinction, and claim boundary

**New D116/D118 question:** given an immutable common causal stream and a
per-policy quota, do two explicitly bounded temporal decision rules differ in
their ability to identify generator-defined causal patterns when each requested
ROUTE consumes its own quota, including transient/repeated requests?

A5 already tested frozen habituation/re-novelty dynamics under its own synthetic
stream and 4-per-64 scheduler. D-092 found no declared Fly quality or cost
advantage; Fly made 62,688 requests versus Code's 11,925 (5.26x), with 54,655
versus 5,455 denials. In F10, both requested all 192 onsets, but delivery was
102/192 for Fly versus 186/192 for Code. CPU cost was INCONCLUSIVE. D118 leaves
those results, labels, code, parameters, and conclusions unchanged.

D118 changes the falsifiable object: an independently authored, numeric-feature
mechanism pair; 8/256 policy-local quota; fixed causal event patterns and
matched decoys; shared immutable input with divergent action histories; and
episode-paired requested/denied/delivered accounting. It tests this specified
synthetic decision problem, not A5 retuning or replication. The arena cannot
establish connectome fidelity, real social/news quality, investment usefulness,
browser navigation, or production economics. Workstream B rights remain separate.

## 2. Frozen candidate contract for review

The evaluator creates a tape of exactly 256 ordered tick rows per episode,
`t=0..255`. One decision opportunity occurs after encoding each row, including
an all-missing row. A row contains zero or more event records, ordered by
ascending opaque `signal_key`; simultaneous records are one tick opportunity.
All episode clocks are integer ticks. `last_observed_tick` resets to -1 and is
updated only on a tick with >=1 received record; `elapsed_ticks[t] =
min(256,t-last_observed_tick)` (so tick 0 begins at 1). Every tick still has a
row. `missing_count` is the number of scheduled records dropped on that tick;
quiet unscheduled ticks have zero missing. Coverage is 1000 when no records
were scheduled and otherwise `floor(1000*received/scheduled)`. There is no
event reordering. State resets before tick 0 and only at the episode boundary.
Each episode runs in a fresh contestant child process, which is the reset
boundary; there is no reset message or cross-episode process state. The child
receives exactly row t, emits its one action, and only then receives row t+1;
future rows are never preloaded. It sees no episode ID, family, split, seed,
manifest path or schedule ordinal. A fixed precommitted permutation of all 448 episode addresses is
shared by both policies and all configurations, with order metadata hidden.
Cross-episode learning is prohibited.

The immutable encoder emits one canonical UTF-8 JSON object per tick, sorted
keys, LF, schema `lab002.synthetic.obs.v1`, with: `tick`, `elapsed_ticks`,
`missing_count`, `coverage_milli`, and fixed 16-element `group_intensity_milli`
and `group_count` vectors. Values are integers;
group intensity is the sum of received record intensities clipped to 0..4000 (at most four records/tick); coverage is clipped to 0..1000; group count is 0..4. No route allowance, policy
counter, action, output, target, evaluator value, family, event ID, novelty
flag, or future field is included. The event-key mapping and feature groups are episode-local
opaque draws, independent of target status and tick. The observation tape is
serialized and SHA-256 pinned before policy execution. Code and Fly receive the
same bytes, order, and missing rows; policy-local state is allowed to diverge.

The contestant output is `SKIP` or `ROUTE_REQUEST(group_index)` with index
0..15, at most once per tick. It selects the highest-scoring group; ties select
the lowest index. Each policy has private mechanism state and a separate
harness-owned 8-token quota ledger. Remaining quota, prior actions and
delivered/denied outcomes are not encoded or fed back to either policy; the
harness records them separately. Every request is
logged, including repeated requests on successive ticks. If fewer than 8
requests have previously been delivered in that episode, the request is
delivered at the end of that same tick and consumes one token; otherwise it is
denied as `QUOTA_EXHAUSTED`. Denied requests consume no additional token but
remain charged in request and denial metrics. There is no retry, queue, coalesce,
or deferred delivery; a delivered ROUTE has zero-tick queue delay and a one-tick
deadline. Quota resets only at the next episode. Thus per episode,
`requested = denied + delivered`, `delivered <= 8`, and a request is never
silently dropped. This intentionally exposes transient overload as in A5.

## 3. Causal targets and matched decoys

Full executable generation, integer arithmetic, family rules, and evaluator
prefix procedure are in `synthetic-generator-spec-d118.md`. The common rule is:
each episode has 256 ticks; target candidates and decoy candidates are selected
before observations from a class-independent seed stream; observed labels are
not placed in the tape. A target event comes into existence only at the first
tick `t` where its family's stated predicate over rows `0..t` is true. The
earliest sufficient tick is that first `t`, found by a forward-only scan. If no
predicate is satisfied by tick 255, the episode contains no target. No later
row can make a prior row sufficient. Each positive episode contributes exactly
one target; each negative episode contributes zero.

For every target recipe, its matched decoy has the same episode-family
assignment, candidate start tick, key/group draw distribution, number of event
records, sorted intensity multiset, and missingness schedule; it fails the
single temporal/relational predicate below. Permuted ordering or relation is
the only target-defining difference. Pairs are generated from a shared pair ID
that is evaluator-only; contestant episode IDs and opaque keys are separately
rekeyed. Marginal feature distributions and target frequency by tick bucket,
episode-ID residue, key residue, group residue, and missingness stratum must be
equal by construction. The D118 no-network fixtures check the schema and the
action-independent byte contract, not population-level generator adequacy.

Seven equally weighted families and exact first-sufficiency rules:

| Family | Candidate and matched decoy | Target predicate on causal prefix | Evaluator success / miss |
|---|---|---|---|
| F1 repetition amid low-value repetition | One candidate group has four active rows over 8 ticks with the same value multiset {200,280,360,440}; decoy uses the same group/value multiset in descending order. | Target iff the four group intensities in tick order are strictly increasing and `last-first >= 240`; sufficient on fourth active row. | ROUTE selecting that group at/after sufficiency and by `t+15`. |
| F2 weak accumulation | Candidate group has 4–8 active rows, each intensity 80..240, within 16 ticks. Decoy has the same value/count multiset but spans 17..32 ticks. | For each row let `q=floor(group_intensity_milli/80)`; target iff >=4 active rows in trailing 16 ticks and q-sum >=8. First such tick is sufficient. | ROUTE selecting that group from sufficiency through `t+15`. |
| F3 re-novelty after silence | Start tick 16..128; candidate group baseline rows [200,280,360] at start + 0,4,8; then 32..96 consecutive group-idle ticks; returns [440,520] at gap-end and +2. Decoy uses the same five-value multiset, baseline [360,440,520] and returns [200,280] on the same ticks. | Target iff each return is >= integer median of the three baseline group intensities +160 and the two returns differ by <=80; sufficient on second return. | ROUTE selecting that group from sufficiency through `t+15`. |
| F4 sudden change | Both members have the same four prior active values {200,200,600,600} and pulse 800 in one balanced group, at start tick 32..192 plus 0,2,4,6,8. Target order is [600,200,200,600]; decoy order is [200,600,600,200]. | Target iff current group count >0, intensity >=700, and delta from that group's prior-three-active-row median >=300; sufficient on first qualifying row. | ROUTE selecting candidate group at sufficiency or next tick (`t..t+1`). |
| F5 high-volume independent noise | Both members have 4..16 active groups and the same 8..16 record/intensity multiset over a 4-tick burst. | Target iff one group's row has `group_count>=3` and `group_intensity_milli` in [1800,2160]; sufficient on that row. Decoy distributes the same records so no group reaches count 3. | ROUTE selecting that group from sufficiency through `t+3`. |
| F6 missingness and irregular gaps | Both members have the same 6 qualifying records, group/value multiset, 5..20 tick gap and pair-matched 0..30% drop mask. Target returns are two per tick over 3 ticks; decoy returns are spaced 5 ticks apart. | Target iff after a gap >=5 ticks, two active rows for the same group within 4 ticks each have intensity >=400 and differ by <=100; sufficient on second. Drop cap guarantees a qualifying target pair remains; decoy has no pair within 4 ticks. | ROUTE selecting candidate group from sufficiency through `t+15`. |
| F7 misleading activity burst | Both members have 8 records over 4 ticks and the same intensity multiset 500..900. | Target iff one row has `group_count>=2` and group intensity >=1400; sufficient on that row. Decoy assigns the same >=700 records to distinct groups so no group reaches count 2 with intensity >=1400. | ROUTE selecting target group from sufficiency through `t+3`. |

Every family also has 48 scheduled negative episodes per split. Those are
decoys or background-only episodes under the same marginal schedule. Success
counts each target once, regardless of repeated delivered routes; all routes
after the first delivery remain workload and false-route burden where they do
not map to another target. A route for the wrong group or before sufficiency cannot count as target
success. A target may still be ROUTEd after its deadline; it is a miss for
primary recall and a late delivery for descriptive metrics.

## 4. Leakage controls and evaluator isolation

The contestant schema is an allowlist, not a denylist. Unknown fields fail
closed. The schema emits no `feature_group` or raw signal-key values, no
novelty/reappearance flags, and no episode ID. Group-vector positions,
signal-key assignments, tick schedules, IDs and drop masks are drawn or
pair-matched independently of hidden target status, except that the declared
causal temporal relation itself is the task signal. Target/decoy start ticks
are pair-identical, and family start buckets and group indices are balanced.
Candidates may derive repetition only from visible group-vector prefix state.
Opaque IDs use an independent stream and never encode family/target/pair/seed.
Target schedule and decoy assignment use a separate evaluator PRNG stream.
Episode IDs are assigned after target construction by a third stream.
Generator QA must reject any field whose univariate value predicts target
status above the fixed balanced-design rate due to construction, and verify
exact balancing for declared strata before labels are opened to contestants.

Evaluator truth is in a separate sidecar keyed by opaque episode ID. Runtime
workers receive only observation bytes and their own current state/quota. No
truth, future record, event/pair ID, family, target onset, sufficiency tick,
split role, seed, or previous output from the other contestant crosses the
process boundary. Evaluator reads contestant ledgers only after all episodes
finish. Schema/fairness fixture validation has no network calls and cannot
select parameters or measure controller performance.

## 5. Minimal mechanisms and fixed search

Exact equations, clipping, reset, group-state limits and the 32-value grids are
specified in the generator/mechanism spec. Both candidates receive the same
tick object and maintain at most 16 group slots. Raw key identity and
repeat/novelty flags are not available to policies. Each fresh process starts at
its mechanism-defined initial values (Fly h/z=0, age=256); every group state
updates/decays over all ticks.

The 32 configurations per candidate are a complete lexicographic Cartesian
grid, each scored once on the same fixed 448 development episodes. One fixed
scalar objective (macro target recall minus 0.25 times route fraction minus
0.10 times false routes per 1000 observations, all normalized to 0..1) selects
one tuple; ties choose the earliest grid index. No hand edits, reruns, family
specific searches, or extra configurations. This is a frozen proposal and
selection rule, not calibration performed in D118.

## 6. Counts, statistical interpretation, and metrics

Development and locked proposals each have 64 episodes per family: 16 target
episodes and 48 matched non-target episodes per family, 448 total episodes,
112 targets, and 114,688 tick opportunities per split. The 25% within-family
target prevalence is an artificial balanced design and is not a real-world
prevalence estimate. With 16 targets per family, one event changes family
recall by 6.25 percentage points and macro recall by 0.893 points. This is
directional feasibility evidence only, not powered certification.

Primary measure is paired difference in seven-family macro target-event recall.
Report integer numerators/denominators per family, macro and pooled recall,
paired target outcomes, two-sided exact McNemar p-value on discordant paired
target outcomes (`min(1, 2*sum(binomial(d,i), i=0..min(b,c))/2^d)`, where b/c
are Fly-only/Code-only hits and d=b+c), and a 10,000-draw family-stratified episode-cluster bootstrap
95% interval using the pinned analysis seed in the machine plan. In each draw,
resample the 16 positive episode pairs with replacement within each family;
use the same sampled episode IDs for Code and Fly; calculate each family's
recall difference then the unweighted seven-family mean. Deterministic index
draw is the low 4 bits of SHA-256 over
`seed_le8 || draw_u32_le || family_u8 || slot_u8`; sample index is the first
digest byte `& 0x0f`. Nearest-rank 2.5/97.5
percentiles are the interval. Report all 7 family intervals with
Bonferroni 99.286% intervals for any family-direction statement. Continue
condition A/B only if the whole 95% interval clears the practical threshold,
at least 5 of 7 family point estimates have the same direction, no family has
a >=10 pp adverse recall difference, all parity/resource gates pass, and the
effect reproduces in a second independently committed locked seed batch. With
only 112 targets, if either interval straddles zero or the relevant 5 pp / 10%
threshold, the result is **INCONCLUSIVE**; do not increase sample size or swap
seeds after seeing results. A second batch is part of the frozen total (not an
outcome-dependent extension) and contains another 448 episodes/112 targets.

Report fixed 256 rows and 256 decision opportunities per episode; scheduled,
received and dropped event-record counts (dropped is `sum(missing_count)`);
missing ticks (`missing_count>0`), empty rows (all 16 group counts are zero),
and maximum consecutive empty-row gap separately. A quiet empty tick with no
scheduled records is not a dropped/missing tick. Also report requested, denied,
and delivered routes separately; target misses and
late deliveries; false deliveries and false requests; delivered route fraction;
per-family/macro recall; recall-workload curve; requests per tick and maximum
consecutive request burst; first request and first delivered-route delay from
sufficiency; queue delay (always zero under this contract); repetition,
re-novelty, weak-accumulation, noise, burst, gap and missingness strata.
Quota-induced workload reduction is not credited as discrimination. ROUTE_ALL
is a workload-only reference.

## 7. Search, runtime, and resource budgets

One fresh contestant child process is launched per policy/configuration/episode
and runs one 256-tick tape on one core using a fixed interpreter/runtime and
common harness. Process launch, interpreter startup, input parsing, policy
initialization, all decisions, output serialization, and child shutdown are
inside the policy CPU and RSS scope; there is no uncharged warm-up. The parent
encoder runs separately. Encoder CPU/RSS are reported separately, and
end-to-end CPU is encoder CPU plus child CPU. Wall time is monotonic from the
first encoder call through the child's final output flush and exit. Policy CPU
is child-process CPU nanoseconds from process start through exit, measured for
each episode and summed over all 448 development episodes during selection;
locked reporting includes per-episode and aggregate CPU. Peak RSS is whole
child-process peak RSS, including interpreter, parser, policy state, and
logging; additionally report structural policy-state bytes separately. Host
and harness baseline are reported, not subtracted from the policy's hard
64 MiB / 100 ms per-episode ceilings. No silent batching or alternate timer.

The 100 ms CPU ceiling applies per episode; total aggregate CPU is measured,
not separately capped. If the host CPU clock's observed positive-step GCD is
>=1 ms or a per-episode CPU value is below 20 positive clock steps, formal CPU
comparison is INCONCLUSIVE. Wall and RSS remain separately reported. Common
encoder cost is charged equally and reported as shared overhead and end-to-end
total. Exceeding a hard ceiling is a conformance failure, not a missing value.

## 8. Synthetic source, gates, and lifecycle

For this bounded Workstream A, generator-version + canonical 256-row episode
tape replaces external source acquisition. An evaluator-only candidate-event
ID, mapped to an observed group for routing, is the synthetic event identity;
there is no topic or story-text cluster. One causal
event predicate replaces story-reference matching; the evaluator-only sidecar
replaces blinded reference labels; macro synthetic target recall replaces
Story Recall. Tape completeness, pair/decoy balance, chronology, schema and
split separation replace source/cluster quality gates. These are explicit
synthetic equivalents; no legacy gate is silently waived and no real-news
interpretation follows.

State stays S10 / LAB_READY / UNFROZEN. D118 freezes no protocol. After fresh
independent acceptance AND separate explicit owner authorization, a later S20
checkpoint may implement only the pinned generator/encoder/evaluator and split
custody. S30 validates tape and sidecar independently. S40 may implement and
select Code on dev; S50 may implement/select Fly on dev; S60 proves parity and
resource harness; S70 alone runs the once-frozen locked experiment; S80 analyzes
and S90 records a decision. No state is skipped. Exact thresholds/lifecycle
gates are in `STATE_MACHINE.md` and the freeze-readiness matrix.

## 9. Freeze candidate pins and stop conditions

Freeze review must pin SHA-256 for this protocol, machine plan, generator spec,
allowlist schema, fixture JSON/test, rights matrix, runtime version, evaluator
source, PRNG vectors, and every metric/continue/kill rule. Development seed
master is `0x00000000D118D001`; episode seed is the SplitMix64 output at fixed
address `(family_index 0..6, episode_index 0..63, stream_id 0x01)`. Locked batch
seeds are evaluator-held 64-bit masters; SHA-256 of their canonical 8-byte
little-endian values was committed before review: A
`165dc9226f34289d4e530babf34ee9ebc19d31d088b5bb66c0db179f7f0699b6`, B
`01a98fb7ee8002865e611e013412163eaaa50f9a7a87b278a89f8693d79d7867`. Seed
bytes are held outside the repository and revealed only after locked output
hashes and analysis are sealed. Exact derivation/commitment order is pinned in
the plan; no seed replacement or outcome-driven extension.

Continue condition A: Fly-inspired macro recall gain >=5 percentage points at
matched delivered-route fraction within 0.5 pp. Condition B: >=10% lower
delivered-route fraction at matched macro recall within 2 pp. Both require the
interval, family-direction, second-batch, resource, and parity guards above.
Stop/park this specified Fly-inspired role if Code dominates both quality and
workload and Fly has no non-dominated resource point. Otherwise inconclusive
when evidence is too sparse, intervals cross decision boundaries, host timing
is unresolved, or fewer than 5/7 families support the direction. Any schema,
generator, mechanism, seed-derivation, split, metric, or gate change before
freeze requires a new D-numbered S10 review; after freeze it requires returning
to S10. No D118 result supports a real-data gate, protocol freeze, S20, or A5
change.
