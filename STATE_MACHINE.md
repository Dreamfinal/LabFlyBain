# State Machine

The lab lifecycle is sequential. `current_state.md` stores the single active state.

| State | Name | Allowed work | Exit gate |
|---|---|---|---|
| S00 | UNINITIALIZED | repository creation only | lab skeleton exists |
| S10 | LAB_READY | refine protocol, research dependencies, inventory data; no benchmark claims | hypothesis, competitors, metrics, dataset plan, and stop criteria frozen |
| S20 | EXPERIMENT_LOCKED | implement harness and acquisition only | reproducible dataset/schema available |
| S30 | DATA_READY | validate labels/splits; no tuning on holdout | data quality checks pass |
| S40 | BASELINES_READY | implement/tune classical code and LLM baseline on development split | baselines reproducible and frozen |
| S50 | FLY_READY | implement fly encoder/circuit and freeze parameters | fly path reproducible and frozen |
| S60 | BENCHMARK_READY | dry-run measurement harness only | all systems consume equivalent permitted inputs |
| S70 | RUNNING | execute frozen benchmark | complete raw results + run manifests |
| S80 | ANALYZING | calculate Cost/Time/Quality; no retuning | analysis reproducible |
| S90 | DECISION | decide continue / redesign / stop | decision + evidence recorded |
| S99 | ARCHIVED | preservation only | terminal |

## Transition rules

- Never tune any system on the final holdout set.
- Any material protocol change after S20 requires returning to S10/S20 and documenting why.
- Any material feature/schema change after S40 invalidates comparable frozen baseline results.
- A failed prerequisite blocks transition; record it in `current_state.md`.
- Results must distinguish measured facts from interpretation.

## LAB-001 D-073 sole-active A5 scope

D-073 supersedes D-070's combined characterization/dedup S10 gate. Owner/GPT
approved the exact D-072 content as A5 Protocol V1; canonical state transitions
S10 -> S20 for **A5 Habituation/Re-novelty only**, the sole active experiment.
The [freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
pins unchanged content; hypotheses, competitors, dataset plan, metrics, budgets
and stop criteria meet the S10 protocol-freeze exit gate.

There is exactly one active canonical state. Dedup/Novelty B is planned/deferred
and unfrozen, with no simultaneous active S10. Reopening it requires owner
selection and new protocol work from S10 under the canonical lifecycle. Other
characterization arenas remain backlog, not active S20 scopes.

D-073 itself is documentation/state only: no implementation in the freeze session.
Next S20 acquisition/generator/schema/harness work starts in a new Codex session,
according to frozen choices. S20 does not authorize Code/Fly contestant implementation,
calibration or benchmark execution. Preserve remaining sequential state gates.
Freeze is not a benchmark result, local reproduction proof or advantage claim.

Binding pauses and fairness retained from D-070:
- Luna is not a contestant;
- the D-063–D-069 angle route is paused;
- Code and Fly must consume equivalent permitted online sensory input;
- a Code baseline is frozen before the paired evaluation rather than continually
  improved after observing Fly results.
- A5-Engineered is not a contestant; LPLC2 v3.1 is not main A5-Fly and no reference
  or fusion contestant is added to frozen V1.
- Generic S40 LLM wording does not require Luna in this A5 protocol; its approved
  pair is Code-Adaptive24 vs Fly-AL2020-PN24 only.

Structural stop rule: if strong bounded Code matches or dominates Fly on Cost,
Time, Quality and resource use in the regimes selected as Fly's best-fit tasks,
stop forcing Fly into that role. Continue only for a non-dominated point or useful
Code+Fly complementarity.
