---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-A5-habituation-renovelty
active_protocol: A5_PROTOCOL_V1
state_id: S90
state: DECISION
status: d092_s80_analysis_complete_no_declared_fly_advantage
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-092 completes reproducible S80 analysis of the accepted D-091 locked stage.
Canonical state transitions **S80 — ANALYZING -> S90 — DECISION**.

D-089 remains audit-only aborted evidence and its scientific outputs were not
opened or included. D-092 uses only the complete D-091 stage plus the frozen
D-076 locked evaluator labels and the predeclared Protocol V1 formulas.

## Locked result

Both controllers pass the frozen controller/attention safety thresholds.

Primary quality:
- Code material onset recall = **1.0000**
- Fly material onset recall = **1.0000**
- Code deadline delivery recall = **0.995536**
- Fly deadline delivery recall = **0.933036**
- Code stable repeat/nuisance request rate = **0.0000**
- Fly stable repeat/nuisance request rate = **0.0000**
- both initial recalls = **1.0000**

Fly-minus-Code paired 95% bootstrap:
- stable-request difference: [0.0000, 0.0000]
- onset-recall difference: [0.0000, 0.0000]
- delivery-recall difference: [-0.072917, -0.050595]

Therefore the frozen **quality advantage gate FAILS**. No material-family
subgroup advantage passes.

The quality difference is F10 delivery. Both controllers request all 192/192
material onsets. Code delivers 186/192 (96.875%); Fly delivers 102/192
(53.125%). Fly emits many more transient requests, causing more scheduler
denials under the common 4/64 budget.

## Dynamics and resources

Fly passes the declared dynamics characterization gates:
- F01 habituation ratio median = **0.197988** (PASS)
- F09 g=256 recovery median = **0.936404** (PASS)

Formal CPU cost remains **INCONCLUSIVE** because frozen process_time_ns
is resolution-limited. No cost/speed advantage may be claimed.

Descriptive full-wall medians:
- Code = **154.183 ms**
- Fly = **70.082 ms**

Maximum incremental peak RSS:
- Code = **6,823,936 bytes**
- Fly = **6,643,712 bytes**

These latency/memory observations are operational context, not a declared
Protocol V1 advantage gate.

F05 and F13 each contain 128 raw material transitions lost by the frozen sensory
representation; both controllers deliver 0/128 in each. This is a representation
scope limit, not a controller comparison.

## Main evidence

- [D-092 S80 journal](journal/2026-10-06-d092-s80-locked-analysis.md)
- [D-092 analysis](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/analysis.json)
- [D-092 validation](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/validation.json)
- [D-092 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json)
- [D-091 S70 checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json)
- [A5 Protocol V1](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)

## Exact next action

Make the S90 continue/redesign/stop decision from frozen evidence.

D-092 recommendation: **park A5 without retuning** because no declared Fly
quality or cost advantage passed. Preserve the positive biological dynamics and
descriptive latency/memory observations as possible motivation for a separate,
newly frozen future hypothesis (for example fixed attention-budget/latency), not
as an A5 win.

Do not retune A5, add contestants, reinterpret the CPU timer, or promote
descriptive full-wall/memory differences into a formal superiority claim.
