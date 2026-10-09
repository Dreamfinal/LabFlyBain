# D-124 — Three-defect S10 freeze correction

Date: 2026-10-09 (Asia/Bangkok)
Base checkpoint: `1b855ec9db528961c425294ea42581c66f8b4013`
State before/after: **LAB-002 S10 / LAB_READY / UNFROZEN**; A5 **S99 archived**.
Verdict: **FREEZE_CANDIDATE** pending fresh independent review and separate owner freeze approval.

## C1 — Executable ROUTE ledger

D123 showed D122's five-request/four-delivery/one-denial claim could not exhaust an eight-token episode quota, and its ticks were out of order. D124 replaces the hand-flagged trace with action inputs only, chronological ticks grouped by episode, and replay through a ledger reset to eight tokens per episode. The four-positive/1,024-opportunity example now computes **12 requested, 10 delivered, 2 denied, 2 on-time successes, 1 late target, 10 false requests, and 8 false deliveries**. Episode 0 has ten route actions: the first eight deliver; denials nine and ten follow eight same-episode deliveries. Replay derives premature (1), duplicate (7), wrong-group (1), late and success classifications from target truth and tick order. D124 rejects the old five-action 4/1 denial claim, unsorted ticks, and action rows that supply outcome flags.

## C2 — Global Code Pareto fairness

D124 computes the Code Pareto frontier over all 32 once-scored DEV configurations. Before any symmetric band match, each Fly point is vetoed if any Code point has at least its recall and no greater ROUTE fraction; exact ties are also marked `NOT_COMPETITIVE`. The veto applies outside the existing A/B tolerances. Remaining matches use only frontier points and the unchanged tolerances: A 0.005 route fraction, B 0.02 recall. Deterministic tie rules are specified. If all Fly points are vetoed the condition is `NOT_COMPETITIVE`; if a surviving point has no frontier match it is `NOT_MATCHED`; otherwise it is `MATCHED`.

D123's A and B outside-band dominators now produce `NOT_COMPETITIVE`, blocking those apparent Fly advantages. The full frontier, per-Fly dispositions and selected pairs freeze on DEV. Locked analysis and `CODE_DOMINATES` use the same frozen frontier-selected tuple pairs/statuses with no selection, recomputation or rematching.

The first independent D124 review identified overlapping wording in the machine plan's generic `NOT_MATCHED` rule. D124 follow-up makes disposition precedence explicit: all Fly tuples vetoed means `NOT_COMPETITIVE`; `NOT_MATCHED` requires at least one surviving tuple without an eligible comparator; otherwise `MATCHED`. A regression locks this distinction to the all-vetoed C2 case.

## C3 — Unique episode identity

Pair-shared `recipe_slot` mapping is now limited to recipe streams 1–6. Episode IDs use `episode_identity_v1` with `(family_index, literal episode_index, stream=7, ordinal=0)`, explicitly outside pair-shared addressing. Static PRNG enumeration verifies 448 unique IDs for all DEV episode addresses. A split-level duplicate causes `EPISODE_ID_COLLISION`, with no retry or rekey. Evaluator sidecars join by `(split_namespace, episode_id)` and validate the stored family/index address; duplicate keys and mismatched addresses reject. D120's seed custody, locked batches and bootstrap inputs are unchanged.

## Verification

- D124 focused static tests: **22/22 PASS** (including disposition-precedence follow-up).
- D122 historical fixtures: **16/16 PASS**.
- D120 fixtures: **9/9 PASS**.
- D118 fixtures: **3/3 PASS**.
- D108 browser mechanics: **13/13 PASS**.
- Social-radar regressions (`PYTHONPATH=src`): **89/89 PASS**.
- Total freshly run tests: **152/152 PASS**.
- JSON/schema consistency, 448-ID vector, artifact pins, `DECISIONS.md` append-only and `git diff --check`: **PASS**.

No generator, controller or policy was implemented or executed. No synthetic episode tape, locked dataset, winner benchmark, social raw content, FlyWire source or A5 controller was accessed or changed.

## Boundary and next step

D124 closes only C1/C2/C3 as an S10 correction. Fresh Rex/GPT independent review returned **FREEZE_CANDIDATE** for commit `54e64a30c4aadd2601de1a5e482d2a9938810356`. LAB-002 remains **S10 / UNFROZEN**, A5 remains **S99 archived**, Protocol freeze and S20 remain closed. Owner freeze authorization remains a separate decision.
