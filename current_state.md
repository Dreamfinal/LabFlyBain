---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S60
state: BENCHMARK_READY
status: d085_s60_exit_failed_final3_cleanup_ordering_blocker
last_updated: 2026-10-05
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-085 independently reviews D-084 and records **S60 exit FAIL**. Canonical state
remains **S60 — BENCHMARK_READY**. S70 has not started, locked Code/Fly
controller execution remains closed, and no Code/Fly winner exists.

The decisive blocker is the interrupted-Final2 cleanup chronology. D-084 states
that the remaining Final2-owned AppContainer SID grants/profile were cleaned
before Smoke3/Final3 and that Final3 was unaffected. Raw external artifact and
process-creation times show otherwise: Final3 began at
2026-10-05T10:22:52.2596833+07:00, while the cleanup script was created at
10:48:19.6868943, its revoke log at 10:48:51.6235942, and its cleanup receipt
at 10:48:54.1115885. At least 1,263 Final3 launches had already occurred before
the cleanup script existed.

Final2, Smoke3 and Final3 use distinct AppContainer SIDs, and the current
after-the-fact state is clean: the Final2 profile mapping is absent and a live
read-only ACL search finds no Final2 SID on all 16,761 Final2-stage paths.
However that does not satisfy the S60 gate requiring no stale SID/profile/grants
and a demonstrably clean isolation state **before** Final3 starts. Final3 is
therefore not accepted as the certifying S60 run.

All frozen scientific baselines remain unchanged. Protocol V1 SHA-256 is
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.
Code remains config 21 with
`(0.05,0.10,0.05,0.90,0.50)` and theta
`0x1.64b1e5e797e9ap+1`. Fly remains alpha=.05, beta=.01, KC OFF, theta
`0x1.b27a5bdadee8fp-3`. No recalibration, reselection, threshold rebuilding,
protocol change, locked execution or winner claim is authorized.

Fresh CPython 3.14.4 conformance in D-085 passes **54/54** tests. The D-084 raw
Final3 stage structurally contains 336 streams x 5 repetitions x 2 controllers
= 3,360 fresh process identities, with 1,680 pair records and no S70/locked
execution seal. Those facts remain useful mechanics evidence but do not override
the isolation clean-start blocker.

`process_time_ns` remains the frozen timing method. Resolution-limited CPU
timing remains **INCONCLUSIVE** with no speed/cost advantage claim. Timer
resolution is not the D-085 blocker.

## Main evidence

- [D-085 independent review journal](journal/2026-10-05-d085-independent-d084-s60-exit-review.md)
- [D-085 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084-review-d085/checkpoint.json)
- [D-084 completion journal](journal/2026-10-05-d084-a5-s60-shared-harness-completion.md)
- [D-084 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/checkpoint.json)
- [D-084 independent verification](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/independent-verification.json)
- [D-084 source-risk review](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/source-risk-review.json)
- [D-084 conformance](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/conformance.json)
- [D-084 artifact pins](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/external-artifact-pins.json)
- [D-084 execution source freeze](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/execution-source-freeze.json)

The frozen review chain remains D-083/D-082/D-081/D-080/D-079/D-078/D-077/
D-076/D-075/D-074/D-073 plus the literal
[D-073 protocol manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json).

## Exact next action

Run a **new dev-only S60 final stage**, not S70. Before its preflight and first
controller launch, independently prove and pin that the interrupted Final2 SID
grants/profile are absent. Use a new external destination, keep Protocol V1 and
both frozen controllers unchanged, rerun the full offline verifier and 54-test
conformance suite, then request a new independent S60 exit review.

Only a passing S60 exit review may transition to S70 locked paired execution.
