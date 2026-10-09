# Synthetic Event Generator Specification — D118

Status: revised S10 contract for independent review; no generator or episodes created.
Authority: `S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D118.md` and `synthetic-attention-plan-d118.json`.
Provenance: original LabFlyBain design; no social content, FlyWire, external dataset, pretrained model, or third-party generator.

## A. Canonical generator/evaluator boundary

Future S20 implementation is a deterministic function of protocol version,
master seed, family, episode index, and addressed draw stream. It emits separate
observable tape and evaluator-only truth. Each contestant episode process receives one allowlisted row at a time and
emits its action before the harness sends the next row; future rows are never
preloaded. It retains only its private mechanism state. The harness
keeps that policy’s quota and action ledger private from the process; evaluator
receives truth after all episodes. No D118 episode is generated.

Canonical format: UTF-8, sorted JSON keys, compact separators, integers only,
one object per line, LF and final LF. Unknown observation properties fail
closed. Each row has schema `lab002.synthetic.obs.v1`: `tick`, `elapsed_ticks`,
`missing_count`, `coverage_milli`, and fixed 16-element integer vectors
`group_intensity_milli` and `group_count`. There are exactly
256 rows, tick 0..255, even when all events are missing. `last_observed_tick`
resets to -1 and updates only on a tick with >=1 received record;
`elapsed_ticks[t]=min(256,t-last_observed_tick)`, so tick 0 starts at 1.
`missing_count` is the number of scheduled records dropped on that tick, 0..64;
quiet unscheduled ticks have zero missing. Coverage is
`floor(1000*received/scheduled)`, or 1000 when scheduled is zero. For each group,
intensity is the sum of received record intensities clipped to 4000; count is 0..4. Each source record intensity is 0..1000 and at most four records are scheduled per tick, so 4000 is the exact upper bound.
Event records are sorted by opaque key before aggregation. The schema contains
no key, repeat/novelty flag, target, event, family,
route allowance, action, split, seed, or evaluator field. Policy-local history
may derive novelty. `episode_id` is only an outer opaque manifest key.

Truth sidecar fields: opaque episode ID, family, split, seed-commitment ID,
target group index, hidden candidate-event ID, target predicate ID, first sufficient tick (or null), pair
ID, scheduled/received counts and censor reason. IDs and all truth fields are
evaluator-only. Evaluator and contestant processes have separate inputs and
logs; no sidecar field crosses the policy boundary.

## B. PRNG and exact split derivation

Use unsigned 64-bit arithmetic modulo 2^64. SplitMix64 output is defined by:

```text
x = (x + 0x9E3779B97F4A7C15) mod 2^64
z = x
z = ((z xor (z >> 30)) * 0xBF58476D1CE4E5B9) mod 2^64
z = ((z xor (z >> 27)) * 0x94D049BB133111EB) mod 2^64
return z xor (z >> 31)
```

For `(master,family,episode,stream)`, initialize state as:

```text
addr = master xor ((family+1)*0xD2B74407B1CE6E93)
                 xor ((episode+1)*0xCA5A826395121157)
                 xor (stream*0x9E3779B97F4A7C15)  (mod 2^64)
state = addr
```

Each draw advances state once through the output function. `bounded(n)` rejects
outputs below `(2^64 mod n)`, then returns `x mod n`; inclusive `[a,b]` is
`a+bounded(b-a+1)`. Independent stream IDs: `0x00` target schedule/pairs,
`0x01` ticks/order, `0x02` group/key/intensity, `0x03` opaque IDs,
`0x04` missingness, `0x05` background noise, `0x06` decoy permutation,
`0x07` presentation order. Adding
a draw to one stream cannot shift another. PRNG vectors, bounded draws, JSON
hashes and runtime pins are mandatory S20 implementation checks, not D118 work.

Development master is `0x00000000D118D001`; family indices 0..6 and episode
indices 0..63. In each family 0..15 are recipe-positive, 16..31 are their
matched decoy episodes in pair order, and 32..63 are background-only negatives,
assigned before observable draws. Locked batches A/B use evaluator-held 64-bit
masters with pre-review commitments over exactly eight little-endian bytes:
A `165dc9226f34289d4e530babf34ee9ebc19d31d088b5bb66c0db179f7f0699b6`, B
`01a98fb7ee8002865e611e013412163eaaa50f9a7a87b278a89f8693d79d7867`. Reveal
only after output/analysis hashes are sealed. Each batch uses family 0..6 and
episode 0..63. No search,
replacement, top-up or outcome-conditioned extension. The locked master values
are not generated/used in D118. For each split, a Fisher-Yates permutation of
the 448 family/episode addresses is generated from stream 0x07 and is identical
for both policies and every configuration. Each episode runs in a fresh contestant child process, which is the reset
boundary; the harness sends one row and waits for that tick's action before
sending the next row, so no future row is available to the child. It gets no
reset message, quota, prior action outcome, or other policy result as input.
The harness maintains quota independently. The child never receives family,
episode index/ID, split, seed, manifest path or schedule ordinal; no
cross-episode process state exists.

