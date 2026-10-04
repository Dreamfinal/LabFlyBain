# D-072 — A5 Protocol Candidate V1 for final freeze review

Date: 2026-10-04 (Asia/Bangkok). State: **S10 — LAB_READY**.
Base commit: `9e3654bf42c91d1cedc8b784f72e40c67026245c`.

## Owner decision and permitted work

Owner/GPT approved D-071's **contestant meaning** in principle: A5-Fly-AL2020 is
a published circuit-derived reduced model, not FlyWire simulation, exact biological
LN1→PN validation, or old v3.1. A5 is structured sensory characterization, not
semantic news dedup proof. A5-Engineered remains separate.

Requested this session: close representation/observability, clock/recovery, exact
execution edition and strong Code/evaluation definitions; prepare Protocol Candidate
V1 for final freeze review. No protocol/implementation approval yet. No contestant,
harness, benchmark, Luna, angle route or state transition was authorized.

## Startup/evidence

Canonical repo read through mandatory AGENTS/current_state/ROADMAP/STATE_MACHINE/
LAB_CHARTER/DECISIONS and referenced D-070/D-071 docs, plus HANDOFF_PROTOCOL.
TopTeam helper resolved external workspace/memory; repo remains source of truth.
Clean main at base commit; fetch succeeded and origin/main divergence 0/0.
Reference interpreter read-only inventory returned CPython 3.14.4. No model,
stream generator, harness or benchmark was executed, including during validation.
No subagents were spawned; Luna remained paused.

## Coherent candidate

Read [A5 Protocol Candidate V1](../experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)
as the authoritative proposed edition, not D-071's provisional details.

- Exact integer post-normalization SensoryEventV1-A5 wire payload, shared bytes;
  pre-normalization exposure stays evaluator-only. Absolute amplitude/offset
  aliases and uniform degeneracy are representation limitations. Primary targets
  depend on distinguishable transmitted patterns/history; raw-loss audit is separate.
- One known grid bin is one recurrence update. SILENCE is explicit known absence.
  UNKNOWN freezes/quarantines the remaining run, without zero imputation, recovery
  or reset. Arrival jitter within bins must leave outputs identical.
- AL2020 PN24 main path: alpha .05/beta .01, binary64/state/order/reset fixed;
  pre-update linear response and dev-only threshold. KC OFF, no dead cost. No
  added adaptation/episode memory/task-specific novelty rules.
- Code: five channel vectors (means/variance/two-sided CUSUM), 32 fixed adaptive
  configurations, a single dev-only choice independently of Fly. Calibration
  includes request recall, attention delivery and false requests equally in J;
  it cannot favor a Code that looks good only before its delivery losses.
- Complete deterministic SHA-namespaced recipes: 13 families, 312 dev/832 locked
  primary runs, plus 24/64 F11 jitter twins. Decrease/amplitude/overlap/gaps/
  interference remain, even when unfavorable or representation-only.
- Independent intrinsic/request/delivery metrics; 4 grants/64 ticks; memory/CPU/
  runtime budgets; explicit safety/noninferiority/advantage/evidence gates and
  paired bootstrap with corrected subgroup intervals. No measured outcomes claimed.

## Self-review resolutions

Nondegenerate F05 aliases retain exactly the same primary repetition judgment as
an identical q history; raw change flags do not secretly create FN or change FP
denominators. F13 remains wholly representation-only and is excluded from initial
recall so encoding degeneracy cannot masquerade as a controller safety failure.
F12 contributes its known prefix only; suffix coverage remains visible. F09 gap
bootstrap preserves the four gap strata. Code and Fly calibrate against the same
delivery-aware objective. KC diagnostic cost is excluded by having no KC in V1,
not by running it and subtracting its time.

## Deliverables/checks and limits

Four repository documents: new candidate, this journal, append-only D-072 decision
and current_state handoff. D-070/D-071 artifacts and all source/config/data/results
remain unchanged. Completion checks are documentation-only: diff/whitespace,
local links, S10 status, required sections, exact byte example and unchanged v3.1
reference hashes. Audit details and final Git identity are retained externally;
commit/push closes the coherent checkpoint per repository rules.

No candidate code, harness, numerical recurrence, generated dataset, test suite
or benchmark ran. Local conformance/runtime/performance remains unverified.
Future source/dataset/environment seals are sequential S20–S60 deliverables,
not claims of reproduction in this checkpoint.

## Blocker and exact next action

Candidate is ready for owner/GPT final freeze review, not S20. Remaining approval
gate: accept this exact protocol, including **A5-only S20 scope**; semantic
Dedup/Novelty B stays unfrozen. Original D-070 wording covered both arenas, so
the narrower transition must be explicit, not inferred. No knowingly unspecified
algorithmic choice remains. If review identifies a contradiction, revise/version
in S10 before implementation. After explicit freeze, follow S20->S30->S40->S50->
S60->S70 without skipping or using locked failures for tuning. A failed Fly result
must stay failed; do not engineer it into biological evidence.
