# D-144 — S40 official Code-32 run BLOCKED on action transport framing

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Run plan: D143 at commit `72b60ab`
Implementation: `58c3865cab0959e6a2f829b7ad089717fe5a33d8`

## Verdict

**BLOCKED before Code-32 configuration 0 completed.**

The first official D143 one-pass DEVELOPMENT sweep failed closed before any
configuration aggregate metric, winner, or Code Pareto frontier was produced.
No result artifact was written.

D143 will not be rerun.

## Failure

The official process raised:

`lab002_synthetic_isolation.ChildFailure: CHILD_EXTRA_OR_EARLY_RESPONSE`

from the inherited S20 AppContainer response parser while executing Code-32
configuration 0.

## Root cause

The inherited child action transport is binary-framed as:

`ROUTE(group) => b"R" + bytes((group,)) + b"\n"`

The parent parser searches for the first LF byte to terminate a response line.

For requested **group 10**, the raw group byte is hexadecimal `0A`, which is
itself LF. The response therefore contains an embedded line terminator before
the actual terminator. The parent sees the remaining terminator as extra
output and fails closed with `CHILD_EXTRA_OR_EARLY_RESPONSE`.

This is an action-wire transport implementation defect. It is not:
- a DEVELOPMENT corpus defect;
- a frozen Code equation defect;
- a scoring/objective defect;
- a protocol action-semantics change.

## Scientific/run integrity

The failure occurred before config 0 aggregate scoring completed:
- completed config summaries: 0;
- winner selected: no;
- Code Pareto frontier selected: no;
- final result file: absent.

Some config-0 child episodes began before the transport failure, but no
aggregate policy outcome was emitted or persisted. A second run under the same
D143 one-pass plan is therefore prohibited; any retry must be a versioned
transport correction and a new precommitted run plan.

Fly was not evaluated. No locked data was generated or inspected. The tracked
repository remained clean after the failure.

## Required correction

Stay S40 / BASELINES_READY and preserve D143/D144.

A new versioned S40-local transport must:
1. avoid raw control bytes in action framing;
2. preserve the same `SKIP` / ROUTE group 0..15 semantics;
3. add exhaustive transport tests for every group 0..15, especially group 10;
4. retain AppContainer, causal one-row release, fresh child, one-core and
   CPU/RSS hard ceilings;
5. pass synthetic isolated transport smoke before any new DEV selection;
6. freeze a new run plan before a new official sweep.

Frozen S20 source/data pins must not be silently rewritten.

## Exact next

Create the versioned S40 transport correction and new pre-run freeze. Do not
rerun D143.
