# D-148 — S40 semantics-preserving Code child performance correction

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Authority: D147 hard CPU ceiling blocker
Correction commit: `2571b31`

## Result

**D147's implementation CPU blocker is corrected with measured headroom.**

D148 does not run the official Code-32 DEVELOPMENT selection grid. D146 is
consumed historical run authority and must not be rerun. No Code winner or
Pareto frontier exists yet.

## Correction

The frozen Code equations/grid/actions/scoring/objective/tie/Pareto rules are
unchanged. The S40 child implementation removes overhead only:

- the parent still fail-closed validates canonical wire bytes before release;
- the child extracts only the two policy-visible canonical byte vectors instead
  of importing/using generic JSON decoding;
- fixed bounds/state arithmetic is inlined and maximum-score tracking avoids a
  temporary score list;
- the S40 bootstrap uses the inherited fixed 32-hex nonce and three-digit tick
  widths directly and precomputes delimiter-safe `R00..R15` payloads.

D145 ASCII framing semantics remain unchanged.
## Exact semantic equivalence

A versioned independent probe compares the optimized child against the trusted
`CodePolicy` reference for every state update and action.

Coverage:
- 32 Code configurations;
- 4 deterministic independent synthetic 256-tick tapes;
- 32,768 policy ticks;
- action equality at every tick;
- full `m/c/a/d/prior_nonzero` state equality at every tick.

Result: **PASS**.

The S40 unit suite also includes a full 256-tick all-config state/action
equivalence regression.

## Clean-worktree resource proof

The correction was committed first at `2571b31`, then tested from a fresh
detached clean worktree.

The versioned stress probe ran:
- all 32 configurations;
- two dense deterministic synthetic tapes;
- both AppContainer lanes;
- 128 fresh isolated children total.

Results:
- max process CPU: **0.0625 s**;
- frozen CPU hard ceiling: 0.1000 s;
- max peak RSS: **11,091,968 bytes**;
- frozen RSS ceiling: 67,108,864 bytes;
- all one-core: true;
- all input/consumed hashes equal: true;
- no capabilities / no tape or truth file grants;
- verdict: **PASS**.
## Delimiter-safe transport retained

A clean-worktree real AppContainer transport smoke again forced ROUTE groups
0..15 in order.

Results:
- group 10 received correctly in both lanes;
- all groups 0..15 correct;
- both 256-action streams equal;
- all remaining actions SKIP;
- max process CPU: 0.015625 s;
- max peak RSS: 10,825,728 bytes;
- verdict: PASS.

## Inherited regression gates

After optimization:
- S40: 12/12 PASS;
- D124 frozen contract: 22/22 PASS;
- S20 regression: 15/15 PASS;
- S30 validator unit suite: 6/6 PASS.

The clean correction worktree remained Git-clean after all checks.

## Data/source custody

D148 changes only:
- `src/lab002_code_s40.py`;
- S40 regression tests;
- versioned D148 equivalence/resource probe.

`scripts/lab002_s40.py`, frozen S20 source and all five canonical DEVELOPMENT
artifacts remain unchanged. Protocol V1 and the 100 ms hard ceiling are
unchanged.

No official DEV selection retry, Fly work, locked data, benchmark or S50
transition occurred.

## Exact next

Commit D148 evidence, then freeze a **new D149 one-pass Code-32 DEVELOPMENT
run plan** referencing correction commit `2571b31`. D143 and D146 must not be
rerun. Only after D149 is committed and pushed may another official selection
attempt begin.
