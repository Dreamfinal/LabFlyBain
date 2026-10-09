# D-119 — Independent D118 freeze-readiness review

Date: 2026-10-09 (Asia/Bangkok).
Reviewed: 6748f8191a766ea81a62c38623bb34fd12e9471c.
Predecessor: 03674d4d6d56ea0f22e808783f26216840e0ba58.

**Verdict: ACCEPT D118 AS A BOUNDED S10 HARDENING CHECKPOINT.
PROTOCOL FREEZE / S20 NOT READY FOR THE CURRENT SPECIFICATION.**

LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 S99 archived.
Synthetic-first Workstream A remains active; Workstream B rights separate.

## 1. Independent evidence

Read D118 report, complete Protocol V0, generator/mechanism specification,
machine plan, freeze-readiness matrix, fixture test and checkpoint,
D117 review, D092 archived A5 outcome. Confirmed local and origin/main
match the reviewed commit and no tracked diff at startup.

Fresh tests: 3/3 D118 synthetic static fixtures; 13/13 browser mechanics;
89/89 social radar regressions. D118 checkpoint plus unchanged reference
size/SHA pins: 21/21 PASS. DECISIONS append-only PASS and D117->D118
git diff --check PASS. No generator/controller/locked evaluation ran.
These validate static contract evidence, not synthetic scientific results.

## 2. F1 — Canonical wire observation mismatch

The machine plan observation_contract.fields omits the literal schema field,
while the Protocol/spec, static fixture allowlist and fixture rows include
schema=lab002.synthetic.obs.v1. Byte parity requires one exact shared field
set and canonical JSON/LF serialization/hash rule in all artifacts.

The current fixture serializes one in-memory row set twice. That is useful
for syntax but not independent evidence of two consumers with divergent
actions. Add a simple no-network scripted two-consumer parity/harness fixture
that receives one immutable tape while policy-local ledgers diverge.

## 3. F2 — Generator/evaluator construction still underspecified

SplitMix64 arithmetic and seven causal predicates are stronger than D116.
But exact addressed draw indices, recipe-value selection, placements,
background noise, drop masks, pair addressing, and response to >4 records
per tick remain undecided. Uncontrolled retries would introduce selection;
a hard overflow with no deterministic resolution may make 448 episodes
impossible to materialize.

Concrete F6 counterexample: dropping up to three records out of six does
not by itself ensure two qualifying rows whose intensities differ by <=100.
A row with two roughly 400-intensity records and another with one can differ
by roughly 400. Specify drop-mask/placement witness constraints explicitly.

F5/F7 deliberately move records between groups, changing the per-group
co-occurrence distribution. State precisely which nuisance marginals are
matched and which target-defining relations are allowed to differ; do not
require matching a target-defining histogram exactly.

The proposed one-column leakage diagnostic 0.55 threshold needs an explicit
matched-pair balanced evaluation population; the full dataset is 25%
positive by design. Separate intended causal signal from unintended oracle.

## 4. F3 — Scoring and operating-point matching not executable yet

The development objective uses false_requests_per_1000 but does not pin
the exact false-request numerator, tick denominator, handling of denied
requests, late routes or repeated requests. Pin attempted/denied/delivered,
false requests and false deliveries at group/tick/target level, aggregate
and normalized units.

Continue-A compares matched route fraction within 0.5 pp; Continue-B
matches recall within 2 pp, but neither identifies a frozen comparison
selection procedure. Lock one DEV-selected config per arm for blind
evaluation, an optional dev-only operating grid, an exact comparison rule,
and a NOT_MATCHED result when matched points do not exist. Never select
favorable locked operating points or interpolate using locked results.

## 5. F4 — Two-batch inference still ambiguous

The bootstrap recipe resamples 16 target pairs per family, but two locked
batches each have 16. Declare whether primary CI uses pooled 32 pairs/family,
per-batch CIs, or both; pin exactly what each must demonstrate. A reasonable
conservative choice: pooled paired CI primary, each batch's predeclared
directional consistency rule as replication, never select better batch.
McNemar descriptive versus gating, per-family rules and INCONCLUSIVE
with sparse discordance must be explicit. Sample is directional, not powered.

## 6. F5 — Freeze versus implementation pins and seed custody

Protocol section 9 and machine plan require runtime version, evaluator
source hashes and PRNG vectors before S10 freeze while spec generates those
in S20. Separate design freeze (algorithms, exact behavioral vectors,
schema, metrics, expected fixtures, split/seed commitment procedure)
from S20 implementation pins (actual code/runtime hashes and conformance)
verified BEFORE synthetic corpus generation. Any mismatch returns to S10.

Replace the eight-byte locked master commitments for future locked runs
with new high-entropy evaluator secrets and domain-separated, batch-specific
commitments; keep actual secret values outside Git until results sealed.
Do not claim eight-byte masters offer robust long-term secret custody.

## 7. Decision and tight next work

D118 meaningfully resolved D117's first-level problems but has real
remaining contract blockers. These do NOT warrant returning to source
archaeology, rights research, a live 42-day capture, or redesigning the
whole experimental question. A5's archived negative finding and new
synthetic-only claim boundary remain intact.

Authorize only one consolidated **D120 S10 contract-completion** block:
- one canonical observation schema and two-consumer parity fixture;
- exact generator draws/tick placement/overflow and causality QA;
- exact scoring, denominator and development-only operating comparisons;
- pinned pooled/batch inference and fixed no-match/inconclusive rules;
- consistent S10 design versus S20 implementation gates and secure seed escrow;
- synced protocol, spec, machine plan, test vectors, freeze matrix,
  journal, checkpoint, append-only decisions/current state.

Return a binary recommendation after D120 independent review: FREEZE
CANDIDATE or explicit NO_GO with a concrete cause. Stop multiplying
rounds of open-ended S10 design review.

D119 itself does not modify D118 protocol/source/runtime; it authorizes
no benchmark, controller calibration, locked tapes, social raw content,
FlyWire use, A5 retuning, S20 or protocol freeze. Workstream B remains
independent and blocked for real social data rights.