## C. Scenario recipes and exact causal rules

All episodes have 256 ticks, 16 groups, at most 64 episode-local opaque key
slots, at most four records/tick and integer intensity 0..1000. Candidate start
is drawn from the family-specific interval in the table before signal
realization, but is hidden. Positive
and paired negative recipes have identical family, pair-independent feature
group/key histograms, record counts, sorted intensity multiset, 16-tick start
bucket and missingness schedule. Only temporal order or relation required by
the predicate differs. IDs are rekeyed from an independent stream after
construction. Every target is instantiated at the first forward-prefix tick
where its preassigned family's predicate below is true. A later event cannot
make an earlier tick sufficient. Each positive is required to have a causal
witness; otherwise the tape fails before contestant access. Negative episodes
must fail their preassigned family's predicate. Other family predicates never
relabel an episode; the hidden preassignment and labels remain evaluator-only.

| Family | Fixed target recipe | Matched decoy | First sufficient prefix |
|---|---|---|---|
| F1 repetition / low-value background | One group has four active rows at start + 0,2,4,6 with intensity multiset exactly {200,280,360,440}, one record per row. | Same group and values in descending order. | Fourth active row iff ordered group intensities strictly increase and last-first >=240. |
| F2 weak accumulation | Candidate group has 4..8 active rows, each value in {80,120,160,200,240}; place in 8..15 ticks; choose q=floor(value/80) sum >=8. | Same values/count in 17..32 ticks. | First prefix with >=4 active rows in trailing 16 ticks and q-sum >=8. |
| F3 re-novelty after silence | Start 16..128; candidate group baseline rows [200,280,360] at start + 0,4,8; group is idle 32..96 consecutive ticks; returns [440,520] at gap-end and +2. | Same five-value multiset and group counts; baseline [360,440,520], returns [200,280] on the same ticks. | Second active return iff each return >= baseline median+160 and pairwise difference<=80. |
| F4 sudden high-value change | Start 32..192; candidate group has four prior active rows [600,200,200,600] at start + 0,2,4,6, then pulse 800 at +8; prior-three median is 200. | Same group/value multiset reordered to [200,600,600,200], same ticks, then pulse 800; prior-three median is 600. | Pulse row iff group count>0, intensity>=700 and delta from prior-three-active-row median >=300. |
| F5 high-volume noise | Draw 4..16 active groups and 8..16 records over 4 ticks, values 500..900; target places >=3 records with summed intensity [1800,2160] into one group's row. | Same record/value multiset redistributed over >=3 groups so no group has count>=3 in that row. | One row has group count>=3 and group intensity sum in [1800,2160]. |
| F6 irregular gaps/missingness | After a 5..20 tick gap, six candidate-group records, two per tick over 3 ticks, values 400..650, max-min<=100. Mask drops <=30% of all records and at most 3 of these six. | Same six values/count/group and mask; one return every 5 ticks after the gap. | Second received active group row within 4 ticks, each >=400 and pair difference<=100; max-three drop cap leaves at least two active rows; decoy has no such pair. |
| F7 misleading burst | Eight records over 4 ticks, same multiset values 500..900; two >=700 values share one group's row. | Same values/counts, but >=700 records assigned to different groups. | Row with group count>=2 and group intensity sum>=1400. |

Each family has 64 episodes/split: 16 recipe-positive and 48 matched
decoy/background episodes. Noise schedule uses 4..16 keys, 1..4 records per
active tick, intensity 0..1000 and per-key/tick pulse probability in
{1,2,4,8}%. Noise draws use stream 0x05 and do not depend on target status.
Paired members use the same background draw. If total records exceed the
four-per-tick cap, generator validity fails; no target or decoy event is
silently dropped. F1 negative contrast fails the target condition by descending
order with the exact same intensity multiset. F2/F3/F4/F5/F6/F7 decoys are
selected to fail their preassigned-family predicate exactly.

## D. Evaluator success, miss and false-route rules

