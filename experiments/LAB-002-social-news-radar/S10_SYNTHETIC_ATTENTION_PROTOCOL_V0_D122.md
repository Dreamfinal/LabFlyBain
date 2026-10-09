# LAB-002 Synthetic Attention Protocol V0 — D122 targeted correction

Date: 2026-10-09 (Asia/Bangkok)
Decision: D-122
State: **S10 / LAB_READY / UNFROZEN**
Disposition: **FREEZE_CANDIDATE, pending fresh independent acceptance and separate owner freeze approval**

This is the synchronized D122 candidate contract; D120 remains unchanged historical evidence. It preserves the D116 synthetic-first question and D118 mechanism families. It does not freeze the protocol, open S20, implement or tune a policy, generate episodes, or evaluate a winner.

## 1. Question, boundary, and fixed arena

Question: given one immutable causal observation tape and equal policy-local route ceilings, do the fixed Code-32 and independently authored Fly-inspired-32 rules differ in their ability to detect the seven generator-defined temporal patterns when every route request, denial, and delivery is accounted for?

This is a directional synthetic mechanism screen. It does not establish connectome fidelity, real social/news quality, investment usefulness, browser navigation, or production economics. Workstream B rights remain separate. A5 remains S99 archived and D092 is unchanged: A5 found no declared Fly quality/cost advantage; transient Fly request overload reduced delivery under its frozen 4/64 scheduler. D120/D122 neither retunes nor reinterprets A5.

Each episode has 256 ordered ticks and one decision opportunity per tick. The encoder produces a tape before either consumer runs. Code and Fly receive the same row bytes in the same order, one row at a time; a child must return its action before the next row is released. Each consumer has separate policy state and an 8-delivery episode quota. Remaining quota and prior action outcomes are private to the harness, not observations. One request maximum per tick. Requests 1–8 deliver on that tick; later requests are denied. There is no queue, retry, coalescing, or feedback. State and quota reset at the episode boundary.

## 2. Canonical wire observation

The wire object has exactly these seven properties, with no extras:

| Property | Type and bound |
|---|---|
| `schema` | string, exactly `lab002.synthetic.obs.v1` |
| `tick` | integer 0..255 |
| `elapsed_ticks` | integer 1..256 |
| `missing_count` | integer 0..64 |
| `coverage_milli` | integer 0..1000 |
| `group_intensity_milli` | array of exactly 16 integers, each 0..4000 |
| `group_count` | array of exactly 16 integers, each 0..4 |

Booleans are not integers for validation. `schema` is a wire field. Keys are unique and UTF-8 encoded. Canonical serialization is RFC 8259 JSON with lexicographically sorted keys, no insignificant whitespace, decimal integers, UTF-8 without BOM, followed by exactly one LF byte per row. A tape is the 256 row encodings concatenated in tick order and ends in LF. CR, CRLF, duplicate keys, noncanonical encodings, invalid UTF-8, noninteger numbers, and unknown/missing properties fail closed. Hash the complete tape bytes with SHA-256; do not normalize or reserialize before hashing. The executable static schema and byte vectors are `observation-schema-d120.json` and `tests/synthetic_attention_d120/golden-vectors-d120.json`.

`group_intensity_milli[g]` is the sum of received record intensities for group g on the tick (at most four scheduled records, each 0..1000); `group_count[g]` is the number received. Records are sorted by opaque key before aggregation. `missing_count` is scheduled minus received records. Coverage is 1000 for zero scheduled records, otherwise `floor(1000*received/scheduled)`. `last_observed_tick` starts at -1 and updates on any tick with a received record; elapsed is `min(256,t-last_observed_tick)` before updating, so tick 0 is 1. Empty unscheduled ticks have zero missing. The schema contains no route budget, action, policy state, target, event/pair/family ID, raw key, novelty flag, split, seed, or future data.

The no-network two-consumer fixture independently constructs two readers from the same canonical byte tape, drives divergent action scripts and policy-local ledgers, and compares every consumed future row byte and tape digest. Merely serializing one object twice is not parity evidence.

## 3. Deterministic construction and causal truth

