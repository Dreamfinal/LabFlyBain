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


## LAB-001 D-075 S20 exit review and S30 transition

D-075 independently revalidated D-074 against the exact frozen A5 Protocol V1:
protocol/runtime/source pins, sealed split registry, exact recipe/normalization,
contestant/evaluator boundary, whole-file regeneration and allowed-prefix target
consistency all pass. The S20 exit gate, **reproducible dataset/schema available**,
is satisfied. Canonical A5 state is therefore **S30 — DATA_READY**.

S30 is limited to data quality and integrity work: final evaluator-label
adjudication, 128-known-OBS stable-context eligibility, materiality/raw-loss
accounting, UNKNOWN history, family/gap/twin weighting, minimum evidence and
dev/locked split integrity. No Code/Fly implementation, threshold selection,
calibration, controller execution or locked outcomes are authorized in S30.

The sealed bundle's dev-only Python accessor is not an OS/process sandbox.
Locked-data process isolation must be proven before calibration/runtime use; this
later gate does not invalidate the completed S20 reproducibility/schema exit.
Any contradiction with frozen V1 blocks progression and requires documented
versioned protocol work rather than a silent repair.
