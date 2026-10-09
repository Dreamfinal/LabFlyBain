# Synthetic generator, evaluator, and mechanism contract — D124

Status: S10 design candidate; no generator, tape, controller, or locked data is implemented or generated.
Authority: `S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D124.md` and `synthetic-attention-plan-d124.json`.

## A. Fail-closed pipeline

Input is `(protocol_version, master_seed, split_namespace, family_index, episode_index)`. Validate indices; assign the fixed episode role; derive addressed draws; construct pair-shared nuisance schedule; construct the recipe; apply pair-shared drop mask; add pair-shared background; sort, aggregate and serialize; scan causal prefixes; validate all invariants; then expose bytes. Any failure returns a deterministic `GENERATION_INVALID` reason. No redraw, retry, seed search, silent clipping, partial tape, or outcome-based repair is permitted.

Per family, episode indices 0..15 are targets, 16..31 are corresponding matched decoys, and 32..63 are background negatives. Target i pairs with decoy i+16. Define two disjoint address rules. **Recipe namespace:** for streams 1..6, targets use `recipe_slot=episode_index` (0..15), matched decoys use `recipe_slot=episode_index-16` (0..15), and background negatives use `recipe_slot=episode_index` (32..63). This pair-shares candidate group/start, recipe nuisance draws, drop-mask rank and background for target/decoy exactly as before. **Episode-identity namespace:** episode ID uses only the normative address `(master, family_index, slot=episode_index, stream=7, ordinal=0)` for every role. The literal episode index is mandatory; do not pass `recipe_slot` to stream 7. Stream 7 / family 255 addresses presentation permutation in a separate family domain. No other draw uses the episode-identity namespace. Pair IDs remain evaluator-only and never enter contestant input.

## B. Exact PRNG and addressed draw order

Use unsigned 64-bit arithmetic modulo 2^64. `mix(x)` is SplitMix64:

```text
x = (x + 0x9E3779B97F4A7C15) mod 2^64
z = x
z = ((z xor (z >> 30)) * 0xBF58476D1CE4E5B9) mod 2^64
z = ((z xor (z >> 27)) * 0x94D049BB133111EB) mod 2^64
return z xor (z >> 31)
```

Every draw is independently addressed. Let `M=D2B74407B1CE6E93`, `E=CA5A826395121157`, `S=9E3779B97F4A7C15`, `O=BF58476D1CE4E5B9`, `R=94D049BB133111EB`. For master m, family f, pair/episode slot i, stream s, field ordinal o, rejection attempt r:

```text
address = m xor ((f+1)*M) xor ((i+1)*E) xor (s*S) xor (o*O) xor (r*R) (mod 2^64)
raw = mix(address)
```

For `bounded(n)`, n is positive, `threshold=2^64 mod n`; try r=0,1,... until raw>=threshold, return raw mod n. Inclusive `[a,b]` is `a+bounded(b-a+1)`. Ordinals start at zero and have fixed meanings below; adding a draw cannot shift another field. Streams: 0 reserved (role comes only from fixed episode-index ranges); 1 group/start; 2 recipe values/placement; 3 keys; 4 missingness; 5 background; 6 reserved (decoy relation is fixed by recipe); 7 opaque episode IDs and presentation permutation; 8 analysis bootstrap. Golden values are in `tests/synthetic_attention_d124/golden-vectors-d124.json`.

## C. Recipe construction, exact witness, and pairing

Candidate group is stream 1 ordinal 0 `bounded(16)`. Start tick is stream 1 ordinal 1 mapped uniformly to inclusive family bounds: F1 32..192, F2 32..192, F3 16..128, F4 32..192, F5 32..192, F6 32..192, F7 32..192. For locked data, PRNG master is the little-endian integer from the first eight bytes of `SHA256(UTF8("LabFlyBain/LAB-002/D120/prng-master/v1\0") || UTF8(batch_id) || 0x00 || salt || seed)`; development uses the literal plan master. Recipe key ordinal k is `raw(master,f,slot,stream=3,ordinal=k)` formatted as 16 lowercase hex digits. Background key at tick t is `raw(master,f,slot,stream=5,ordinal=4*t+3)` formatted the same way. A duplicate within an episode is invalid, with no retry. D118's family predicate and deadline are retained; the following fixed recipe resolves unspecified choices:

| Family | Exact recipe and decoy construction |
|---|---|
| F1 | Four values `[200,280,360,440]` at offsets `[0,2,4,6]`; target ascending, decoy descending. |
| F2 | Use exactly four active rows (within the original 4..8 range). Each value is `160+40*bounded(3)` at stream 2 ordinals 0..3, so each q=`floor(value/80)` is >=2 and q-sum >=8. Target offsets are `[0,5,10,15]`; decoy offsets are `[0,11,22,32]`, with the same values in the same order. Every target row is within one 16-tick window; no decoy 16-tick window contains four active rows. |
| F3 | Fixed values baseline `[200,280,360]`, return `[440,520]`; gap length `32+bounded(65)` ordinal 0; offsets `[0,4,8,9+gap,11+gap]`, giving exactly `gap` idle ticks after baseline at offset 8. Decoy values are `[360,440,520,200,280]` on those same offsets. |
| F4 | Target `[600,200,200,600,800]`, decoy `[200,600,600,200,800]`, offsets `[0,2,4,6,8]`. |
| F5 | Use 8 records, four ticks, and values `[600,600,600,500,700,800,900,600]`. Target: records 0..2 in group g at start; record 3 in g+1 at +1; record 4 in g+2 at +1; record 5 in g+3 at +2; record 6 in g+4 at +2; record 7 in g+5 at +3. Decoy: records 0,1 in g and record 2 in g+5 at start; record 3 in g+1 at +1; record 4 in g+2 at +1; record 5 in g+3 at +2; record 6 in g+4 at +2; record 7 in g at +3 (groups mod 16). Tickwise total count/intensity multisets and global per-group counts/intensity sums match; target co-occurrence is not required to match. |
| F6 | Candidate group is silent from tick 0 to `start-1`; this initial episode silence is the declared gap (start>=32). Six values `[400,420,440,460,480,500]`; target offsets `[0,1,2]`, two candidate-group records per tick; decoy offsets `[0,5,10]`. Its mask is selected by the constrained procedure in §E, with <=3 drops, never both records of one tick-pair dropped, and at least two target rows with received group intensity >=400 and pairwise difference <=100. |
| F7 | Eight values `[500,600,700,800,500,600,700,800]` at offsets `[0,0,1,1,2,2,3,3]`. Target: records 2 and 3 (700,800) share group g at +1; records 0,1,4,5,6,7 use groups g+1..g+6 respectively. Decoy: record 2 uses g at +1, record 3 uses g+6 at +1, records 0,1,4,5,6 use groups g+1..g+5 respectively, and record 7 uses g at +3 (groups mod 16). Thus g has the same values and total but no co-occurring row; tickwise intensity multisets and global per-group counts/intensity sums match. |

F5/F7 intentionally differ in co-occurrence, so this histogram is not a nuisance-matching criterion. All other listed nuisance marginals match exactly. Variable arrays use partial Fisher-Yates: for i=0..k-1, swap element i with `i+bounded(n-i)` using consecutive stream 2 ordinals; no other shuffle algorithm is permitted. Recipe events never share a tick with more than three records.

## D. Assigned-family prefix predicates and deadlines

Only the preassigned family is evaluated; predicates for other families never create another target.

