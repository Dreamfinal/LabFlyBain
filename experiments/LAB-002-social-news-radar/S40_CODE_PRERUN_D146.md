# D-146 — Replacement S40 Code-32 pre-run freeze

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Replaces failed run plan: D143
Implementation/correction commit: `89e83b5bd0b27e4c666c49bb00c4da0acacf1ca5`

## Purpose

Freeze a new one-pass Code-32 DEVELOPMENT selection plan after D144 blocked the
first D143 attempt and D145 corrected only the S40-local action transport.

**No Code-32 DEVELOPMENT configuration outcome has been observed under D146.**
This checkpoint is plan/pin evidence only.

## Immutable run scope

The new official attempt is exactly:
- policy: Code-32 only;
- 32 frozen lexicographic tuples;
- 448 DEVELOPMENT episodes/configuration;
- 14,336 fresh AppContainer child runs;
- one pass only;
- no manual rerun for selection;
- no Fly execution;
- no locked LAB-002 data;
- no benchmark/winner claim.

D143 remains historical failed-run evidence and must never be rerun.
## Frozen science

Tuple order:
`(alpha,kappa,lambda_milli,repeat_weight,theta)`

Grid:
- alpha: 125, 250
- kappa: 64, 128
- lambda_milli: 750, 875
- repeat_weight: 16, 32
- theta: 1024, 2048

Enumeration is the frozen Cartesian product with the last component changing
fastest, indices 0..31.

DEV objective:
`macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)`

Winner: maximum exact objective; tie -> lower tuple index.

Code Pareto frontier: X dominates Y iff recall_X >= recall_Y and
route_fraction_X <= route_fraction_Y with at least one strict inequality;
exact metric ties retain the lower Code index.

## Implementation and transport pins

The plan pins D145-corrected S40 source at `89e83b5`:
- `src/lab002_code_s40.py`
  SHA-256 `a52e88e88fba8586f609cb0f177dd49998e0cd560a10a7fd1b1a33af82e7505e`
- `scripts/lab002_s40.py`
  SHA-256 `4c4c94ee2c9d85c6b173fc86d7145cec18b79e8c2535dc001af40d82ee0a5114`
- `tests/synthetic_attention_s40/test_code_baseline.py`
  SHA-256 `7a66479921b2a307d218e3e5f746c7bec42b25fce43413117a862eab5906c65b`
Inherited S20 isolation/generator pins remain unchanged.

S40 action framing is now:
- SKIP = `S`
- ROUTE = `R00`..`R15`
- malformed = fail closed

## DEVELOPMENT pins

All corrected D135 DEVELOPMENT files remain pinned unchanged, including:
- observations SHA-256
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
- truth SHA-256
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`

## Pre-run gates

Fresh D145 verification before D146:
- S40 11/11 PASS
- D124 22/22 PASS
- S20 15/15 PASS
- S30 6/6 PASS
- real two-lane AppContainer route groups 0..15 smoke PASS

The run plan itself was loaded and passed `verify_plan()` before commit.

## New output

D146 predeclares a new result path:

`experiments/LAB-002-social-news-radar/manifests/d147-s40-code-baseline/code32-dev-result.json`

The D143/D144 result path is not reused.

## Exact next

Commit and push D146. Only after that immutable plan exists remotely may the
second official Code-32 DEVELOPMENT attempt begin. Execute it exactly once and
freeze the returned winner/frontier as D147 evidence, or fail closed if any
runtime/data/resource gate blocks the run.
