# D-156 — Independent S50 exit review work log

Date: 2026-10-15 (Asia/Bangkok)
Reviewed commit: `2581ae2`
State: S50 / FLY_READY

## Intent

Independently review D155 without rerunning the official Fly selection grid and
without trusting the S50 implementation/selector as its own proof.

## Clean-checkpoint review

Created a detached worktree at exact D155 commit `2581ae2` and copied the
corrected DEVELOPMENT corpus read-only.

Committed D155 verifier PASS:
- errors [];
- winner 18;
- tie [18,26];
- A = MATCHED Fly 1 vs Code 9, recall difference -1/7;
- B = NOT_MATCHED;
- result/selection hashes match;
- hard CPU/RSS gates pass;
- worktree remains Git-clean.

## Independent replay

Authored `independent_replay.py` without importing S50 Fly policy/selector code.
It reconstructs the frozen h/z/age equations and 8-token route ledger directly
from DEVELOPMENT bytes/evaluator truth.

Replayed Fly configs 1, 18 and 26 over all 448 episodes:
344,064 policy ticks total.

Every stored per-episode action hash, combined action digest, exact metric,
family score and request-accounting field matched. Replay errors [].

Global exact-metric recomputation returns winner 18, tie [18,26], 12 surviving
Fly tuples after the all-Code veto, A=MATCHED Fly1/Code9 with -1/7 recall
difference, and B=NOT_MATCHED.

## Protocol / Code immutability cross-check

Independent hardcoded cross-check confirms frozen Fly grid/order/objective/tie
and comparator dispositions, finds no D154->D155 src/scripts/tests/data diff,
and finds no change to frozen D150 Code source/result. No Code rerun and no
locked data were used.

## Verdict

**ACCEPT S50 EXIT GATE SATISFIED.**

Review-only: state remains S50 / FLY_READY and S60 remains closed.

Exact next: explicit owner acceptance of D156 and separate S50 -> S60 /
BENCHMARK_READY transition before any S60 work.
