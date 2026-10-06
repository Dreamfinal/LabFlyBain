---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S60
state: BENCHMARK_READY
status: d086_owner_lean_s60_exit_replan
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-086 records the owner's lean S60-to-S90 replan after D-085. Canonical state
remains **S60 — BENCHMARK_READY**. S70 has not started, locked Code/Fly
controller execution remains closed, and no Code/Fly winner exists.

D-086 does not change A5 Protocol V1 or add a new scientific gate. Its purpose is
to close only the D-085 clean-start chronology defect with minimal pre-launch
evidence, rerun the unchanged D-084 dev harness, and move promptly to S70/S80/S90.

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

- [D-086 owner lean S60-to-S90 replan](journal/2026-10-06-d086-owner-lean-s60-to-s90-replan.md)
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

Start a **new Codex execution session** for one lean corrective S60 replacement
run. Before controller process 1, prove only the missing D-085 clean-start facts:
Final2 profile/mapping absent, Final2 SID ACL grants zero on its declared owned
roots, no known Final2 process alive, replacement destination new, and frozen
pins unchanged. Write and hash one timestamped clean-start receipt before launch.

Then run the unchanged D-084 dev harness (336 x 5 x 2), the existing full offline
verifier, and the existing 54-test conformance suite. No recalibration, new metric,
new timer, new contestant, or new standalone S60 framework is authorized.

A subsequent independent Rex/GPT review should determine whether the D-085 blocker
is closed and the existing frozen S60 requirements still pass. If yes, transition
**S60 -> S70** without adding optional assurance gates. Then execute the frozen
locked benchmark at S70, analyze only predeclared metrics at S80, and make the
stop/continue decision at S90.
