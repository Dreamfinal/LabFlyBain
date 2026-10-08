# D-117 — Independent review of D116 synthetic-first LAB-002 replan

Date: 2026-10-09 (Asia/Bangkok).
Reviewed commit: 86afa4d75887fa94d61b57f67028354ccc2f2d4b.
Prior accepted checkpoint: c5de69c2248d43c0183979cbed63a070dd36081d.

**Verdict: ACCEPT SYNTHETIC-FIRST STRATEGY; PROTOCOL FREEZE NOT READY.**
**Authorized next: a single bounded S10 protocol-hardening checkpoint D118.**
LAB-002 stays S10 / LAB_READY / UNFROZEN; A5 stays S99 ARCHIVED.
No S20, no generator/controller implementation, no locked dataset or benchmark.

## 1. Independent evidence

Reviewed the one-commit D115 -> D116 diff, D116 report and Protocol V0,
machine-readable plan, generator specification, rights matrix, journal,
checkpoint, D-116 State Machine amendment, D103 no-oracle requirements and
D092/A5 locked outcome. Verified HEAD and origin/main equal the exact D116 SHA.

D116 repository artifact sizes and SHA-256 hashes verify 9/9.
DECISIONS remains append-only, and git diff --check on the D116 diff passes.
Fresh unchanged regression tests: browser mechanics 13/13 PASS and
social-radar 89/89 PASS. No new D116 tests exist or are claimed.

D116 has no new external social data, FlyWire code/topology/weights,
dataset generation, controller implementation, reference labels or results.

## 2. What is accepted

The owner-directed split of dependencies is correct:
- Workstream A: original deterministic synthetic event tape, independently
  authored Fly-inspired temporal policy and strong Code counterpart, with no
  reliance on uncleared Bluesky/FlyWire content or license.
- Workstream B: real social-data access, internal analysis, retention,
  deletion and commercial rights remain separate and unqualified.
- The claimed result is explicitly SYNTHETIC TEMPORAL ATTENTION, NOT
  newsroom quality, FlyWire connectome fidelity or browser navigation.
- A5 is preserved as a negative locked historical result; no A5 retuning.
- Code and Fly receive one causal observation universe, equal route/search/
  compute budgets; no LLM/embedding/semantic News Value oracle before ROUTE.
- A one-source generator and one Code/Fly pair keep the experiment focused.

This accepts the scientific direction ONLY; not the precise V0 specification
as a sufficiently reproducible frozen experimental contract.

## 3. HARD BLOCKER F1 — action-dependent input breaks byte parity

D116 Section 3 puts "remaining episode ROUTE allowance" in the shared
encoded record while also requiring byte-identical input to Code/Fly.
That cannot hold after the two policies choose different ROUTE actions.

**Required correction before freeze:** the shared immutable evidence tape
and causal encoder must be independent of every contestant action.
Move remaining quota, attempted/delivered ROUTEs, and policy backlog to
policy-local harness state. Each policy starts with identical ceilings but
may legitimately have different remaining budgets. Explicitly distinguish
shared evidence-byte equality from policy-local-state inequality.
Prove input parity with synthetic action-divergence fixtures.

## 4. HARD BLOCKER F2 — evaluator truth is not yet operationally defined

Seven family descriptions give plausible patterns but no exact numeric rule
for hidden "target-event", causal sufficiency, event identity, target onset,
or first eligible route tick. D116 itself says the sufficiency rule, decoy
seed map, proportions and ranges still require freezing.

Define for EACH family the target/non-target generation rule, matched decoys,
evaluator success/miss rule and allowed evidence at every step. Generate
labels ONLY from a causal prefix; never label an early vague observation
because a later event establishes materiality. A target must be reachable
with permitted emitted observations after gaps/drops, or be explicitly
unobservable/uncertain and scored by a frozen rule.

A stronger shared no-answer check is needed: feature_group, keys, intensity,
is_exact_repeat and is_reappearance_after_silence are target-correlated
potential shortcuts. Prove target and decoy matching and prevent an
unintended label oracle from a single field, fixed group ID, target timing,
episode ID or missingness. This is generator QA, NOT policy-result tuning.

## 5. HARD BLOCKER F3 — controllers and route budget not executable enough

The Code candidate has mechanisms but no fixed update equations/grid; the
Fly-inspired candidate has named dynamics but no equations/transduction or
state-memory bound by key. Freeze both minimal equations, clipping/reset,
tie-breaking, configuration set and exactly 32 development evaluations each.

