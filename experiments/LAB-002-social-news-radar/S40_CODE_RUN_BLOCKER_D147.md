# D-147 — Replacement official Code-32 run BLOCKED on hard CPU ceiling

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Run plan: D146
Run-plan commit: `8fb4826`

## Verdict

**S40 remains BLOCKED.**

The second official one-pass Code-32 DEVELOPMENT attempt failed closed before
configuration 0 aggregate completion because one isolated child exceeded the
frozen per-episode process-CPU hard ceiling.

Observed failure:

`EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`

Frozen hard ceiling:

`0.100000s / episode`

No configuration summary line was produced. No D147 result file exists. No
winner or Code Pareto frontier was selected.
## Why this is a real gate

Protocol V1 requires each policy/configuration/episode child to stay at or below
100 ms process CPU. The inherited isolation harness enforces the same constant
during execution and again at child finish.

The observed 0.109375 s exceeds the frozen ceiling, so the harness correctly
fails closed. This is not treated as a timer-qualification warning: Protocol V1
states a hard ceiling breach is invalid even when comparative CPU timing is not
qualified for speed claims.

## Run custody

D146 was committed and pushed before execution. The D147 output path was absent
before launch and remains absent after failure.

The official attempt consumed the D146 one-pass authorization and **D146 must
not be rerun**.

Some child episodes ran before failure, but zero Code configuration aggregates,
zero winner and zero Pareto frontier were produced or persisted.

No Fly work, locked LAB-002 data, benchmark or S50 transition occurred.
## Scope of any correction

The 100 ms ceiling may not be weakened or reinterpreted.

S40 may make a new versioned implementation-engineering correction only if it
preserves the exact frozen Code-32 equations, grid, action semantics, scoring,
objective, tie rule and Pareto rule.

A valid correction must prove:
- exact action equivalence to the frozen trusted CodePolicy across all 32
  configs on independent test tapes;
- delimiter-safe transport remains intact;
- real AppContainer resource headroom below the unchanged 100 ms / 64 MiB
  hard ceilings;
- inherited D124/S20/S30 gates still pass;
- DEVELOPMENT corpus bytes remain unchanged.

A new precommitted one-pass plan is required before any further official
selection attempt.

## Exact next

Preserve D147 as failed-run evidence. Develop a versioned S40-local,
semantics-preserving Code child performance correction, validate equivalence and
resource headroom, commit it, then freeze a new run plan. Do not rerun D146.
