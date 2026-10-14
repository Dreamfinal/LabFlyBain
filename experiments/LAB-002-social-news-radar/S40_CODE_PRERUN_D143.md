# D-143 — LAB-002 S40 Code-32 pre-run implementation freeze

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `58c3865cab0959e6a2f829b7ad089717fe5a33d8`

## Status

**Code-32 implementation and one-pass DEV run plan are frozen before any
Code-32 DEVELOPMENT policy outcome is inspected. Official grid run: NOT STARTED.**

D143 does not select a Code baseline and does not claim S40 exit.

## Frozen implementation

The new S40 implementation is pinned at the implementation commit:
- `src/lab002_code_s40.py`;
- `scripts/lab002_s40.py`;
- `tests/synthetic_attention_s40/test_code_baseline.py`.

It reuses the already pinned S20 AppContainer causal runner and evaluator
scoring mechanics without modifying those sources.

The contestant child is self-contained and imports only `json`. It receives
one current canonical row at a time. It has no evaluator truth, split metadata,
quota state, filesystem handle, network capability or inherited repository
handle.

## Frozen Code-32 mechanics

Tuple order is
`(alpha,kappa,lambda_milli,repeat_weight,theta)` with grids:
- alpha {125,250};
- kappa {64,128};
- lambda_milli {750,875};
- repeat_weight {16,32};
- theta {1024,2048}.

Cartesian enumeration uses last component fastest, indexes 0..31. Every tuple
will be evaluated exactly once on the same 448 DEVELOPMENT episodes.

Selection uses the exact frozen objective:

`macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)`

with exact rational comparison and lower tuple index on ties. The complete DEV
Code recall/route Pareto frontier is frozen from the same one-pass grid.

## Execution boundary

The official run precommits:
- 32 configurations;
- 448 episodes per configuration;
- 14,336 fresh child processes;
- one fresh one-core AppContainer child per config/episode;
- two independent AppContainer lanes for throughput;
- 8-delivery parent-side quota reset per episode;
- child hard ceiling <=100 ms process CPU and <=64 MiB peak RSS;
- one-row-at-a-time causal release;
- no truth/tape files granted to the child.

The S40 supervisor uses busy polling instead of the S20 runner's 1 ms parent
sleep. This changes only parent wait overhead; child source, causal ordering,
CPU/RSS limits, AppContainer isolation and action semantics are unchanged.

## Pre-run conformance

Before freezing the plan:
- S40 unit/conformance: 9/9 PASS;
- frozen D124 contract: 22/22 PASS;
- S20 regression: 15/15 PASS;
- S30 validator unit suite: 6/6 PASS;
- two-lane concurrent synthetic AppContainer smoke: PASS.

The synthetic smoke produced identical 256-action digests on both lanes,
identical input/consumed tape hashes, max child CPU 0.0625 s and max peak RSS
12,853,248 bytes.

No DEVELOPMENT Code-32 grid evaluation was performed by these tests.

## Data pins and prohibitions

The corrected DEVELOPMENT observations/truth hashes remain the D141-approved
values. The full five-file corpus pins are in
`manifests/d143-s40-code-prerun/run-plan.json`.

Still prohibited:
- Fly-inspired-32 implementation/evaluation before S50;
- locked LAB-002 generation or inspection;
- benchmark/winner claims;
- protocol/schema/seed/split/DEV corpus changes;
- S40 -> S50 transition without independent review and owner approval.

## Exact next

Commit this D143 run plan, then execute **one** official Code-32 DEVELOPMENT
grid sweep using the pinned implementation and plan. Freeze the resulting
Code winner, all 32 DEV metrics/action digests and the full Code Pareto
frontier. Do not manually rerun or alter the grid after seeing outcomes.
