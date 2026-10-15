# D-156 — Independent acceptance of D155 S50 exit evidence

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S50 / FLY_READY
Reviewed commit: `2581ae2`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**ACCEPT — S50 exit gate is technically satisfied.**

D156 independently reviewed the committed D155 Fly-inspired-32 DEVELOPMENT
result from a fresh detached clean worktree and found no material blocker.

This review does not transition LAB-002 to S60. The project remains
S50 / FLY_READY until a separate explicit owner decision.

## Clean committed-checkpoint verification

A detached clean worktree was created at exact D155 commit `2581ae2`.
The canonical corrected DEVELOPMENT corpus was copied in read-only.

The committed D155 verifier returned:
- verdict PASS;
- errors [];
- 32 configurations;
- 448 episodes/config;
- 14,336 fresh child runs;
- recomputed winner index 18;
- objective tie indices [18,26];
- A = MATCHED, Fly 1 vs Code 9, recall difference -1/7;
- B = NOT_MATCHED;
- result SHA-256
  `96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5`;
- selection SHA-256
  `0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305`.

The clean review worktree remained Git-clean.
## Independent non-importing Fly replay

D156 authored a separate stdlib-only reviewer that does **not** import
`lab002_fly_s50`, the D155 selector, or the S50 scorer.

It reconstructs the frozen Fly h/z/age equations and 8-token route ledger
directly from the fixed DEVELOPMENT observation/truth bytes.

Reviewer replay covers the complete 448-episode corpus for:
- Fly config 1 (frozen A comparator);
- Fly config 18 (winner);
- Fly config 26 (exact winner tie).

Total independently replayed policy ticks: **344,064**.

For every replayed config the reviewer matches the committed D155 result on:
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

Independent global exact-metric recomputation from all 32 stored Fly rows again
returns:
- winner = 18;
- exact objective tie = [18,26];
- 12 surviving Fly tuples after the all-32-Code weak-dominance veto;
- A = MATCHED, Fly 1 vs Code 9, Fly-minus-Code recall -1/7;
- B = NOT_MATCHED.
## Frozen-protocol and Code-immutability cross-check

A separate D156 cross-check verifies:
- Fly tuple order = (eta,decay_milli,beta,novelty_weight,theta);
- frozen 2x2x2x2x2 Fly grid;
- frozen DEVELOPMENT objective;
- maximum exact objective selection with lower-index tie break;
- frozen A/B dispositions;
- D154 -> D155 has no canonical src/scripts/tests/data diff;
- frozen D150 Code source/result has no change through D155;
- no Code recalibration/rerun and no locked LAB-002 data use.

Cross-check verdict: PASS, errors [].

## Frozen Fly path accepted

D156 therefore independently accepts the D155 frozen Fly path:

Winner config **18**:
- eta = 250
- decay_milli = 875
- beta = 750
- novelty_weight = 2
- theta = 1200

Winner DEVELOPMENT metrics:
- objective = 2029851/2293760 = 0.8849448067801339
- macro recall = 25/28
- route fraction = 2551/114688

Config 26 is an exact objective/action-digest tie with config 18; the frozen
lower-index tie rule correctly selects 18.
## Comparator interpretation and resource review

Frozen DEV comparator dispositions remain:
- A = MATCHED: Fly 1 vs Code 9, Fly-minus-Code recall = -1/7,
  route-fraction gap = 41/14336;
- B = NOT_MATCHED.

These do **not** establish a Fly advantage. In particular, the matched A
operating point has lower Fly recall than its Code comparator.

D155 hard resource gates remain valid:
- max process CPU = 0.078125 s <= 0.10000 s;
- max peak RSS = 11,128,832 bytes <= 67,108,864 bytes;
- one-core and input/consumed hash invariants pass.

CPU timer resolution remains unqualified for comparative Code-vs-Fly speed
claims. D156 makes no speed/resource advantage claim; S60 retains comparative
resource-measurement validity duties.

No locked data, benchmark, real social content, FlyWire or A5 work occurred.

## Disposition

**Independent decision: ACCEPT S50 EXIT GATE SATISFIED.**

State remains S50 / FLY_READY. S60 remains CLOSED.

Exact next: ask the owner for explicit acceptance of D156 and separate
authorization for **S50 -> S60 / BENCHMARK_READY**. No S60 harness/benchmark
work begins before that owner decision.

Evidence:
- `manifests/d156-independent-s50-exit-review/clean-verifier.json`
- `manifests/d156-independent-s50-exit-review/independent_replay.py`
- `manifests/d156-independent-s50-exit-review/independent-replay.json`
- `manifests/d156-independent-s50-exit-review/protocol-crosscheck.py`
- `manifests/d156-independent-s50-exit-review/protocol-crosscheck.json`
