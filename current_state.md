---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S60
state: BENCHMARK_READY
status: d079_fly_frozen_s60_pending_independent_review
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-079: Fly path reproducible and frozen; S50 -> S60 — BENCHMARK_READY.**
Exact A5-Fly-AL2020-PN24-V1 completes one isolated dev threshold cycle and two
fresh selected replays. Qualified selection, semantic replay/numeric/resources
pass. No S60 work or locked controller execution in the S50-only session.

After mandatory startup read:

1. [D-079 journal](journal/2026-10-05-d079-a5-s50-fly-baseline-freeze.md)
2. [Checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json)
3. [Frozen Fly](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/selected-fly-config.json)
4. [Selection/objectives](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/selection.json)
5. [Reproducibility](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/reproducibility.json)
6. [Fly guide](experiments/LAB-001-fly-characterization/A5_FLY_S50_V1.md)
7. [D-078 Code review](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json),
   [D-077 Code freeze](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json)
8. [D-076 labels](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json),
   [D-074 data](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json),
   [D-073 protocol](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json) and
   [literal frozen protocol](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

## Complete / incomplete / risks

- S20 data and S30 labels independently accepted; source/input/label pins unchanged.
- S40 Code D-077 independently accepted D-078 and immutable: config 21,
  tuple (.05,.10,.05,.90,.50), theta 0x1.64b1e5e797e9ap+1,CALIBRATION_QUALIFIED.
  No Code execution/recalibration/selection or source change in D-079.
- S50 Fly frozen: alpha=.05, beta=.01,KC OFF,theta `0x1.b27a5bdadee8fp-3`
  =0.2121474434060144,CALIBRATION_QUALIFIED.110 candidates / 26 qualified.
- Dev macro R=1,L=0.9484126984126985,Q=0,J=0.9828042328042329.
  F10 budget delivery losses 26/72 remain visible; 1 tick gap reappearance misses
  retained separately. No family excluded or threshold cycle repeated.
- 13 synthetic 3.14.4 tests PASS; both selected score/state/quality replays match,
  all 688,128 diagnostic rows semantically verified,24 jitter pairs pass,
  SILENCE/UNKNOWN violations 0,numeric/resource gates PASS.
- New actual isolation proves 36 forbidden native denials per process plus denied
  probe metadata/raw proof reads and host release writes. Path-bearing metadata
  is revoked before contestant/evaluator import; original ACLs untouched.
- Timings remain quantized local diagnostics; no comparative/locked result or
  justified speed advantage. Later S60/S70 measurement/safety gates remain.
- Pending independent Rex/GPT D-079 review, then a NEW S60 dev-only conformance,
  fair-input/measurement-harness session. Locked execution begins only at S70.

## Immutable boundaries and exact next action

Rex/GPT audit D-079 pins,PN arithmetic/guard/conformance,actual isolation,
single pool/all candidate objectives/qualification/ties,frozen theta,replay
semantic/numeric/resource evidence and transition; record review BEFORE S60 work.
A necessary selected reproduction uses frozen theta and a NEW safe suffix only.
No Code/Fly calibration or selection repeats. Both baselines stay immutable.

Protocol remains D-072 commit 9672f30f2fcbb3bb89c29af6dcc5a510a22a1884,
blob 606ff3c418b1dd3bcb75d3cf348ae3c38352854d,34270 UTF8/LF bytes,
SHA256 797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739.
Exact D-076 dev labels 336 lines / 330024 bytes,
SHA256 07cfc3084468b62df33c0fb4cd397002ef0936aaa6102312b64d3c325d0be4df.
Full logs/runtime remain external and checkpoint-pinned. Locked contents were not
opened; locked labels/S30 aggregate validation never become optimization feedback.
Luna,A5-Engineered,LPLC2/reference/fusion,Dedup/Novelty and angle route stay paused.
Any contradiction requires documented versioned rollback, never silent repair.
