---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S20
state: EXPERIMENT_LOCKED
status: d073_a5_protocol_v1_frozen_implementation_not_started
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-073: owner/GPT final review passed; A5 Protocol V1 is FROZEN.**
Canonical transition **S10 -> S20 — EXPERIMENT_LOCKED** is scoped to
**A5 Habituation/Re-novelty only**, the sole active protocol/experiment.
Dedup/Novelty B is **planned/deferred + unfrozen**, with no active canonical state.
Returning to Dedup requires owner selection and new protocol work from S10;
it is not active S10 alongside A5 S20. Other characterization hypotheses are backlog.

After mandatory startup, read:

1. [D-073 journal](journal/2026-10-05-d073-a5-protocol-v1-freeze.md)
2. [A5 Protocol V1 freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
3. [Exact frozen content](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Exact D-072 commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes. The candidate file is not edited, renamed or rewritten.
Its pending-approval/S10 status wording is historical lifecycle metadata superseded
by D-073 only. Every algorithm, recipe, calibration/threshold choice, budget,
metric and gate remains exactly the pinned content.

## Complete / incomplete / risks

- Complete: exact owner-approved protocol freeze, immutable content pin, sole-active
  scope, canonical S20 transition and documentation/state checkpoint.
- Not started: generator/schema/harness implementation, materialized dataset/seals,
  label validation, Code/Fly implementation/calibration and runtime conformance.
- **Freeze is not a benchmark result. AL2020 local reproducibility is unproven;
  no comparative advantage or semantic news dedup claim.**
- Protocol approval is no longer a blocker. Future feasibility/data/runtime checks
  remain their state deliverables; contradictions require documented versioned
  protocol work, never a silent change to frozen choices.

## Binding scope and pauses

- Main pair: A5-Fly-AL2020-PN24-V1 vs A5-Code-Adaptive24-V1. AL2020 is a published
  Drosophila circuit-derived reduced model, not FlyWire simulation or proof that
  exact biological LN1→PN dynamics are true.
- A5-Engineered is not a contestant. LPLC2 v3.1 is not main A5-Fly or a third
  contestant. Frozen V1 contains no reference/fusion comparison.
- Luna and Code/EventGraph angle route stay paused. D-068/D-069 bundles remain
  immutable history. Supply WIP stays on archive/d069-supply-scope-wip-pre-d070 /
  d65216c; no implicit resume. The >=687 usable-angle target is unproven history,
  not an A5 metric. Dedup and other arenas are deferred planning, not S20 work.

## Exact next action — new Codex session only

**End the D-073 session after commit/push, clean tree and local main==origin/main.**
No implementation is allowed in this freeze-checkpoint session.

In a **new Codex session**, perform S20: **build the deterministic generator/schema/
harness according to frozen A5 Protocol V1 only, without changing protocol choices**.

1. Mandatory startup, then verify the frozen commit/blob/SHA-256/byte count before
   use. The exact Git blob is authoritative if checkout newline conversion differs;
   do not treat rewritten/normalized content as a silently changed protocol edition.
2. Implement only S20 acquisition/generator/schema/harness and prescribed split
   registry/seals. Keep raw exposures/labels outside the permitted shared payload.
   No Code/Fly contestant implementation/calibration or benchmark in S20.
3. S20 exit: reproducible dataset/schema. Then S30 labels/splits validation,
   S40 Code dev/freeze, S50 PN24/dev threshold/freeze, S60 dev conformance,
   S70 locked paired execution. No skipped states or locked-outcome tuning.

Provenance/history only: [D-072 journal](journal/2026-10-04-d072-a5-protocol-candidate-v1.md),
[D-071 research](experiments/LAB-001-fly-characterization/A5_FLY_CONTESTANT_RESEARCH_V1.md),
[D-070 journal](journal/2026-10-04-d070-characterization-dedup-replan.md),
[Characterization plan](experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md),
[deferred Dedup plan](experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md).
