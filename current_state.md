---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S70
state: RUNNING
status: d090_one_fresh_s70_whole_stage_restart_authorized
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-088 independently reviews D-087 and records **S60 exit PASS**. Canonical
state transitions to **S70 — RUNNING**. This review opens the locked benchmark
state but does not execute it: **S70 locked execution had NOT begun at D-088**.
Locked Code/Fly contents/outcomes remain unopened in D-088 and no winner exists.

**D-089 S70 locked execution began, then the entire stage aborted.** The external stage is
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s70-d089-locked`.
Expected accounting is 896 streams x 5 repetitions x 2 controllers = 8,960
fresh processes. Only 5,039 successful process records were completed. The next
Fly process failed in the frozen isolation bootstrap before controller import or
warmup while reading `control/probe-release.json` (PermissionError 13).
Broker exit was 1; `complete.json` is absent. Full structural verification and
the post-run conformance suite did not run. This partial stage is retained but
is not accepted S70 evidence and cannot open S80. No outcome analysis occurred.

**D-090 owner/Rex decision authorizes one fresh whole-stage S70 restart.** The
restart must use a brand-new external destination and rerun all 8,960 processes
from the beginning under unchanged frozen sources. D-089 remains audit-only
failure evidence and its partial scientific outputs must not be merged, resumed,
selected, scored, or used in S80. If the one authorized fresh stage also aborts,
stop and return for a separate decision; do not launch a third stage automatically.

The D-085 clean-start chronology defect now has replacement evidence:
Final2 profile/mapping absent; zero Final2 SID matches on its entire owned tree
plus declared retained root checks (16,765 paths); no known Final2 process
remaining; new external destination; and unchanged frozen scientific/runtime pins.
One passing receipt was finalized and hash-pinned before preflight and controller
process 1. Native timestamps prove:

`receipt hash finalized < pin file persisted < preflight created < process 1`

Hash finalization preceded process 1 by **34.1236478 seconds**. The pin file
persisted 34.1235831 seconds before process 1. No separate or Final2 cleanup
ran during the certifying run. Normal D-084 per-process revocation and final
profile close remain unchanged.

The unchanged D-084 broker completed **336 dev streams x 5 fresh repetitions x
2 frozen controllers = 3,360 processes**, exit 0. The existing full offline
verifier passes: 688,128 frozen numeric rows, 3,440,640 quality rows,
all six D-077/D-079 legacy hashes exact, 142,797 native ACCESS_DENIED probes,
123,015 scheduler denials, 240 F11 checks, 20,220 SILENCE updates,
240 literal UNKNOWN events and 169,370 tainted suffix no-update rows.
Fresh CPython 3.14.4 conformance passes **54/54**, with no failures/errors/skips.

D-088 independently reran both checks from the D-087 commit. The fresh full
verifier again returns PASS and is byte-identical to the D-087 verifier receipt:
316,789 bytes, SHA-256
`5c239d559d49c80d8fa722e604965d76f2f3e7610b69638cd70677a8e21ad4b2`.
The fresh D-088 conformance run again passes **54/54**. Raw first-launch and file
timestamps independently reproduce the clean-start ordering and 34.1236478-second
receipt-to-process-1 gap.

Protocol V1 SHA-256 remains
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.
Code remains config 21, tuple (0.05,0.10,0.05,0.90,0.50), theta
`0x1.64b1e5e797e9ap+1`. Fly remains alpha=.05, beta=.01, KC OFF, theta
`0x1.b27a5bdadee8fp-3`. The complete D-087 execution source/runtime freeze
is byte-identical to D-084. No recalibration, reselection, threshold-pool
rebuild, algorithm, protocol, dataset, label, budget or metric change occurred.

Raw `process_time_ns` remains unchanged; fine CPU timing/cost is
**INCONCLUSIVE**, with no speed/cost advantage claim. Aggregate RSS includes
runtime/parser/guard/logger; structural numeric bytes are reported separately.

A first read-only prelaunch check stopped on an inaccessible historical PID
before any controller launch. Its failed receipt is preserved externally.
The fresh complete passing check resolved absent/reused PIDs using CIM creation
times and repeated every clean-start check. No cleanup was needed or performed.
There was one controller replacement run and no replacement smoke/calibration run.

D-084 Final3 remains retained mechanics evidence, rejected as certifying evidence
by D-085. D-088 independently accepts D-087 as the certifying S60 replacement;
this does not retroactively accept Final3.

## Main evidence

- [D-090 whole-stage restart authorization](journal/2026-10-06-d090-owner-rex-s70-whole-stage-restart-authorization.md)
- [D-089 aborted S70 journal](journal/2026-10-06-d089-s70-locked-execution.md)
- [D-089 aborted checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/checkpoint.json)
- [D-089 raw catalog and receipt pins](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/external-artifact-pins.json)
- [D-089 bounded failure review](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/failure-review.json)
- [D-089 actual provenance clarification](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/provenance-clarification.json)
- [D-088 independent exit review](journal/2026-10-06-d088-independent-d087-s60-exit-pass.md)
- [D-088 review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087-review-d088/checkpoint.json)
- [D-087 corrective journal](journal/2026-10-06-d087-lean-corrective-s60-replacement.md)
- [D-087 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/checkpoint.json)
- [D-087 clean-start receipt](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start.json)
- [D-087 receipt pin](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start.pin.json)
- [D-087 temporal ordering](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start-ordering.json)
- [D-087 full verification](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/independent-verification.json)
- [D-087 conformance](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/conformance.json)
- [D-087 source reuse attestation](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/source-risk-review.json)
- [D-087 artifact pins](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/external-artifact-pins.json)
- [D-087 unchanged source/runtime freeze](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/execution-source-freeze.json)
- [D-086 owner replan](journal/2026-10-06-d086-owner-lean-s60-to-s90-replan.md)
- [D-085 independent rejection](journal/2026-10-05-d085-independent-d084-s60-exit-review.md)
- [D-073 Protocol V1 freeze](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)

Raw replacement stage:
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s60-d087-corrective`.

## Exact next action

D-090 authorizes **one fresh whole-stage S70 restart** under unchanged frozen
sources. Use a brand-new external destination and rerun the complete 896 x 5 x 2
= 8,960-process schedule from process 1.

Preserve D-089 unchanged as audit-only failure evidence. Do not inspect its
scientific outcomes, resume it, merge it, select from it, or use any partial
D-089 quality/timing/cost rows in S80. Do not add retries or mechanical repair.

After a complete fresh stage, run the existing S70 structural verifier and
post-run conformance suite, preserve complete raw results/run manifests, then
stop before S80 analysis and hand off to Rex/GPT.

If this one authorized fresh stage also aborts, preserve it and stop. Do not
automatically launch a third S70 stage or change the frozen execution path.
