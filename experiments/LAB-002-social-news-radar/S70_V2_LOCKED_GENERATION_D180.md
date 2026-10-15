# D-180 — Protocol V2 locked A/B generation seal

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Run plan: D179 / `d5f3f9a`

## Verdict

**V2 LOCKED A/B GENERATED + SEALED — controller execution not started.**

After D179 was committed/pushed, the two precommitted V2 batches were generated
exactly once from the retained D175 evaluator secrets. No retry, replacement,
top-up, exclusion or outcome-based selection occurred.

## Batch A

- batch ID: LAB002-V2-LOCKED-A
- episodes: 448
- rows: 114,688
- contestant/evaluator manifest protocol: V2 / V2
- visible SHA-256:
  `d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830`
- truth SHA-256:
  `e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712`
- pair checks: 112
- max nuisance BA: 0.5

## Batch B

- batch ID: LAB002-V2-LOCKED-B
- episodes: 448
- rows: 114,688
- contestant/evaluator manifest protocol: V2 / V2
- visible SHA-256:
  `3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d`
- truth SHA-256:
  `688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff`
- pair checks: 112
- max nuisance BA: 0.5

A/B visible and truth hashes differ.

## Independent generation-seal verification

A read-only verifier checks external custody without emitting seed/salt/master:
- both commitments match D179;
- visible/truth bytes match public seals;
- contestant/evaluator manifest hashes match;
- both manifest protocol IDs are V2;
- split/count/row/record pins match;
- internal generation commitment/hash/quality matches;
- deterministic regeneration flag = 448/448;
- role/pair/prefix/leakage gates pass;
- errors = [];
- verdict = PASS.

## Custody / boundary

Raw V2 observations/truth remain external evaluator-only.
D175 seed/salt and derived masters remain unrevealed.
Git contains only commitments and public hashes.

Controller execution started = false.
No raw action/resource output exists.
No S80 analysis exists.

**Exact next:** commit/push D180. Only after `origin/main` contains D180 may
frozen Code9/Fly1 execute exactly once on V2 A and once on V2 B under D179.
Seal raw run-output hashes and analysis-input manifest before reveal.
