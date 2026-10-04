---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S50
state: FLY_READY
status: d077_code_frozen_s50_pending_independent_review
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-077: S40 Code baseline reproducible and frozen; canonical transition
S40 -> S50 — FLY_READY.** One dev-only score/selection cycle completed for exact
A5-Code-Adaptive24-V1. Two fresh-process selected replays and independent
post-freeze verification pass. Fly is not implemented; Rex/GPT review is the next
action before a separate S50 implementation session.

After mandatory startup, read:

1. [D-077 journal](journal/2026-10-05-d077-a5-s40-code-baseline-freeze.md)
2. [D-077 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json)
3. [Frozen Code config](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selected-code-config.json)
4. [All32 selection evidence](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selection.json)
5. [Reproducibility](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/reproducibility.json)
6. [Implementation/reproduction guide](experiments/LAB-001-fly-characterization/A5_CODE_S40_V1.md)
7. [D-076 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json) and
   [validation report](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/s30-validation.json)
8. [D-075 journal](journal/2026-10-05-d075-a5-s20-independent-audit-s30-transition.md),
   [D-074 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json),
   [D-073 freeze](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json) and
   [exact frozen content](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Exact frozen protocol remains D-072 commit
`9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes. No frozen protocol/data/label/metric/budget/gate changed.

## Complete / incomplete / risks

- S20 complete D-075: sealed reproducible D-074 data/schema, dual builds and pins.
- S30 complete D-076: independently validated final labels, stable eligibility,
  materiality/UNKNOWN/family/gap/twin/split semantics and minimum evidence.
- S40 complete D-077: 32 configs, 336 dev streams, 11,010,048 ticks in one cycle;
  3,824 candidates, 568 qualified; numeric violations=0, 14 focused tests PASS.
- Frozen config21 `(lambda_b,lambda_f,lambda_v,rho,kappa)`=
  `(0.05,0.10,0.05,0.90,0.50)`; theta `0x1.64b1e5e797e9ap+1`
  (2.786679018099517), CALIBRATION_QUALIFIED.
- Dev macro R=1.0, L=0.9880952380952381, Q=0.0, J=0.996031746031746.
  Two selected score/state/quality replays match; all24 jitter pairs pass.
- Measured resource acceptance PASS. Windows CPU timing is quantized; no inference
  speed/comparative advantage or locked benchmark/resource claim is established.
- Pending Rex/GPT independent D-077 review, then new-session S50 Fly implementation.
  No Fly or locked controller results exist. Subsequent S60/S70 gates remain.

## Isolation and immutable evidence

Scorer/evaluator/replays ran as separate zero-capability Windows AppContainers,
no inherited handles, one-process job and single core. Staged inputs are read-only;
only role output/private container storage is writable. Every actual process
proved native ACCESS_DENIED=5 for original locked/raw/ledger/locked/full labels,
original dev labels/evaluator, repository and other-role inputs before work.
Scorer receives anonymous stored dev payloads and no evaluator identities/labels.
Full score/quality logs and runtime remain external, pinned by D-077; summaries,
all threshold objectives and hashes are committed. Locked contents were not read.

Dev labels remain exact D-076: 336 lines / 330,024 bytes, SHA-256
`07cfc3084468b62df33c0fb4cd397002ef0936aaa6102312b64d3c325d0be4df`.
Locked audit labels remain external/pinned by D-076 and inaccessible to calibration;
S30 aggregate locked validation counts never become optimization feedback.
Historical D-074 whole-catalog checker uses immutable D-074 revision; adding S40
core/grid does not change original D-074 file pins. See the guide/journal.

## Binding scope and exact next action

Rex/GPT must independently verify D-077 checkpoint/source/runtime/dev-input pins,
recurrence/binary64/guards, real process isolation, all32 search/qualification/tie
order and selected score/state/quality replay/numeric/resource evidence. Record
review before separate S50 work. A needed reproduction uses the frozen selected
tuple/threshold and a NEW replay suffix; no second calibration/selection.

S50 scope after review is A5-Fly-AL2020-PN24-V1 under the unchanged protocol.
Code remains frozen. No locked controller outcomes before S70. Luna remains
paused; A5-Engineered, LPLC2 v3.1, reference/fusion contestants, Dedup/Novelty and
Code/EventGraph angle work remain outside scope. A contradiction requires a
documented versioned rollback, never silent repair.
