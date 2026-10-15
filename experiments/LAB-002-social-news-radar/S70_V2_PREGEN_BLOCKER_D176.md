# D-176 — Protocol V2 pre-generation blocker: manifest protocol label

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING

## Verdict

**BLOCKED BEFORE V2 LOCKED GENERATION.**

D175 commitments and plan were committed/pushed, but before any V2 batch was
generated a pre-generation audit found that the V2 adapter reuses historical V1
`build_material()`, which hard-codes:

- contestant manifest `protocol_id = LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`
- evaluator manifest `protocol_id = LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`

The V2 public generation seal would label the batch V2, creating inconsistent
metadata for the same locked corpus.

## Boundary

No V2 locked batch has been generated. External evaluator custody contains only
the two D175 secret files. No controller run or locked outcome exists.

Two preserved preflight diagnostics also terminate before secret/generator use:
one CLI import-name collision and one tracked-dirty `verify_plan()` guard. Neither
produced an accepted generation output.

D175 commitments remain valid and may be retained because:
- no generation occurred;
- no outcome was observed;
- the correction does not change seed/salt derivation or commitments.

The D175 execution plan is blocked and must not be used because it pins the
pre-correction implementation commit.

## Exact next

Make a versioned V2-local metadata correction only:
1. after inherited materialization, rewrite both visible/evaluator manifest
   `protocol_id` fields to Protocol V2 before writing;
2. add tests proving both manifests are V2;
3. prove generator bytes/quality and frozen policy semantics remain unchanged;
4. independently review the correction;
5. freeze a replacement V2 plan using the same still-secret D175 commitments;
6. only then generate locked A/B.

Do not reveal/regenerate V2 secrets.
