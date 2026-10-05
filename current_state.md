---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S60
state: BENCHMARK_READY
status: d083_owner_replan_timer_nonblocking_shared_harness_pending
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**D-083: owner business-priority replan — timer resolution is not a stop-work gate.
State remains S60 — BENCHMARK_READY; S70 has not begun.** Exact A5 Protocol V1
and both frozen baselines remain unchanged. The 10ms p99/100ms maximum and
`process_time_ns` method remain frozen scientific requirements; if local timing
stays resolution-limited, retain raw evidence and report that timing/cost result
as INCONCLUSIVE. Do not substitute another timer or claim a speed/cost advantage.

The practical business lens is broader: seconds-class full wall time remains
operationally interesting to the owner. This does not alter A5 claim gates, and
owner observations about much slower Luna High workflows are context only, not an
A5 Luna benchmark result; Luna remains paused. The actual unfinished S60 gate is
the shared Code/Fly fair-input/conformance/measurement harness.

Read the [D-083 journal](journal/2026-10-05-d083-owner-s60-business-priority-replan.md)
and [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d083/checkpoint.json)
first.

**D-082: independent D-081 review validates the timer diagnosis but rejects it as
a standalone S60 -> S70 execution blocker. S60 exit still FAILS; state remains
S60 — BENCHMARK_READY and S70 has not begun.** Frozen protocol/Code/Fly/data/
labels remain unchanged. The committed D-081 evidence reconstructs 2,628,838 raw
clock rows and 170 native denials; a fresh D-082 synthetic recheck reconstructs
2,696,865 rows and 170 denials, with a 15.625ms positive CPU accounting step/GCD
in all five fresh processes. Frozen Protocol Section 9 explicitly classifies
resolution-limited timing as INCONCLUSIVE, so the coarse timer cannot support a
speed/cost advantage but does not by itself forbid S70. The actual S60 blocker is
that the final shared input/guard/scheduler/logging/replay/controller-isolation/
resource/timing-order harness remains NOT_RUN/NOT_FROZEN.

Read the [D-082 review journal](journal/2026-10-05-d082-independent-d081-s60-review.md)
and [review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081-review-d082/checkpoint.json)
first. No Code/Fly calibration, controller execution, dataset replay or locked
outcome is performed in D-082.

**D-081: S60 -> S70 is BLOCKED on local CPU measurement validity. State remains
S60 — BENCHMARK_READY.** Five fresh isolated synthetic probes using the complete
D-079-pinned runtime observe 15.625ms CPU accounting steps despite advertised
100ns resolution. Raw zero p99 cannot certify the 10ms limit or narrow numeric
cost attribution. No Code/Fly controller or dataset is executed in D-081.

For D-081 evidence read the [D-081 journal](journal/2026-10-05-d081-a5-s60-timing-blocker.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081/checkpoint.json),
then the accepted baseline references below. Final shared S60 controller
harness/conformance remains incomplete and unfrozen. This is measurement
inability on this host, not controller ceiling failure or comparative evidence.

**D-080: Rex/GPT independently reviewed D-079 and accepts the frozen Fly
baseline. State remains S60 — BENCHMARK_READY.** D-079's S50 -> S60 transition
stands without blocker. D-080 performs no S60 harness work and opens no locked
controller outcomes.

After mandatory startup read:

1. [D-083 owner replan journal](journal/2026-10-05-d083-owner-s60-business-priority-replan.md)
2. [D-083 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d083/checkpoint.json)
3. [D-082 review journal](journal/2026-10-05-d082-independent-d081-s60-review.md)
4. [D-082 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081-review-d082/checkpoint.json)
5. [D-081 journal](journal/2026-10-05-d081-a5-s60-timing-blocker.md)
6. [D-081 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081/checkpoint.json)
7. [D-080 review journal](journal/2026-10-05-d080-independent-d079-fly-review.md)
8. [D-080 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079-review-d080/checkpoint.json)
9. [D-079 journal](journal/2026-10-05-d079-a5-s50-fly-baseline-freeze.md)
10. [D-079 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json)
11. [Frozen Fly](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/selected-fly-config.json)
12. [D-078 Code review](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json)
13. [D-077 frozen Code](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/selected-code-config.json)
14. [D-076 labels](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json),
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

1. Start a NEW Codex S60 completion session from D-083; preserve exact A5 Protocol
   V1 and both D-077/D-079 frozen baselines with no recalibration or repair.
2. Build and prove the dev-only final shared decoder/guard/reset/input contract,
   paired byte/order/tick equivalence, common scheduler, deterministic logging,
   frozen-output replay, controller isolation, F11/SILENCE/UNKNOWN conformance,
   RSS/resource accounting and warm-up/reset/five-repetition/order timing wiring.
3. Keep `process_time_ns` unchanged. Timer resolution must not halt harness work;
   retain raw timing evidence and classify unresolved fine CPU/cost conclusions as
   INCONCLUSIVE. Full wall time remains separately reported and operationally useful.
4. After Codex completes S60, perform a new independent Rex/GPT exit review. Only
   then, if fair-input/harness gates pass, transition to S70 and open locked paired
   controller execution.

Locked controller execution begins only at S70. Luna, A5-Engineered,
LPLC2/reference/fusion, Dedup/Novelty and Code/EventGraph angle work remain
paused/out of scope. No comparative Code/Fly winner exists yet.
