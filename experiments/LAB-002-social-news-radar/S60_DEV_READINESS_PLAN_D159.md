# D-159 — Precommitted S60 full-DEV readiness plan

Date: 2026-10-15 (Asia/Bangkok)
State: S60 / BENCHMARK_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `3f24f28`

## Purpose

Freeze the one-pass certifying S60 DEVELOPMENT shared-harness run before any
full-run outcome is observed.

## Frozen D159 run

The D160 run is predeclared as:
- 448 fixed DEVELOPMENT tapes;
- frozen condition A only: Code config 9 and Fly config 1;
- 896 fresh AppContainer children total;
- one pass only;
- no manual rerun;
- no hybrid;
- no evaluator-truth input to the replay harness;
- no locked data.

Lane assignment is fixed by presentation ordinal:
- Code lane = ordinal mod 2;
- Fly lane = 1 - Code lane;
- expected balance: 224/224 for each policy.

## Frozen measurement contract

- encoder CPU: `time.process_time_ns`;
- encoder wall: `time.perf_counter_ns`;
- child CPU: inherited GetProcessTimes launch-through-exit;
- child wall: inherited monotonic launch-through-exit;
- end-to-end CPU: encoder CPU + child process CPU;
- end-to-end wall: encoder start through child completion;
- peak RSS: whole-child peak working set;
- hard child CPU ceiling: 0.100 s;
- hard child RSS ceiling: 64 MiB;
- comparative CPU qualified only if every policy episode satisfies the frozen
  positive-step/GCD rule; otherwise no comparative CPU claim.

## Required replay checks

Every DEV episode must:
- reproduce the frozen D150 Code9 action hash;
- reproduce the frozen D155 Fly1 action hash;
- feed identical canonical tape bytes to both policies;
- reproduce input == consumed SHA for each child;
- run in AppContainer with one-core affinity;
- remain under hard CPU/RSS ceilings.

Frozen Code/Fly result hashes, source/runtime pins and all five DEVELOPMENT
artifact hashes are pinned in `run-plan.json`.

## Pre-run validation

Before freeze:
- D158 implementation evidence is committed/pushed;
- plan JSON parses;
- `verify_plan()` passes against current Git/source/data;
- D160 output path is absent;
- main == origin/main;
- no selection/locked outcome has been observed.

## Scope

No D160 full DEV run occurs in D159.
No locked seed/salt/data generation or S70 work occurs.

## Exact next

Commit and push D159. Then execute exactly one D160 full-448 DEVELOPMENT
shared-harness readiness run to the predeclared output path. On failure preserve
the failure evidence and do not rerun D159.