Normative algorithm, draw allocation, per-family recipes, capacity handling, and evaluator scan are in `synthetic-generator-spec-d120.md`. A valid tape must contain exactly 64 episodes/family/split: 16 positive targets and 48 negatives (16 matched decoys and 32 background negatives). Thus each split has 448 episodes, 112 positives and 114,688 tick opportunities. Every positive must have exactly one evaluator witness at its earliest sufficient prefix; every negative must have none for its preassigned family. Failure is invalid, never a retry or seed search.

Target/decoy pairs share nuisance marginals exactly: family, candidate group, candidate start tick and 16-tick bucket, scheduled/received/dropped totals, the same record-index drop mask, sorted missing-count values, sorted episode intensity multiset, global per-group received counts and intensity sums, and background records. F5/F7 additionally match per-tick total counts and sorted intensity multisets. Absolute event tick placement, temporal order, gap spacing, and within-tick group co-occurrence are target-defining and may differ. Pair IDs and labels remain evaluator-only. Each episode has only its preassigned family evaluated; a pattern that incidentally resembles another family never creates another target or relabels the episode. Leakage uses one target and its paired decoy with equal weight. For each declared scalar above, enumerate one-column threshold classifiers at midpoints between sorted pair values, plus +/-infinity, in both orientations; maximum balanced accuracy above 0.55 invalidates construction. Assert exact equality of the listed nuisance marginals by pair before labels are hidden. Do not apply 0.55 to the 25%-positive full population.

Seven original families remain: F1 increasing repetition, F2 weak accumulation, F3 re-novelty after silence, F4 sudden change, F5 high-volume same-group co-occurrence, F6 close-spaced returns after a gap with missing records, and F7 misleading burst co-occurrence. Their predicates and deadlines remain those in D118; D120 makes the recipe witness and fail-closed conditions executable rather than changing the research question.

## 4. Actions, scoring, and objective

For one episode, `requested` is every ROUTE_REQUEST action; `delivered` is each request accepted before quota exhaustion; `denied=requested-delivered`. A request is target-qualifying when it selects the target group at or after first sufficiency and no later than the family deadline. A target is a primary success only if at least one qualifying request is delivered; count it once. A qualifying request denied by quota is a requested hit but not a delivery success. The first qualifying request per target is the only true request; every other request is a false request, including wrong-group, premature, duplicate, and post-deadline requests. A false delivery is a delivered request that is not the first on-time target-group delivery for an as-yet-unhit target. Deliveries after the deadline are late and never primary hits. Report requested-target hits separately from delivered target hits.

Definitions (sum over the stated evaluation population):

- `recall_f = on-time delivered unique targets_f / scheduled positive targets_f`; `macro_recall = mean(recall_f for f=F1..F7)`.
- `route_fraction = delivered / (episodes * 256)`; denominator includes every tick, even empty ticks.
- `false_requests_per_1000 = 1000 * false_requests / (episodes * 256)`.
- `false_requests` includes every request except the first target-qualifying request per target, whether that request was delivered or denied. A denied qualifying request is separately a request hit and a delivery miss.
- `false_deliveries = delivered - on_time_delivered_targets`; it includes every delivered wrong-group, premature, late, duplicate, or otherwise non-successful request. Assert this conservation identity in every metric implementation and example.
- `late_targets` counts targets with a delivered correct-group route only after deadline; `missed_targets = positives - on_time_delivered_targets` (late targets are also misses).

Code and Fly development objective is `macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)`. All terms are dimensionless and in [0,1]. Evaluate each of the 32 lexicographically ordered grid tuples once on the same 448 development episodes; select maximum objective, ties to lowest tuple index. No manual reruns or family-specific search.

Condition-specific A/B comparisons use the same Code-32 and Fly-inspired-32 development grids, 32 configurations per arm, each evaluated once on the same DEV episodes. First, select each policy's independent development objective winner as specified above; these are general-purpose per-policy selections and do not constrain or replace A/B matched comparisons. A/B are secondary, condition-specific operating-point comparisons over the complete already-evaluated DEV grids; they add no tuning or search budget.