| Family | First-sufficient prefix rule | Deadline after sufficiency |
|---|---|---:|
| F1 | On the fourth active candidate-group row, the four values in temporal order are strictly increasing and last-first >=240. | 15 ticks |
| F2 | In trailing tick window `[t-15,t]`, there are >=4 active candidate-group rows and sum of `floor(row_intensity/80)` is >=8. | 15 ticks |
| F3 | Three baseline active rows exist before the gap. After 32..96 consecutive candidate-group-idle ticks, both return rows are >= integer median of the three baseline row intensities +160 and their absolute difference <=80. Sufficiency is the second return row. | 15 ticks |
| F4 | Current candidate-group row has count>0 and intensity>=700, and current intensity minus median of the previous three active candidate-group row intensities is >=300. | 1 tick |
| F5 | Current row has candidate-group count>=3 and intensity in [1800,2160]. | 3 ticks |
| F6 | Candidate group has been idle for >=5 ticks; current and a prior active row within 4 ticks each have intensity>=400 and their absolute difference <=100. Sufficiency is the second qualifying active row. Initial silence is ticks 0..start-1. | 15 ticks |
| F7 | Current row has candidate-group count>=2 and intensity>=1400. | 3 ticks |

First sufficiency is found by forward scan and never inferred from later rows. For F4, median of three values is the sorted middle value. Deadlines are inclusive: delivery tick <= sufficient_tick+deadline.

## E. Drop masks, noise, capacity, and serialization

For a target/decoy pair, reserve the union of both recipes' occupied ticks. On each unreserved tick t, stream 5 ordinal `4*t` selects one background record iff `bounded(64)==0`; ordinals `4*t+1` and `4*t+2` select group `bounded(15)` and intensity `bounded(80)` (0..79); the key is the stream-5 raw value at ordinal `4*t+3`. Convert group draw q to `q` if q<g, else q+1, so pair background never enters candidate group g. Copy background exactly to both pair members. For background negatives, use the same rule except group is `bounded(16)`. Low-valued single-record background cannot satisfy any family predicate.

Drop mask is an integer bitset over recipe records sorted by key; bit 0 is first key. Enumerate masks in ascending integer order. For non-F6, retain masks with popcount <= floor(0.30*N) for which the actual masked target still has an assigned-family witness and the actual masked decoy has none. For F6 retain masks with <=3 drops, not both records at a given recipe tick dropped, at least two target rows with received candidate-group sum >=400 and pairwise difference <=100, and no assigned-family decoy witness. Every family additionally requires equal target/decoy scheduled, received and dropped totals; identical record-index mask; equal sorted episode intensities; and equal global received record count and intensity sum for every group. F5/F7 additionally require equal per-tick total received counts and sorted intensity multisets. Absolute tick positions of missing records may follow the target/decoy recipe schedule and are part of its intended temporal pattern; the sorted missing-count marginal is equal within each pair. The mask rank is `bounded(valid_mask_count)` at stream 4 ordinal 0; select that indexed valid mask. Empty valid-mask list is `GENERATION_INVALID`; there is no retry. Use that one pair-shared mask for target and decoy. Background records are always received. A dropped recipe record increments that tick's `missing_count`.

No separate per-record drop draw is used; the enumerated-mask rank above is the complete drop-mask algorithm. A record intensity is never altered by masking. Add no more than one background record/tick. Any fifth scheduled record is `CAPACITY_OVERFLOW`, invalidating the episode; never truncate, move, merge, or clip. Opaque keys are unique fixed-width 16-digit lowercase hex and sorted lexicographically before aggregation. There are exactly 256 rows, including fully empty rows.

Opaque episode ID is `raw(master,family_index,slot=episode_index,stream=7,ordinal=0)` in the reserved `episode_identity_v1` address domain, formatted as 16 lowercase hex digits. This identity draw deliberately uses the literal episode index, never the pair-shared recipe slot, so target and decoy IDs are independently addressed while their recipe draws remain paired. Before exposing a split, enumerate the full expected address set and reject with `EPISODE_ID_COLLISION` if any ID is repeated; do not retry or rekey. Evaluator sidecars are keyed by `(split_namespace, episode_id)` and each join verifies the stored `(family_index, episode_index)` address; pair_id is a separate evaluator-only relation. A sidecar duplicate key or address mismatch is `IDENTITY_JOIN_INVALID`. Presentation order begins with 448 `(family,episode)` addresses in family-major, episode-major order. Fisher-Yates iterates i=447 down to 1; j is `bounded(i+1)` at `(family=255, slot=0, stream=7, ordinal=447-i)`; swap positions i and j. The single permutation is shared by all policies and configurations. Family 255 is a reserved PRNG domain, not an episode family.

