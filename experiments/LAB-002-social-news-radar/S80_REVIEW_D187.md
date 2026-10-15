# D-187 — Independent review of D186 S80 analysis: BLOCKED on checkout EOL pin

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S80 / ANALYZING
Reviewed commit: `d96938c1816621630baf78e0cc843735798ec9cd`
Review worktree: fresh detached and Git-clean
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

## Verdict

**BLOCK / FAIL_D186_S80_ANALYSIS_REVIEW — one reproducibility defect in the
analysis artifact byte pin.**

This is **not** a scientific-result mismatch.

The independent stdlib-only reviewer does not import the D186 analyzer. It
re-hashes the sealed D180/D181 inputs, replays the eight-token scoring ledger,
recomputes all batch/pooled recall and route values, independently reconstructs
the addressed 10,000-draw bootstrap, family guards and the continuation
disposition.

Scientific review result:
- `scientific_errors=[]`
- A Code 59/112 vs Fly 43/112;
- B Code 54/112 vs Fly 38/112;
- pooled Code 113/224 vs Fly 81/224;
- Fly-minus-Code = -1/7;
- pooled 95% CI = [-1/7,-1/7];
- F4 is the only guard failure;
- condition A fails;
- condition B remains NOT_MATCHED;
- CODE_DOMINATES=false;
- recomputed continuation disposition = INCONCLUSIVE.

## Exact blocker

D186 recorded analysis SHA:

`050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c`

That SHA is correct for:
- the committed Git blob bytes; and
- canonical JSON serialization with LF.

But a fresh Windows worktree at D186 produces CRLF checkout bytes for the same
JSON file, whose SHA is:

`65152c44b61730b107bd760a12ef6c2b254eb16ab93ec31d1c9185d2413b64e5`

Therefore the D186 report/checkpoint presents a raw-file SHA as reproducible
without pinning checkout EOL semantics. The semantic JSON is unchanged, but the
byte-level reproducibility claim is not portable to the fresh worktree.

## Scope

D185 -> D186 has no `src/scripts/tests/data` diff. Review worktree remains clean.
No controller rerun, generation, retuning, rematching or alternative scoring
occurs.

## Disposition

Do **not** reject or revise the D186 scientific result. Do **not** open S90.

Freeze this blocker, then make a narrow versioned correction that pins the D186
analysis artifact to LF checkout bytes (or equivalently corrects the byte-pin
contract) without changing analysis semantics. After that correction is
committed/pushed, run a fresh independent review from the corrected checkpoint.
