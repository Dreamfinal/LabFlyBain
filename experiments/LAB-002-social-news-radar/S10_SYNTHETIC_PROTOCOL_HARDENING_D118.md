# D-118 — Synthetic Protocol V0 hardening and freeze-readiness packet

Date: 2026-10-09 (Asia/Bangkok)
Repository: `Dreamfinal/LabFlyBain`
Base: `03674d4d6d56ea0f22e808783f26216840e0ba58`
State before/after: LAB-002 **S10 / LAB_READY / UNFROZEN**
A5: **S99 archived unchanged**

## Purpose and decision boundary

D118 is the one bounded S10 correction checkpoint requested after D117. It
revises Protocol V0, its executable-design specification and machine plan; it
does not freeze the protocol. The package is proposed for a fresh independent
Rex/GPT freeze-readiness review and then a separate owner freeze decision.

No source research/search, social raw-content access, FlyWire dependency,
episode or locked-data generation, Code/Fly implementation/calibration,
synthetic winner benchmark, A5 retuning, Protocol freeze, or S20 transition was
performed. D116/D117 and A5 evidence remain historical and unmodified.

## Corrections

- **F1:** the action-independent schema contains only tick/gap/coverage and
  fixed group vectors (group sums 0..4000; count 0..4). Each fresh policy process receives one row and returns one action before the next row. Quota and action state are private per policy. A
  hand-authored static fixture uses divergent Code/Fly action traces against
  exactly identical canonical observation bytes; it also asserts the distinct
  local request/deny/deliver ledgers.
- **F2:** all seven families now have target/decoy recipes, numeric
  prefix-only sufficiency, group-level route success, deadlines and miss/late
  rules. The spec defines generator PRNG/arithmetic, split addressing and
  allowlist/leakage audits. Population-level generation QA is deferred to its
  later S20/S30 gate; D118 does not claim it has been run.
- **F3:** Code-32 and Fly-inspired-32 equations, integer clipping, state/reset
  limits, lexicographic 32-point grids and a fixed development selection rule
  are specified. Every request, quota denial and delivery is counted. A request
  is delivered same tick when quota is available; otherwise it is denied. There
  is no queue/coalescing/retry; deadline and queue delay are explicit. CPU, wall,
  RSS, shared encoder and whole-process scopes are stated, with child launch/startup/shutdown charged and encoder measured separately.
- **F4:** D118 states a different test from A5 and records D092 unchanged: A5
  found no declared Fly advantage and transient requests harmed its 4/64
  delivery scheduler; D118 tests this independent causal-pattern task under an
  8/256 policy-local allowance. At 16 targets/family, one hit moves family
  recall 6.25 pp and macro recall 0.893 pp. Results are directional only;
  paired intervals/episode bootstrap, precommitted second batch and explicit
  inconclusive rule prevent an overclaim or outcome-driven sample extension.
- **F5:** `STATE_MACHINE.md` maps synthetic tape/event identity/hidden predicate/
  policy-local workload to the legacy source/topic/cluster/reference/workload
  gates without jumping lifecycle states. Dev master/address mapping and two
  evaluator-held locked-seed commitments are pinned. The two 8-byte masters
  are held in external escrow; no episode, tape or locked dataset was generated.

## Artifacts

- Revised protocol: `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D118.md`
- Revised generator/mechanism/evaluator specification:
  `experiments/LAB-002-social-news-radar/synthetic-generator-spec-d118.md`
- Revised machine plan: `experiments/LAB-002-social-news-radar/synthetic-attention-plan-d118.json`
- Freeze-readiness matrix:
  `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_FREEZE_READINESS_D118.md`
- Static no-network fixture/test: `tests/synthetic_attention_d118/`
- Lifecycle mapping: D118 amendment in `STATE_MACHINE.md`
- Journal: `journal/2026-10-09-d118-synthetic-protocol-hardening.md`
- Checkpoint/pins: `experiments/LAB-002-social-news-radar/manifests/d118-synthetic-protocol-hardening/checkpoint.json`

Workstream B's D116 rights matrix remains separate and unresolved. It is not a
prerequisite to the synthetic path and no legal conclusion is made.

## Checks and disposition

Final checks: D118 fixture 3/3 PASS; browser-scouter mechanics regression 13/13
PASS; social-radar regression 89/89 PASS with the repository-documented
`PYTHONPATH=src`; machine-plan and fixture JSON parse PASS. `git diff --check`,
artifact pins and tracked-diff scope are recorded in the D118 checkpoint and
journal. A first D118 fixture run exposed one 15-element vector; it was corrected
to 16 and the clean rerun passed. An initial social-radar invocation without the
documented `src` import path failed collection; rerun with `PYTHONPATH=src`
passed. These checks validate documents/schema mechanics only; they are not a
generator validation, policy result, locked evaluation, or freeze approval.

**Decision:** keep LAB-002 at S10 / LAB_READY / UNFROZEN; A5 stays S99. Return
the pinned package for fresh independent review. Only after independent
acceptance may the owner separately authorize Protocol V0 freeze and a new S20
checkpoint. All later gates remain sequential. Workstream B remains separately
rights-gated.