Wire schema and canonical bytes are defined in the Protocol and `observation-schema-d120.json`: seven exact fields, sorted compact UTF-8 JSON, one LF per row, final LF, no BOM/CR. Hash exact concatenated tape bytes with SHA-256. Unknown/missing fields, duplicate keys, invalid types/bounds, noncanonical bytes, invalid UTF-8, or changed row order fail closed. Code and Fly consume separate reads of the same tape bytes.

## F. Prefix evaluator and leakage audit

Scan rows 0..255 once in order. Evaluate only the episode's preassigned family; another family's incidental pattern never creates a second target. Maintain only required prefix state for that family: candidate group's active-row/value list in each stated window, last three active values, and last active tick. Record first satisfying tick. A positive has exactly one witness for its assigned family; its paired decoy and all background negatives have zero witnesses for their assigned family. F6 witness is verified after drops from actual received rows. Re-scan every prefix-truncated tape and assert no later row changes an earlier sufficiency tick. Truth, family, group identity, seed, pair ID and sufficiency tick stay in an evaluator sidecar.

Matched-pair balance audit population contains one target and its paired decoy, equal weight. Exact equality is required for family/start/group, scheduled/received/dropped totals, record-index mask, sorted missing-count values, global per-group received counts and intensity sums, sorted episode intensity multiset, and background records. F5/F7 also match each tick's total count and sorted intensity multiset. For each numeric nuisance scalar, thresholds are the midpoints between unique sorted pair values plus +/-infinity; test both classifier orientations and use maximum balanced accuracy. Any score >0.55 is invalid. Target-defining absolute tick placement, temporal order, gap spacing, and group co-occurrence are not matched. No test uses the 25%-positive full population as the balanced audit set.

## G. Scoring, examples, and mechanism pins

D124 Protocol §4 defines requested, denied, delivered, false request/delivery, late/missed, denominators, route fraction, recall, and development objective. Example arithmetic is pinned in the D124 golden vector JSON: four positives and 1024 opportunities; the chronological per-episode action trace is executed by the actual 8-token ledger. Totals are computed from actions: requested=12, delivered=10, denied=2; on-time delivered targets=2, late targets=1, false requests=10, false deliveries=8. Thus `requested=delivered+denied` (12=10+2), `false_deliveries=delivered-on_time_delivered_targets` (8=10-2), recall=2/4, route fraction=10/1024, and false_requests_per_1000=1000*10/1024. The quota-exhaustion episode has ten chronological requests: its first eight deliver, and requests nine and ten are denied after eight prior deliveries in that same episode. The vector contains derived classifications for successful, false, denied, duplicate, late, premature and wrong-group ROUTE actions; no expected delivered/denied flags are trusted. Values are conformance examples, not experiment observations.

Keep the D118 Code-32 and Fly-inspired-32 equations, state bounds, and lexicographic grids unchanged; D124 only corrects D123 findings C1/C2/C3: executable ROUTE accounting, global Code Pareto fairness, and unique episode identity addressing. Evaluate each of 32 tuples exactly once on the fixed dev set. Use the Protocol's development-only independent objective winners, global Code Pareto frontier, and per-Fly weak-dominance veto before A/B matching. Only non-dominated Code frontier points can be matched; per-condition `NOT_COMPETITIVE`, `NOT_MATCHED`, and `MATCHED` statuses plus chosen tuple indices are frozen from DEV. Locked tuples/frontier/statuses never change or rematch.

