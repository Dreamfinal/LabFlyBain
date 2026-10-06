# D-090 — Owner/Rex authorization for one fresh S70 whole-stage restart

Date: 2026-10-06, Asia/Bangkok.
Authorization base: D-089 commit
`3e2b1a21e575d2424124c842b8d41e137fae0eda`.

## Decision

Authorize **one fresh whole-stage S70 restart** under the unchanged frozen A5
Protocol V1 execution path.

D-089 remains a preserved aborted incident. Its 5,039 successful partial process
records are **not accepted benchmark evidence** and MUST NOT be merged, resumed,
completed in place, selected, scored, or used in S80 quality/time/cost/CI/
advantage calculations.

The restart must use a brand-new external destination and begin again from the
start of the frozen 896-stream x 5-repetition x 2-controller schedule = 8,960
fresh processes.

## Why this is permitted

D-089 failed mechanically in frozen bootstrap metadata verification while reading
`control/probe-release.json`, before controller import or warmup for the failed
child. The broker correctly aborted the whole stage. There is no `complete.json`,
no full verifier PASS, and no S80 analysis.

The failure investigation inspected mechanics only and records that no quality,
replay, timing, numeric, safety, advantage, or comparative outcomes were analyzed.
The restart decision is therefore made from the execution failure itself, not from
observed comparative results.

A fresh whole-stage restart preserves the protocol requirement that no failed or
skipped update is silently continued. It is preferable to resuming at entry 503,
concatenating partial output, or adding retry behavior.
## Binding restart rules

The authorized restart MUST:

1. preserve the D-089 raw stage and its pins unchanged for audit;
2. use the same frozen Protocol V1, Code, Fly, thresholds, dataset, labels,
   ordering recipes, repetitions, scheduler, worker, launcher, runtime, metrics,
   budgets and `process_time_ns`;
3. use the same accepted S70 host/split/count/provenance binding semantics from
   D-089, with no scientific or controller change;
4. use a new external destination and rerun the complete schedule from process 1;
5. perform the existing prelaunch/source/runtime/host checks required by the
   frozen execution path;
6. not read or analyze D-089 scientific outputs before or during the restart;
7. not resume, merge, skip, retry individual children, or carry state/results
   from D-089 into the fresh stage;
8. after a complete stage, run the existing S70 structural verifier and the
   existing post-run conformance suite;
9. preserve raw results and run manifests, then stop before S80 analysis;
10. make no winner, quality-advantage, cost-advantage, subgroup, or S90 claim.

D-089 may be referenced only as execution-failure/mechanics evidence.

## Retry boundary

This authorization is for **one** fresh whole-stage restart only.

If the fresh stage also aborts, preserve it and stop. Do not silently launch a
third S70 stage, alter ACL timing, add retries, patch the bootstrap, change the
launcher, or modify scientific behavior. Return to owner/Rex with the new failure
evidence for a separate decision.

## Canonical state

Canonical state remains **S70 — RUNNING / incomplete** until a complete locked
stage exists and passes the existing verification/conformance requirements.

S80 remains closed. No winner exists.

## Exact next action

Codex may now execute one fresh S70 whole-stage run under these rules. Use native
Codex filesystem/terminal/git capabilities directly as appropriate. After either
successful completion or another abort, commit/push the coherent checkpoint and
stop for Rex/GPT handoff.
