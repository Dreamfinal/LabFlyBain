---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S50
state: FLY_READY
status: d078_independent_code_review_pass_s50_fly_pending
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-078: Rex/GPT independently reviewed D-077 and accepts the frozen Code
baseline. State remains S50 — FLY_READY.** No Fly implementation occurs in the
review. D-077's S40 -> S50 transition stands without blocker.

After mandatory startup, read:

1. [D-078 review journal](journal/2026-10-05-d078-independent-d077-code-review.md)
2. [D-078 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json)
3. [D-077 journal](journal/2026-10-05-d077-a5-s40-code-baseline-freeze.md)
4. [D-077 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json)
5. [Frozen Code config](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selected-code-config.json)
6. [D-076 checkpoint/report](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json)
7. [D-074 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json)
8. [D-073 freeze](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json) and
   [exact frozen protocol](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Frozen protocol remains exact D-072 bytes:
commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`,
blob `606ff3c418b1dd3bcb75d3cf348ae3c38352854d`,
SHA-256 `797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes.

## Complete / incomplete / risks

- S20 complete and independently reviewed: deterministic sealed data/schema.
- S30 complete and independently reviewed: final labels/stable/split semantics.
- S40 complete D-077 and independently accepted D-078.
- Frozen Code config21:
  `(lambda_b,lambda_f,lambda_v,rho,kappa)=(0.05,0.10,0.05,0.90,0.50)`;
  theta `0x1.64b1e5e797e9ap+1` = 2.786679018099517;
  `CALIBRATION_QUALIFIED`.
- Independent all-candidate rerank: 3,824 candidates / 568 qualified and the
  same selected config/theta/objective.
- Fresh D-078 AppContainer selected replay is byte/state/quality identical to
  D-077 calibration/replays; isolation probes 27/27 native ACCESS_DENIED=5;
  numeric violations=0.
- Windows process CPU timing remains quantized. No speed/comparative advantage is
  claimed; S60/S70 measurement validity/resource comparison remain later gates.
- **Pending S50:** implement/freeze A5-Fly-AL2020-PN24-V1 on dev only.
  No Fly exists yet.

## Immutable Code boundary

Code is frozen at D-077 after D-078 review:
- config index 21;
- selected tuple and theta above;
- source/config/runtime/dev-input and selection evidence pinned by D-077;
- no second Code calibration, selection, heuristic or parameter change is allowed.

Any material Code change creates a new baseline/protocol path and invalidates
comparison with the frozen D-077 baseline.

## Exact next action

Start **S50 Fly implementation in a new session**.

1. Mandatory startup and verify D-078/D-077/D-076/D-074/D-073 pins.
2. Keep frozen Code completely untouched; do not recalibrate or rerun selection.
3. Build exact frozen `A5-Fly-AL2020-PN24-V1` from Protocol V1 section 3 only:
   PN24 negative-image recurrence, alpha=0.05, beta=0.01, KC OFF, declared
   binary64/order/reset/guard semantics and no added adaptation/cache/surprise rule.
4. Use only sealed dev contestant bytes and pinned dev labels under locked-data
   isolation for the single frozen Fly threshold-selection cycle.
5. Freeze Fly source/config/theta/runtime and deterministic replay/conformance
   evidence. Transition to S60 only if the Fly path is reproducible and frozen.
6. Do not open locked Code/Fly outcomes before S70.

Luna, A5-Engineered, LPLC2 v3.1/reference/fusion, Dedup/Novelty and the
Code/EventGraph angle route remain paused/out of scope.
