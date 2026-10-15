# D-149 — Replacement S40 Code-32 pre-run freeze after D148 CPU correction

Date: 2026-10-15 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `2571b31b7410a30cce10964929d7d9b663933f99`

## Purpose

Freeze a new one-pass Code-32 DEVELOPMENT selection plan after:
- D144 consumed and blocked D143 on action framing;
- D145 corrected S40-local action framing;
- D147 consumed and blocked D146 on the immutable 100 ms CPU ceiling;
- D148 validated a semantics-preserving performance correction with clean-worktree headroom.

D143 and D146 remain historical consumed run authorities and must not be rerun.

## Frozen D149 run

The official D150 attempt is predeclared as:
- exactly 32 Code configurations;
- exactly 448 DEVELOPMENT episodes/configuration;
- 14,336 fresh AppContainer child runs;
- one pass only;
- no manual rerun for selection;
- lexicographic tuple order and frozen Code-32 equations;
- exact DEVELOPMENT objective and lower-index tie rule;
- frozen Code recall/route Pareto rule.

The implementation source commit is D148 correction commit `2571b31`.
The plan pins current Code source/test/runner blobs, inherited S20 source blobs,
all five corrected DEVELOPMENT artifact hashes, CPython 3.14.4, two AppContainer
lanes, one-core affinity, delimiter-safe S/R00..R15 framing, 100 ms CPU and
64 MiB RSS hard ceilings.

## Pre-run evidence

D148 evidence is the prerequisite:
- S40 12/12 PASS;
- D124 22/22 PASS;
- S20 15/15 PASS;
- S30 6/6 PASS;
- exact action/full-state equivalence: 32 configs x 4 tapes = 32,768 ticks PASS;
- clean-worktree resource probe: 128 AppContainer children PASS, max CPU 0.0625 s,
  max RSS 11,091,968 bytes;
- delimiter-safe groups 0..15 transport smoke PASS.

The uncommitted D149 plan passed `verify_plan()` against the current Git tree
and DEVELOPMENT pins. The D150 result path was absent before freeze.

## Scope

No Code-32 DEVELOPMENT outcome has been observed in D149.
No winner or Pareto frontier exists yet.
No Fly work, locked data, benchmark or S50 transition occurs here.

## Exact next

Commit and push D149. Then execute exactly one D150 Code-32 DEVELOPMENT grid
sweep to:
`experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json`

If the run fails, preserve the failure and do not rerun D149. If it completes,
freeze the Code winner/frontier and stop for fresh independent S40 exit review.
