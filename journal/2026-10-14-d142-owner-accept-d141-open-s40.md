# D-142 — Owner accepts D141 and opens S40 / BASELINES_READY

Date: 2026-10-14 (Asia/Bangkok)
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
State before: S30 / DATA_READY
State after: S40 / BASELINES_READY

## Owner decision

D141 independently accepted the S30 exit gate and explicitly reserved the
state transition for a separate owner decision. The owner now replied:

`อนุมัติ`

This is explicit authority to accept D141 and transition the sole active
LAB-002 experiment from S30 / DATA_READY to S40 / BASELINES_READY.

## Fresh transition verification

Immediately before recording the transition, `verify-dev` was rerun under the
pinned CPython 3.14.4 runtime. It passed with:
- 448 DEVELOPMENT episodes;
- 114,688 rows;
- observations SHA-256
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`;
- truth-sidecar SHA-256
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.

No source, implementation pin, seed, split rule or corpus byte changes in D142.
## S40 authority

S40 is the Code baseline phase for LAB-002.

Authorized now:
- implement Code-32 exactly to the frozen equations;
- evaluate all 32 lexicographically ordered tuples exactly once each on the
  fixed DEVELOPMENT corpus;
- use the frozen DEV objective
  `macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)`;
- select the maximum objective with ties to the lower tuple index;
- record and freeze the full DEV Code Pareto frontier required by Protocol V1;
- produce reproducible source/config/runtime/input/evidence pins.

LAB-002 does not require a separate LLM radar contestant in S40.
`Route-All -> LLM` remains the downstream workload/cost reference.

## Still prohibited

- no Fly-inspired-32 implementation or tuning before S50;
- no locked LAB-002 batch generation or inspection;
- no locked outcome, benchmark or winner claim;
- no real social raw-content processing or FlyWire dependency;
- no A5 modification;
- no protocol/schema/seed/split/DEVELOPMENT-corpus change;
- no automatic S40 -> S50 transition.

## Exact next

Run a separate S40 work block to implement/evaluate/freeze Code-32 on
DEVELOPMENT only. Return reproducible S40 exit-candidate evidence or block if
the frozen baseline cannot be reproduced. A fresh independent S40 exit review
and a separate owner S40 -> S50 decision are required before Fly work begins.
