---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S20
state: EXPERIMENT_LOCKED
status: d074_a5_s20_dataset_sealed_reproducible_s30_pending
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-074: S20 deterministic data construction is complete and sealed; remain S20.**
Two full builds regenerate identical bytes, with independent recipe/wire validation.
S30 final label/stable-context/split validation remains pending. No contestant,
calibration, controller outcome or benchmark exists from this checkpoint.

**D-073: owner/GPT final review passed; A5 Protocol V1 is FROZEN.**
Canonical transition **S10 -> S20 — EXPERIMENT_LOCKED** is scoped to
**A5 Habituation/Re-novelty only**, the sole active protocol/experiment.
Dedup/Novelty B is **planned/deferred + unfrozen**, with no active canonical state.
Returning to Dedup requires owner selection and new protocol work from S10;
it is not active S10 alongside A5 S20. Other characterization hypotheses are backlog.

After mandatory startup, read:

1. [D-074 journal](journal/2026-10-05-d074-a5-s20-data-materialization.md)
2. [D-074 data checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json)
3. [D-073 journal](journal/2026-10-05-d073-a5-protocol-v1-freeze.md)
4. [A5 Protocol V1 freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
5. [Exact frozen content](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Exact D-072 commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes. The candidate file is not edited, renamed or rewritten.
Its pending-approval/S10 status wording is historical lifecycle metadata superseded
by D-073 only. Every algorithm, recipe, calibration/threshold choice, budget,
metric and gate remains exactly the pinned content.

## Complete / incomplete / risks

- Complete: immutable protocol pins; S20 generator/bin builder/wire schema,
  independent construction validator, dev-only bytes accessor, 312 dev/832 locked
  primary runs plus 24/64 F11 jitter twins; exact stream/per-payload hashes,
  source/config/schema/runtime pins, frozen split registry and byte seals; two
  byte-identical full builds; payload firewall/allowed-prefix checks and S20 tests.
- Pending: S30 final labels, stable-context eligibility and split integrity
  validation; S40 Code, S50 Fly, S60 runtime/controller conformance, S70 execution.
  Constructor evidence is not a completed S30 gate. No controller was executed.
- **Freeze is not a benchmark result. AL2020 local reproducibility is unproven;
  no comparative advantage or semantic news dedup claim.**
- No frozen-protocol contradiction or S20 blocker was found. Future data/runtime checks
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

## Exact next action

This owner-scoped session performs **S20 only**; D-074 does not transition states.
S20 exit evidence is ready for the next recorded **S20 -> S30** transition.

1. Mandatory startup, then verify original protocol pins and the D-074 checkpoint,
   source/config/schema/interpreter hashes, registry and dataset seal. Materialized
   data live externally at the exact paths in `checkpoint.json`; regenerate to a
   new directory if unavailable, never rewrite sealed outputs or substitute seeds.
2. When beginning the next authorized state, record S20 -> S30 and independently
   validate final evaluator labels, 128-known-OBS stable-context eligibility,
   prototype-distance/materiality/raw-loss accounting, unknown-prefix/suffix rules,
   family/gap/twin weighting and dev/locked split integrity. Preserve all families.
   No controller, thresholds, calibration or locked outcomes in S30.
3. Only after S30 passes: S40 Code dev/freeze, S50 independent PN24/dev threshold/
   freeze, S60 dev conformance, S70 locked paired execution. No skipped states.
   Contradictions stop the experiment and require versioned protocol work.

Provenance/history only: [D-072 journal](journal/2026-10-04-d072-a5-protocol-candidate-v1.md),
[D-071 research](experiments/LAB-001-fly-characterization/A5_FLY_CONTESTANT_RESEARCH_V1.md),
[D-070 journal](journal/2026-10-04-d070-characterization-dedup-replan.md),
[Characterization plan](experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md),
[deferred Dedup plan](experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md).
