# D-070 — Freeze angle expansion; replan around Fly characterization and newsroom dedup

Date: 2026-10-04
State: S10 — LAB_READY

## Owner decision

The owner does not treat Code leading the current angle route as a failure. A
future newsroom may use Code + Fly + Luna together. The immediate research problem
is that the project has spent substantial effort making deterministic Code and
EventGraph stronger while several hypotheses about Fly's distinctive value remain
untested.

D-070 therefore pauses further angle-pipeline expansion at D-069 and returns to
the first research question: **where, if anywhere, is Fly measurably better than
or complementary to bounded deterministic Code?**

A second authorized arena addresses a direct business problem: separate scout and
writer agents can independently write the same story. Test whether Fly-like
habituation/novelty state can help suppress duplicates without rigidly killing
material updates.

## Active arenas

1. **Fly Characterization** — weak temporal accumulation, fixed attention budget,
   noise robustness, unseen combinations, habituation/re-novelty, bounded memory,
   complementarity, and local latency/throughput.
2. **Dedup / Novelty** — gray-zone duplicate suppression vs UPDATE/NEW_STORY safety,
   with False Suppress treated separately from duplicate leakage.

Plans:
- `experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md`
- `experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md`

## Competitor decision

Both arenas are **Code vs Fly** in this phase, with deterministic Code+Fly
combination permitted for complementarity analysis.

**Luna is paused and is not a contestant** in either D-070 arena. Old Luna results
remain historical evidence only. No new Luna run is authorized by D-070.

The old angle-production Code route is frozen as a historical reference at D-069.
Each new arena may define one bounded strong Code baseline on its own frozen
sensory contract, but that baseline cannot be endlessly improved after seeing Fly
evaluation failures. A stronger Code becomes a new version and requires a paired
rerun.

## EventGraph boundary

D-070 explicitly avoids giving Code/Fly prebuilt candidate relations from the old
EventGraph angle pipeline. The characterization question begins after a common
minimal structured sensory frontend. Both contestants receive the same online
observations and must manage their own state/attention decisions.

This does not claim Fly can understand raw language. Raw-text semantics remain a
separate system concern.

## Sweep / preservation

- D-063–D-069 angle-generation development is **paused historical work**, not the
  active next action.
- Do not continue a third AtomicFact scope, mechanism layer, structural drop-one,
  or 686 angle replay under D-070.
- The D-068 Workforce and D-069 Product qualified bundles remain immutable and are
  not deleted.
- >=687 usable angles remains an unresolved business target of the paused angle
  route, not a D-070 benchmark target.
- Matrix-v11, Atomic qualification, and prior journals/artifacts remain audit
  history; they are removed from the active handoff path.
- The in-progress untracked Supply-scope work discovered during this replan was
  preserved rather than deleted on branch
  `archive/d069-supply-scope-wip-pre-d070`, commit `d65216c`. It is not active
  on main and must not be resumed unless the owner explicitly reopens that route.

## Evidence status

No new Code/Fly characterization or dedup benchmark was run in D-070. This is a
protocol/research-direction checkpoint.

Current evidence still does **not** prove:
- that Fly is slower than Code under a fair identical benchmark;
- that Fly is faster than Luna under a fair identical benchmark;
- weak-signal accumulation advantage;
- attention-budget advantage;
- noise robustness advantage;
- unseen-combination advantage;
- habituation/novelty advantage;
- bounded-memory advantage;
- dedup/update advantage;
- Code+Fly complementarity;
- >=687 usable angles.

Historical observations may motivate hypotheses but are not upgraded into
benchmark claims.

## Exact next action for a fresh session

Stay in S10. Do not resume angle scope expansion.

First freeze the common experiment contracts, not implementation:

1. define `SensoryEventV1` and the online contestant interface;
2. freeze one small characterization protocol (recommended first:
   A5 habituation/re-novelty or A2 fixed attention budget);
3. freeze the dedup label/action taxonomy and Layer-0 exact-dedup boundary;
4. define dev vs locked evaluation data and resource budgets;
5. define strong bounded Code baseline V1 and Fly configuration rules;
6. freeze numeric metrics/go-no-go interpretation before entering S20.

No Luna, no third scope, no mechanism/angle replay during this design block.