For each Fly tuple, form its eligible Code set using the existing tolerance. For A, eligibility is `abs(Code route_fraction - Fly route_fraction) <= 0.005`; choose the eligible Code with the highest macro recall. For B, eligibility is `abs(Code macro_recall - Fly macro_recall) <= 0.02`; choose the eligible Code with the lowest delivered route fraction. These are Code's strongest qualifying envelope points on the matched axis, so a dominated/weaker Code point cannot be selected to inflate a Fly advantage. Deterministic comparator ties: A then smaller absolute route-fraction gap, smaller mean route fraction, lower Code index; B then smaller absolute recall gap, smaller mean route fraction, lower Code index.

After assigning each Fly tuple its strongest qualifying Code comparator, choose the condition's operating pair from those Fly tuples: A maximizes Fly-minus-selected-Code macro recall; B maximizes selected-Code-minus-Fly route fraction. Pair-selection ties: smaller matched-axis gap, smaller mean route fraction, then lower Fly index, then lower Code index. If no Fly tuple has an eligible Code comparator, return `NOT_MATCHED`. All candidates, metrics, and tie decisions come from DEV only. Freeze the selected tuple pair for each matched condition before locked evaluation. Locked evaluation uses those exact DEV-selected tuples and never selects, interpolates, or rematches after any locked outcome. A condition that was `NOT_MATCHED` on DEV stays so.

## 5. Two predeclared locked batches and inference

Predeclare exactly locked batches A and B, each 448 episodes with 16 positive pairs/family (one target and its decoy in each positive pair), before any locked generation. No replacement, top-up, exclusion, or outcome-based batch choice. Report each batch separately and pooled.

Primary estimator is pooled paired macro recall difference Fly-minus-Code over the combined 32 positive pairs/family: within each family, calculate the paired hit difference over 32, then unweighted mean over seven families. For each of 10,000 bootstrap draws, independently within each family and each batch, sample 16 positive pair indices with replacement; use the same indices for Code and Fly; combine the 32 sampled pairs/family, calculate the seven-family macro difference. Derive the 95% percentile CI using nearest-rank order statistics at ranks `ceil(.025*N)` and `ceil(.975*N)` (1-based). Analysis PRNG and vectors are pinned in the machine plan and golden vectors. Report both batch point estimates. For A, each batch Fly-minus-Code recall difference must be strictly greater than zero; exact zero fails this gate. For B, in each batch the Fly route fraction must be strictly lower than Code's and the Fly-minus-Code recall difference must be within [-0.02,+0.02]; exact zero route-fraction reduction fails, while zero recall difference is allowed. Each condition must also meet its pooled gates below. Neither batch is selected as primary.

Report exact per-family paired tables and 99.286% Bonferroni percentile intervals (seven comparisons; two-sided alpha 0.05/7; nearest-rank tails `ceil((0.05/14)*N)` and `ceil((1-0.05/14)*N)`) descriptively. Exact two-sided McNemar is descriptive only: with b=Fly-only hits, c=Code-only hits, n=b+c, p=`min(1, 2*sum(C(n,i), i=0..min(b,c))/2^n)`; if n=0, p=1. It is not a gate. A family guard fails if its Fly-minus-Code point difference is <= -0.10 in either batch or pooled. Sample size is directional only; one event changes family recall 6.25 points within a batch and 3.125 points pooled.

Bootstrap indices use the addressed PRNG in the generator spec with analysis master `0x00000000D120A11A`: for draw d, family f, batch b (A=0,B=1), slot j=0..15, select `bounded(16)` at `(family=f, slot=d, stream=8, ordinal=16*b+j)`. Reuse each sampled pair index for both policies. In the 10,000 ordered draws, nearest-rank CI endpoints are ranks 250 and 9750 (1-based).

For A, locked continuation evidence requires the frozen A operating-point tuples, pooled Fly-minus-Code recall >=0.05, pooled 95% CI lower bound >0.05, both batch differences strictly >0, route-fraction gap <=0.005 in each batch, at least 5/7 combined family point differences >0, no family guard failure, and all validity/resource gates. For B, require frozen B tuples, Code pooled route fraction >0, at least 10% lower Fly route fraction relative to Code (`(Code-Fly)/Code >=0.10`), pooled macro-recall gap within 0.02, pooled recall-difference 95% CI wholly within [-0.02,+0.02], both batches show strictly lower Fly route fraction and recall gap within 0.02, at least 5/7 families have recall difference >=-0.02, no family guard failure, and all validity/resource gates. A/B cannot be reselected from locked results.

