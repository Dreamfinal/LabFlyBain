# D-189 — Independent acceptance of corrected Protocol V2 S80 analysis

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S80 / ANALYZING
Reviewed commit: 200d4a5f98e0cc55a0ee34fff1aa9dc19bcdb061
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

## Verdict

**PASS — accept D188 correction and D186 S80 analysis. S80 exit evidence is
satisfied; owner transition to S90 remains separate.**

D189 reviews the exact D188 commit from a new detached Git-clean worktree. The
reviewer is a separately materialized stdlib-only scoring/bootstrap
implementation and does not import the D186 analyzer.

## D187 blocker closed

The D186 analysis file now checks out with the exact LF byte contract:

- worktree SHA:
  050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c
- Git-blob SHA:
  050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c
- canonical JSON SHA:
  050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c

The fresh worktree reports text=set and eol=lf for that path. D187's CRLF
checkout mismatch is therefore closed without changing analysis semantics.

## Independent scientific recomputation

The independent reviewer reproduces:
- Batch A Code recall 59/112; Fly 43/112.
- Batch B Code recall 54/112; Fly 38/112.
- pooled Code recall 113/224; Fly 81/224.
- pooled Fly-minus-Code recall = -1/7.
- pooled 95% addressed-bootstrap CI = [-1/7,-1/7].
- F4 is the only family guard failure.
- positive pooled Fly-minus-Code family differences = 0/7.
- condition A pass = false.
- condition B = NOT_MATCHED.
- CODE_DOMINATES = false.
- continuation disposition = INCONCLUSIVE.
- first bootstrap golden draw = raw 0xf6a05d9aab2f1902, index 2.

Review:
- scientific_errors=[]
- errors=[]
- review worktree clean before and after.
- no src/scripts/tests/data drift from D185 through the reviewed checkpoint.

Independent verdict:
PASS_ACCEPT_D188_CORRECTION_AND_D186_S80_ANALYSIS

## Interpretation

The S80 result remains exactly D186's valid synthetic tradeoff:

Fly delivered about 50.48% fewer ROUTEs pooled, but recall was lower by 14.2857
percentage points in both locked batches and pooled. The entire paired recall
difference is concentrated in F4, where Code scored 32/32 and Fly 0/32.

That fails condition A and its family guard. Condition B was frozen NOT_MATCHED,
so the observed ROUTE reduction cannot be promoted into a B continuation win.
Code also does not meet the protocol's CODE_DOMINATES rule because Code routes
more than Fly and there is no second matched B operating point.

Therefore the predeclared continuation disposition is INCONCLUSIVE.

## Boundary / exact next

D189 accepts the S80 analysis and closes the D187 artifact blocker. It does not
open S90 automatically.

State remains S80 / ANALYZING until the owner separately authorizes
S80 -> S90 / DECISION.

No controller rerun, regeneration, retuning, rematching or new inference is
authorized by D189.
