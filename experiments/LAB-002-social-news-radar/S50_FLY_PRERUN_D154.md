# D-154 — S50 Fly-inspired-32 pre-run freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S50 / FLY_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `4d3c217`
D153 evidence commit: `a43ca74`

## Purpose

Freeze the first official one-pass Fly-inspired-32 DEVELOPMENT selection plan
before any Fly DEV selection outcome is observed.

## Frozen D154 run

The official D155 attempt is predeclared as:
- exactly 32 Fly configurations;
- exactly 448 DEVELOPMENT episodes/configuration;
- exactly 14,336 fresh AppContainer children;
- one pass only;
- no manual rerun for selection;
- frozen Fly tuple order/grid/equations;
- same frozen DEVELOPMENT objective and lower-index tie rule as Code;
- same causal observation bytes and separate eight-delivery episode quota.

The plan pins D153 Fly source/test/runner blobs, inherited immutable S40 runner
and S20 isolation/scoring dependencies, all five corrected DEVELOPMENT artifacts,
CPython 3.14.4 and hard 100 ms CPU / 64 MiB RSS ceilings.

## Frozen Code comparator source

D150 Code result is immutable and pinned:
- winner config 17;
- Code Pareto frontier [9,10,17];
- result SHA-256
  `5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`;
- selection SHA-256
  `428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.

No Code recalibration or rerun is authorized.

## Comparator freeze rules

After all 32 Fly DEV points exist, D155 must:
- veto every Fly point weakly dominated/tied by any of all 32 Code points;
- use only frozen Code frontier [9,10,17] for surviving comparator matching;
- A band: |Code route - Fly route| <= 0.005;
- B band: |Code recall - Fly recall| <= 0.02;
- apply all frozen per-Fly and global pair tie rules;
- freeze NOT_COMPETITIVE / NOT_MATCHED / MATCHED dispositions before any locked access.

## Pre-run evidence

D153 prerequisite:
- S50 10/10 PASS;
- S40 12/12 PASS;
- D124 22/22 PASS;
- S20 15/15 PASS;
- S30 6/6 PASS;
- D150 verifier PASS/errors=[];
- independent Fly semantic equivalence 32,768 ticks PASS;
- clean 128-child AppContainer resource probe PASS,
  max CPU 0.0625 s / max RSS 11,014,144 bytes;
- clean S50 two-lane smoke PASS.

The uncommitted D154 plan passed `verify_plan()`.
The D155 result path was absent before freeze.

## Scope

No Fly DEV selection result, winner or comparator disposition has been observed.
No locked LAB-002 data, benchmark or S60 transition occurs.

## Exact next

Commit and push D154. Then execute exactly one D155 Fly-inspired-32 DEVELOPMENT
grid sweep to the predeclared D155 result path. On any failure preserve evidence
and do not rerun D154. On success freeze Fly winner and A/B comparator
dispositions, then stop for fresh independent S50 exit review.
