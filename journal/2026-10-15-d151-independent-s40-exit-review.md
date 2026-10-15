# D-151 — Independent S40 exit review work log

Date: 2026-10-15 (Asia/Bangkok)
Reviewed commit: `ec68910`
State: S40 / BASELINES_READY

## Intent

Review D150 without rerunning the official selection grid and without trusting
the S40 implementation/selector as proof.

## Clean-checkpoint review

Created a detached worktree at exact committed D150 checkpoint `ec68910` and
copied the corrected DEVELOPMENT corpus read-only.

Committed D150 verifier PASS:
- errors [];
- winner 17;
- tie [17,19];
- frontier [9,10,17];
- result SHA and selection SHA match;
- hard CPU/RSS gates pass;
- worktree remains Git-clean.

## Independent replay

Authored `independent_replay.py` without importing S40 policy/selector code.
It reconstructs frozen Code equations and route accounting directly from DEV
bytes and evaluator truth.

Replayed configs 9, 10, 17 and 19 over all 448 episodes:
458,752 policy ticks total.

Every stored per-episode action hash, combined action digest, exact metric,
family score and request-accounting field matched. Replay errors [].

Global exact-metric recomputation returns winner 17, tie [17,19], frontier
[9,10,17].

## Protocol/scope cross-check

Independent hardcoded cross-check confirms frozen grid/order/objective/tie/
Pareto constants and finds no D149->D150 src/scripts/tests/data diff.
No Fly or locked data was used.

## Verdict

**ACCEPT S40 EXIT GATE SATISFIED.**

Review-only: state remains S40 / BASELINES_READY and S50 remains closed.

Exact next: explicit owner acceptance of D151 and separate S40 -> S50 /
FLY_READY transition before any Fly implementation or tuning.
