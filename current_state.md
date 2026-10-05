---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S60
state: BENCHMARK_READY
status: d080_independent_fly_review_pass_s60_harness_pending
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-080: Rex/GPT independently reviewed D-079 and accepts the frozen Fly
baseline. State remains S60 — BENCHMARK_READY.** D-079's S50 -> S60 transition
stands without blocker. D-080 performs no S60 harness work and opens no locked
controller outcomes.

After mandatory startup read:

1. [D-080 review journal](journal/2026-10-05-d080-independent-d079-fly-review.md)
2. [D-080 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079-review-d080/checkpoint.json)
3. [D-079 journal](journal/2026-10-05-d079-a5-s50-fly-baseline-freeze.md)
4. [D-079 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json)
5. [Frozen Fly](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/selected-fly-config.json)
6. [D-078 Code review](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json)
7. [D-077 frozen Code](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selected-code-config.json)
8. [D-076 labels](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json),
   [D-074 data](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json),
   [D-073 freeze](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json) and
   [literal frozen protocol](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

Frozen protocol remains D-072 commit
`9672f30f2fcbb3bb89c29af6dcc5a510a22a1884`, blob
`606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`,
34,270 UTF-8/LF bytes.

## Frozen baselines

### Code — immutable D-077 / accepted D-078
- A5-Code-Adaptive24-V1 config 21
- tuple `(0.05,0.10,0.05,0.90,0.50)`
- theta `0x1.64b1e5e797e9ap+1` = 2.786679018099517
- `CALIBRATION_QUALIFIED`

### Fly — immutable D-079 / accepted D-080
- A5-Fly-AL2020-PN24-V1
- alpha=.05, beta=.01, KC OFF
- theta `0x1.b27a5bdadee8fp-3` = 0.2121474434060144
- `CALIBRATION_QUALIFIED`
- dev R=1.0, L=0.9484126984126985, Q=0.0, J=0.9828042328042329

No second Code/Fly calibration, selection or parameter/source adaptation is
allowed in the current protocol edition.

## D-080 independent evidence

- GitHub/local D-079 commit identity confirmed; startup clean 0/0.
- Frozen protocol/S20/S30/Code D-077/D-078 files are unchanged.
- D-079 committed/source/protocol and immutable Code pins: zero mismatches.
- Fresh Fly-specific tests: 13/13 PASS; complete A5 tests: 27/27 PASS.
- Independent objective rerank: M=325,105, 110 candidates, 26 qualified and the
  same frozen theta/metrics.
- D-079 post-freeze verifier rerun: PASS; all 110 candidate objectives and
  688,128 diagnostic rows semantically reconstructed.
- Fresh selected AppContainer replay `rex-d080` is byte/state/quality-identical:
  score SHA-256 `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`,
  state SHA-256 `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`,
  quality SHA-256 `bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178`.
- Fresh isolation again passes 36/36 ACCESS_DENIED=5 plus revoked metadata,
  inaccessible host proof, unwritable release channel, zero capabilities/no
  inherited handles/one process/single core.
- Numeric violations=0; resource ceilings pass. Windows process CPU timing remains
  quantized, so no speed/comparative claim exists.

Unfavorable dev behavior remains visible: F10 delivers 46/72 material onsets
(26 budget losses) and F09 g=1 reappearance hits 0/6. These are not repaired or
excluded.

## Exact next action

Start **S60 in a new dev-only session**. S60 is harness/conformance work, not the
locked benchmark.

1. Verify all D-080 through D-073 pins and both immutable baseline freezes.
2. Build/freeze the final shared runtime contract so Code and Fly consume
   equivalent permitted stored dev bytes through the same decoder/guard.
3. Validate request→scheduler→delivery instrumentation and deterministic quality
   logs for both baselines without changing controller state.
4. Validate S70 measurement methodology: warm-up/reset, fresh process, process
   affinity/order, CPU/RSS timing boundaries and resolution handling.
5. Prove locked streams/labels/outcomes remain inaccessible.
6. Dry-run/conformance on dev only. **No tuning, calibration or threshold change.**
7. Transition to S70 only if all systems consume equivalent permitted inputs and
   the measurement harness is ready.

Locked controller execution begins only at S70. Luna, A5-Engineered,
LPLC2/reference/fusion, Dedup/Novelty and Code/EventGraph angle work remain
paused/out of scope. No comparative Code/Fly winner exists yet.