Code grid tuple order is `(alpha,kappa,lambda_milli,repeat_weight,theta)`, each component ascending from `{125,250}`, `{64,128}`, `{750,875}`, `{16,32}`, `{1024,2048}`. For group g and current intensity x, save `m_old=m[g]`; then `m=clip(m_old+floor(alpha*(x-m_old)/1000),0,4000)`, `u=max(0,abs(x-m_old)-kappa)`, `c=clip(max(0,c+u-kappa),0,4095)`, `a=clip(floor(lambda_milli*a/1000)+u+c,0,8191)`, `repeat=group_count[g]` iff prior tick's count[g]>0 else 0, and `d=clip(floor(7*d/8)+repeat,0,255)`. Persist prior nonzero counts as a 16-bit bitset. Score `a+floor(c/2)-repeat_weight*d`; request the lowest-index group whose score is the maximum when max score >=theta; otherwise SKIP. Initial arrays are zero.

Fly-inspired grid tuple order is `(eta,decay_milli,beta,novelty_weight,theta)`, components ascending from `{125,250}`, `{875,937}`, `{750,875}`, `{1,2}`, `{1200,2400}`. Initialize each group's h=z=0 and age=256. Each tick, `age1=min(256,age+1)`, `r=max(0,x-h)`. If count>0, `v=clip(250*min(count,4)+16*min(age1,47),0,1000)` and next age=0; otherwise v=0 and next age=age1. Then `h=clip(floor(decay_milli*h/1000)+floor(eta*x/1000),0,4000)` and `z=clip(floor(beta*z/1000)+r+v,0,8191)`. Score `z+novelty_weight*v`; request the lowest-index group with maximum score when max>=theta, else SKIP. Update all 16 groups on every tick, including missing/empty ticks. These are fixed-point reduced mechanisms, not FlyWire/connectome simulations.

Tuple enumeration is Cartesian product in the stated parameter order, last component changing fastest, indexed 0..31. Each child sees one current row only, takes one action, then exits after tick 255. One fresh child per policy/configuration/episode; one core; child CPU <=100ms/episode and peak RSS <=64MiB. Timer qualification follows Protocol §5.

## H. Batch analysis and seed custody

Exactly two predeclared locked batches, each 16 positive pairs/family, no top-up/replacement. The primary estimator pools the 32 pairs/family and macro-averages family recall difference. Each of 10,000 bootstrap draws samples 16 pair indices with replacement independently in each family and each batch, uses identical indices for Code/Fly, and pools the 32 resampled pairs/family. For draw d, family f, batch b (A=0,B=1), and sample slot j=0..15, call `bounded(16)` with `(master=0x00000000D120A11A, family=f, slot=d, stream=8, ordinal=16*b+j)`. This gives exact replacement indices. Percentile CI uses one-based nearest ranks `ceil(.025*10000)` and `ceil(.975*10000)`. McNemar is descriptive. A continuation requires the distinct batch gates in Protocol §5: for A, both batch Fly-minus-Code recall differences are strictly positive; for B, each batch has strictly lower Fly route fraction and recall difference within [-0.02,+0.02]. Exact zero fails a strictly-positive direction gate. The pooled estimate must also meet that condition's pooled gate. Per-family adverse guard applies in either batch or pooled.

The seed master has at least 32 cryptographically random bytes; the salt is exactly 32 bytes and independently sampled from a cryptographically secure random generator. Batch IDs are fixed `LAB002-D120-LOCKED-A` and `...-B`. Commitment is SHA-256 over exact bytes: UTF-8 `LabFlyBain/LAB-002/D120/locked-seed-commit/v1\0`, UTF-8 batch ID, NUL, 32-byte independent salt, then seed. Commit both before locked generation. Seed and salt are evaluator-only, absent from Git and contestant context, revealed only after tape/output/analysis hashes are sealed. D118's 8-byte masters are historical, invalid for D120, and are not reused. D120 creates no secret and no locked tape.

S10 pins design, equations, schema, expected vectors, splits, custody procedure, metrics, inference, and gates. Before any S20 corpus generation, implementation must pin actual generator/encoder/evaluator/harness hashes and runtime, pass vectors and independent replay/hash, parity, isolation and fail-closed checks. Any mismatch stops before corpus creation and requires a versioned S10 correction; no silent repair.