`PROMISING_SYNTHETIC_DIRECTION` requires A or B to satisfy every gate. Each policy/configuration/episode runs in a fresh one-core child. Child CPU is process CPU from launch through exit, including interpreter startup, parsing, initialization, decisions, serialization and shutdown; encoder CPU is separately reported and end-to-end CPU is encoder plus child. Peak RSS is whole-child peak, including runtime/parser/policy/logging. Wall is monotonic from first encoder call through final child output flush and exit. No warm-up is excluded. CPU must be <=100 ms/episode and peak RSS <=64 MiB. CPU comparison is unqualified if positive-step GCD >=1 ms or fewer than 20 positive clock steps occur. A hard ceiling breach is invalid; timer-resolution failure prevents CPU advantage claims but is not itself a hard-ceiling breach. For dominance, compare lower-is-better qualified dimensions among CPU, wall, RSS: Fly has a non-dominated resource point iff it is no worse than Code on every qualified dimension and strictly better on at least one. `CODE_DOMINATES` requires Code recall >= Fly and route fraction <= Fly at both frozen matched operating points selected by the fair DEV envelope in §4, with at least one strict inequality in each comparison and no Fly non-dominated resource point. Continuation and dominance use the same frozen A/B comparisons; no separate weaker Code comparator may be substituted. `NO_CONTINUATION` means valid data, neither continuation rule passes, and the Code-dominates rule passes. All other valid cases are `INCONCLUSIVE`, including `NOT_MATCHED`, CI crossing a practical boundary, a failed A/B batch direction gate, or sparse-family guard failure. Any schema, generator, isolation, split, hash, or hard resource-ceiling violation is `INVALID`. None of these outcomes proves real-world effectiveness.

## 6. S10 freeze pins and S20 implementation gate

S10 design freeze candidate pins: exact algorithms and draw addressing; schema/serialization/hash contract; expected PRNG, recipe, causal-prefix, scoring, and inference vectors; target/decoy and split rules; high-entropy seed-generation and commitment procedure; metrics, acceptance and stop criteria. These are design artifacts, not executable implementation hashes.

S20 must before creating any experiment corpus publish and verify actual generator, encoder, evaluator and harness hashes; runtime/interpreter version; exact conformance to PRNG/recipe/metric vectors; replay and tape/hash consistency; two-consumer byte parity; process isolation; and fail-closed checks. Any mismatch blocks corpus creation and returns a versioned correction to S10. Never silently repair a frozen design or vector.

Locked seed custody: generate two independent cryptographically random seed masters of at least 32 bytes and two independent salts of exactly 32 bytes, each CSPRNG-sampled; assign batch identities `LAB002-D120-LOCKED-A` and `LAB002-D120-LOCKED-B`. Commit as lowercase hex SHA-256 of UTF-8 domain string `LabFlyBain/LAB-002/D120/locked-seed-commit/v1\0`, followed by UTF-8 batch identity, one NUL, salt bytes, then seed bytes. Keep seed and salt only in evaluator-controlled secret custody; no Git, contestant process, shared development workspace, or generated tape before commitment. Publish the two commitments before locked generation. Reveal after locked tape/output and analysis hashes are sealed. D118 8-byte commitments are historical and are not valid D120 seed material.

## 7. Lifecycle and disposition

Remain S10 / LAB_READY / UNFROZEN. A fresh independent review and separate explicit owner authorization are required to freeze and open a later S20 checkpoint. S30 validates generated tapes; S40/S50 select each fixed policy on development data; S60 proves runtime, parity and resources; S70 alone runs the two precommitted locked batches; S80 applies this inference contract; S90 records the decision. No state is skipped. No controller implementation/calibration, episode or locked-data generation, winner benchmark, social raw-content access, FlyWire dependency, A5 retuning, protocol freeze, or S20 transition occurs in D122.
