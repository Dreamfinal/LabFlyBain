# D-145 — S40 delimiter-safe action transport correction

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Correction commit: `89e83b5bd0b27e4c666c49bb00c4da0acacf1ca5`

## Result

**D144 action-framing blocker is corrected at the S40-local transport layer.**

No new official Code-32 DEVELOPMENT selection attempt has occurred in D145.
D143 remains historical failed-run evidence and will not be rerun.

## Root cause retained

D144 proved the inherited S20 transport could not safely frame ROUTE group 10:
the old child response used a raw route byte followed by LF, while group 10 is
raw byte `0x0A` (LF).

Frozen S20 source is preserved unchanged.

## S40-local correction

D145 introduces a versioned S40-only action framing wrapper:
- SKIP: ASCII `S`;
- ROUTE group 0..15: fixed-width ASCII `R00` .. `R15`;
- invalid action: `X`.

The S40 parent accepts only `S` or exactly `R00`..`R15`; malformed values
remain fail-closed. Nonce, tick synchronization, one-line response framing,
extra-output checks, child exit checks, CPU/RSS limits and causal one-row
release remain inherited.

The S40 pool temporarily installs the S40 bootstrap only while the pool is
active and restores the inherited S20 bootstrap on close.

## Exhaustive framing evidence

Pure conformance tests cover every ROUTE group 0..15 and malformed payloads.

A fresh two-lane AppContainer transport smoke forced the child to emit:
`0,1,2,...,15` on ticks 0..15 and SKIP thereafter.

Both lanes returned the complete expected prefix, including group 10, with:
- group10 lane 0 = 10;
- group10 lane 1 = 10;
- all 256 actions equal across lanes;
- input/consumed tape SHA-256 identical;
- max child process CPU = 0.0625 s;
- max peak RSS = 10,854,400 bytes;
- one-core AppContainer execution;
- no capabilities and no tape/truth file grants.

Evidence: `manifests/d145-s40-action-transport/transport-smoke.json`.

## Regression gates

After the semantic correction:
- S40 conformance: 11/11 PASS;
- D124 frozen contract: 22/22 PASS;
- S20 regression: 15/15 PASS;
- S30 validator unit suite: 6/6 PASS.

Frozen S20 source and canonical DEVELOPMENT data are unchanged.

## Correction source pins

- `src/lab002_code_s40.py`
  - 18,505 bytes
  - SHA-256 `a52e88e88fba8586f609cb0f177dd49998e0cd560a10a7fd1b1a33af82e7505e`
  - Git blob `55e0d561472f8bf4959273ada9649f308a98a63e`
- `scripts/lab002_s40.py`
  - 13,697 bytes
  - SHA-256 `4c4c94ee2c9d85c6b173fc86d7145cec18b79e8c2535dc001af40d82ee0a5114`
  - Git blob `8f1780eb384bae024c7d5fc180dcd19bfaacc364`
- `tests/synthetic_attention_s40/test_code_baseline.py`
  - 7,028 bytes
  - SHA-256 `7a66479921b2a307d218e3e5f746c7bec42b25fce43413117a862eab5906c65b`
  - Git blob `6cdcab1c715ab69038352e244b0c58f36123a1de`

Inherited pinned S20 isolation/generator blobs remain unchanged.

## Scope

D145 changes S40 implementation/evidence only. It does not change:
- Protocol V1;
- DEVELOPMENT corpus/schema/seed/split;
- frozen S20 source pins;
- Code-32 equations/grid/objective/tie/Pareto rules.

No Fly work, locked data, benchmark, or S50 transition occurred.

## Fresh post-timeout re-verification

Before closing D145 evidence, the committed correction was rerun after the interrupted session. S40 11/11, D124 22/22, S20 15/15 and S30 6/6 all pass. A fresh real two-lane AppContainer transport smoke again returned route groups 0..15 exactly, including group 10 in both lanes, with matching input/consumed tape hashes, one-core affinity, no capabilities, no tape/truth grants, max child CPU 0.015625 s and max peak RSS 10,854,400 bytes. No official DEV retry occurred.

Evidence: `manifests/d145-s40-action-transport/post-timeout-verification.json`.

## Exact next

Freeze a **new** one-pass Code-32 DEVELOPMENT run plan referencing D145
correction commit. The new plan must replace D143; D143 must never be rerun.
Only after the new plan is committed may a second official S40 selection
attempt begin.
