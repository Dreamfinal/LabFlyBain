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

## LAB-001 stopping rule

Exact numeric thresholds will be frozen at S20. Structural rule: if a strong classical-code baseline is better than the fly system on Cost, Time, and Quality under equivalent inputs, stop fly expansion rather than proceeding to harder labs.
