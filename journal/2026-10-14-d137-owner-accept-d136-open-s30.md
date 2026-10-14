# D-137 — Owner accepts D136 and reopens S30

Date: 2026-10-14 (Asia/Bangkok)
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
State before: S20 / EXPERIMENT_LOCKED
State after: S30 / DATA_READY

## Owner decision

D136 independently accepted the corrected D135 S20 exit gate and explicitly
reserved the state transition for the owner. The owner now replied:

`อนุมัติ เปิดเลย`

This is explicit authorization to accept D136 and transition the sole active
LAB-002 experiment from S20 / EXPERIMENT_LOCKED to S30 / DATA_READY.

This authorization opens **S30 only**. It does not authorize S40, Code/Fly
implementation or tuning, locked LAB-002 generation, benchmark execution,
real social raw-content processing, FlyWire work or A5 modification.

## Fresh transition verification

Immediately before recording the transition, `verify-dev` was rerun under the
pinned CPython 3.14.4 runtime. It passed with:
- 448 episodes
- 114,688 rows
- observations SHA-256
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
- truth-sidecar SHA-256
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`
These are the exact corrected D135 corpus hashes independently accepted by
D136. No source, implementation pin, seed, split rule or corpus byte changed
in this transition checkpoint.

## S30 scope

S30 is data quality/reference validation only. The fresh S30 work block must
independently validate the corrected DEVELOPMENT corpus:
- canonical schema, provenance and file hashes;
- 112 positive, 112 paired decoy and 224 background-negative roles;
- evaluator-only target truth and causal first-sufficient prefixes/deadlines;
- all 112 target/decoy nuisance matches;
- split/address identity and leakage guardrails;
- fail-closed boundary behavior;
- corrected per-tick missingness/coverage accounting.

S30 validation must not repair or regenerate the corpus. Any material defect
blocks S30 and requires a separately authorized lifecycle return.

## Exact next

Run a fresh full independent S30 validation against the corrected D135
DEVELOPMENT corpus and return either S30 EXIT CANDIDATE or S30 BLOCKED.

Even if S30 validation passes, S40 does not open automatically. A fresh
independent S30 exit review and a separate owner S30 -> S40 decision are
required before any Code/Fly baseline implementation or tuning.