Evaluator scans tick rows in increasing order, maintaining only sufficient
prefix statistics. It records the first satisfying tick. Each family deadline
from that tick is F1=15, F2=15, F3=15, F4=1, F5=3, F6=15, F7=3 ticks. A target
is hit iff a delivered `ROUTE_REQUEST(group_index)` at or after sufficiency
selects the target candidate's observed group and is no later than the deadline.
A pre-sufficiency route
never counts retroactively. Each target counts at most once; later duplicate
routes remain workload. After deadline is a miss and late delivery. Any
delivered route without a target match is false delivery. Every unsuccessful
request remains request workload. An event satisfying no prefix rule is not a
target. These rules and sidecar creation use no future data to make an earlier
request eligible.

## E. Strong policy definitions and grids

Both candidates decide once/tick from the same feature row and emit
`ROUTE_REQUEST(group_index)` or `SKIP`. Raw key identity is not available to
either policy. Fixed-point states are clipped to shown bounds and initialized
as defined for each mechanism (Fly h/z=0 and age=256), updated on every tick
(including idle/missing ticks), and reset at episode start only. Input group intensity is 0..4000, coverage is 0..1000, group count is 0..4. Each has exactly 16 group-state slots and no key cache.
Each complete lexicographic 32-tuple Cartesian grid is scored once
on the same 448 development episodes. No policy is implemented or scored in
D118.

**Code-32 grid:** `alpha={125,250}`, `kappa={64,128}`, `lambda={750,875}`,
`repeat_weight={16,32}`, `theta={1024,2048}`. For group g and x=intensity:
`m <- clip(m+floor(alpha*(x-m)/1000),0,4000)`;
`u=max(0,abs(x-m_old)-kappa)`;
`c <- clip(max(0,c+u-kappa),0,4095)`;
`a <- clip(floor(lambda*a/1000)+u+c,0,8191)`;
`repeat_g=group_count[g]` iff prior tick `group_count[g]>0`, otherwise 0;
`d <- clip(floor(7*d/8)+repeat_g,0,255)`; persist prior count as one bit.
`score=a+floor(c/2)-repeat_weight*d`. Request iff max score >= theta;
tie selects lowest group index. Persist prior nonzero count as a 16-bit bitset.
State uses 16 uint16 m/c/a arrays, uint8 d array and one uint16 prior-count
bitset: 114 bytes persistent, excluding fixed interpreter/harness/serialization
memory (included in whole-child RSS).

**Fly-inspired-32 grid:** `eta={125,250}`, `decay={875,937}`,
`beta={750,875}`, `novelty_weight={1,2}`, `theta={1200,2400}`. For each
group g, retain `h_g` habituation, `z_g` integration, and `age_g` ticks since
last active group row. Initialize h=z=0 and age=256. At every tick, first set
`age1=min(256,age_g+1)`; `r=max(0,x-h_g)`; if `count>0`,
`v=clip(250*min(count,4)+16*min(age1,47),0,1000)` and reset age_g=0, otherwise
v=0 and age_g=age1. Then update
`h_g=clip(floor(decay*h_g/1000)+floor(eta*x/1000),0,4000)` and
`z_g=clip(floor(beta*z_g/1000)+r+v,0,8191)`. Score is
`z_g+novelty_weight*v`. Request iff max score >= theta; tie selects lowest
group. The 16 age counters are group-local, so activity elsewhere does not
prevent recovery. Persistent state is 96 bytes with uint16 h/z/age arrays.
This reduced independent mechanism is not FlyWire or connectome fidelity.

Selection objective: `macro_target_recall - 0.25*delivered_route_fraction -
0.10*min(false_requests_per_1000/1000,1)`. Highest score wins; tie selects
lowest tuple index. No hand edits, family search, extra runs or retries.

## F. Leakage checks, reproducibility, and scope

Observation allowlist prohibits family, target, event/pair ID, onset, sufficiency,
split, seed, route budget, action, key, novelty flag and future schedule.
Feature group, key/episode IDs, intensity multiset, row count, timing bucket,
missingness, gap, repetition and coverage use independent streams and matched
marginals. Predeclared balancing strata are group/key/episode-ID residue,
16-tick target-start bucket, intensity bin, record count, missingness decile,
gap bin, repeat count and coverage. Any construction-linked class imbalance
fails; a fixed diagnostic single-field predictor above 0.55 on balanced labels
invalidates the generator, without tuning against controller outputs.

Required S20/S30 checks: PRNG vectors; 256-row schema/bounds; first-prefix
target/decoy correctness; every positive has one witness and every negative
none; unknown-field rejection; future-truncation invariant; action independence;
matched marginals; one-column leakage audit; disjoint seed/split; evaluator
process isolation; canonical byte regeneration. D118 implements only the static
allowlist/fairness divergence fixture, not this generator/evaluator.