Critical A5 lesson: the archived Fly generated many transient requests and
lost deadline delivery under a tight scheduler. D116 must retain SEPARATE
logs/counters for (a) requested ROUTEs, (b) denied/exhausted attempts, and
(c) delivered ROUTEs; repeat requests and quota exhaustion must be charged.
A policy should not appear safe by silently dropping attempted requests.
Define whether an over-quota ROUTE is rejected, queued or a conformance
violation, and apply the same rule to both.

Resolve tick vs event unit: 256 ticks/episode, several signal keys,
multiplicity, dropped observations and gap rows are all described. Pin the
exact ordered action opportunities, tick-to-observation mapping, idle ticks,
quota resets and deadline clock for deterministic scoring.

Specify real process/resource scopes (common interpreter/encoder versus
policy incremental state), isolation and time resolution treatment for the
100ms CPU / 64MiB RSS proposals. Resource limits must not accidentally
disqualify only one implementation for common runtime overhead.

## 6. HARD BLOCKER F4 — A5 distinction and inference power

A5 already tested synthetic habituation/re-novelty under a route scheduler:
D092 found no declared Fly quality/cost advantage; Fly's transient request
burden harmed deadline delivery. Seven D116 scenario themes overlap that
historic arena. D116 must predeclare the **new falsifiable question** and
specific generator/target/scheduler differences beyond an A5 repeat.
A synthetic "win" cannot be treated as stronger evidence than A5 just
because the synthetic generator resembles Fly's proposed dynamics.

The development proposal has 64 episodes/family, with 16 targets/family.
If locked retains the same mix, 64 episodes/family yield only 112 total
target events across seven families; locked prevalence itself is NOT frozen.
At 16 target events/family, one hit shifts that family's recall by 6.25 pp. The proposed
five-point practical advantage threshold can be a handful of event hits,
so its certainty may be weak. Freeze a paired uncertainty estimator,
seed-independent repetition and an INCONCLUSIVE rule before S20. Do not
inflate locked sample after inspecting outcomes to obtain a favorable result.

The staged product thesis remains separate: this arena can demonstrate
only the specified synthetic mechanism. Neither a positive nor a negative
result alone answers the real-news/browser-navigation hypothesis.

## 7. HARD BLOCKER F5 — lifecycle/source mapping and test-plan pin

D116 correctly amends STATE_MACHINE.md to allow an original synthetic
generator instead of a social source. But the old LAB-002 S10 exit text
still expects "topic/cluster construction" and News Value/Story Recall
semantics. Explicitly map those gates to causal synthetic event identity,
shared evidence schema, hidden evaluator targets, and synthetic target
recall; avoid implicit waivers.

Clarify generator version, all parameter ranges/probabilities, disjoint
development/locked seed derivation, commitment custody, locked access control,
split regeneration and independently checkable fixtures. The 448 development
episodes and candidate 448 locked episodes are appropriate for a bounded POC,
not production statistical certification. No held-out metadata or future
event timing may be visible to policies.

The top-level ROADMAP and LAB_CHARTER retain D112 as the latest amendment;
D117 updates their pointers so new sessions do not take historical backtest
plans as active work. The D116 protocol/source evidence itself is unchanged.

## 8. Decision and shortest useful next block

**D117 accepts D116 as a strategy choice, not Protocol V0 freeze.**
D118 must be ONE compact S10 protocol-hardening / freeze-readiness block,
not another source search, 42-day capture, dashboard or browser implementation.

D118 deliverables:
1. Repair F1: one immutable action-independent observation stream; distinct
   policy-local remaining quotas. Specify deterministic fixtures.
2. Close F2: exact executable causal generator/evaluator and all 7 target/
   decoy/sufficiency maps. Document no-oracle and label shortcut tests.
3. Close F3: fixed minimal Code/Fly equations, transduction/configuration
   grids, attempts/denials/deliveries/latency semantics and realistic
   whole-process resource accounting.
4. Close F4/F5: a concrete A5-distinct hypothesis, exploratory uncertainty
   handling for 112 planned locked targets, frozen split/seed/evaluation
   and synthetic source/clustering gate mapping.
5. Deliver revised protocol, machine plan, small no-network schematic
   fixtures or validation cases, pinned checks and owner freeze decision
   packet for a FRESH independent review.

D118 may do nonsemantic S10 fixture/schema consistency checks; no controller
calibration, selected dev-quality results, locked data, winner claim, S20
transition, social content or third-party FlyWire use.

Only after independent acceptance AND the owner's explicit freeze decision
may S10->S20 occur in a new checkpoint. Workstream B remains nonblocking
and separately rights-gated. A5 stays archived.

No numerical source/quality performance is inferred from D116.
