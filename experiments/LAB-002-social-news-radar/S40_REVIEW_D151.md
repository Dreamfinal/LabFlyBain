# D-151 — Independent acceptance of D150 S40 exit evidence

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S40 / BASELINES_READY
Reviewed commit: `ec68910`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**ACCEPT — S40 exit gate is technically satisfied.**

D151 independently reviewed the committed D150 Code-32 DEVELOPMENT result from
a fresh detached clean worktree and found no material blocker.

This review does not transition LAB-002 to S50. The project remains
S40 / BASELINES_READY until a separate explicit owner decision.

## Clean committed-checkpoint verification

A detached clean worktree was created at exact D150 commit `ec68910`.
The canonical corrected DEVELOPMENT corpus was copied in read-only.

The committed D150 verifier returned:
- verdict PASS;
- errors [];
- 32 configurations;
- 448 episodes/config;
- 14,336 fresh child runs;
- recomputed winner index 17;
- objective tie indices [17,19];
- recomputed Code frontier [9,10,17];
- result SHA-256
  `5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`;
- selection SHA-256
  `428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.
The clean review worktree remained Git-clean.

## Independent non-importing policy replay

D151 authored a separate stdlib-only reviewer that does **not** import
`lab002_code_s40`, the D150 selector, or the S40 scorer.

It reconstructs the frozen Code equations and 8-token route ledger directly
from the fixed DEVELOPMENT observation/truth bytes.

Reviewer replay covers the complete 448-episode corpus for:
- config 9;
- config 10;
- config 17 (winner);
- config 19 (exact-objective tie with 17).

Total independently replayed policy ticks: **458,752**.

For every replayed config the reviewer matches the committed D150 result on:
- tuple identity;
- requested/delivered/denied counts;
- on-time delivered targets;
- false requests and false deliveries;
- exact macro recall;
- exact route fraction;
- exact DEVELOPMENT objective;
- all seven family scores;
- all 448 per-episode action SHA-256 values;
- combined action-hash digest.

Replay errors: **[]**.

Independent recomputation from all stored exact metrics also returns:
- winner = 17;
- objective tie = [17,19];
- frontier = [9,10,17].
## Frozen-protocol cross-check

A separate D151 protocol cross-check verifies:
- tuple order = (alpha,kappa,lambda_milli,repeat_weight,theta);
- frozen grid = 2 x 2 x 2 x 2 x 2 = 32 tuples;
- frozen DEVELOPMENT objective string;
- maximum exact objective selection with lower-index tie break;
- frozen Code recall/route Pareto rule;
- D149 -> D150 has no canonical src/scripts/tests/data diff;
- no Fly evaluation and no locked LAB-002 data use.

Cross-check verdict: PASS, errors [].

## Frozen Code baseline accepted

D151 therefore independently accepts the D150 frozen Code baseline:

Winner config **17**:
- alpha = 250
- kappa = 64
- lambda_milli = 750
- repeat_weight = 16
- theta = 2048

Winner DEVELOPMENT metrics:
- objective = 390179/458752 = 0.8505227225167411
- macro recall = 6/7
- route fraction = 1417/114688

Code Pareto frontier:
- [9,10,17]

Config 19 is an exact objective/action-metric tie with config 17; the frozen
lower-index tie rule correctly selects 17.
## Resource and scope review

D150 hard resource gates remain valid:
- max process CPU = 0.09375 s <= 0.10000 s;
- max peak RSS = 11,067,392 bytes <= 67,108,864 bytes;
- one-core and input/consumed hash invariants pass.

CPU timer resolution is not qualified for comparative speed claims. D151 makes
no Code speed advantage claim; S60 retains comparative resource-measurement
validity duties.

No Fly implementation/evaluation, locked data, benchmark, real social content,
FlyWire or A5 work occurred.

## Disposition

**Independent decision: ACCEPT S40 EXIT GATE SATISFIED.**

State remains S40 / BASELINES_READY. S50 remains CLOSED.

Exact next: ask the owner for explicit acceptance of D151 and separate
authorization for **S40 -> S50 / FLY_READY**. No Fly implementation or tuning
begins before that owner decision.

Evidence:
- `manifests/d151-independent-s40-exit-review/clean-verifier.json`
- `manifests/d151-independent-s40-exit-review/independent_replay.py`
- `manifests/d151-independent-s40-exit-review/independent-replay.json`
- `manifests/d151-independent-s40-exit-review/protocol-crosscheck.py`
- `manifests/d151-independent-s40-exit-review/protocol-crosscheck.json`
