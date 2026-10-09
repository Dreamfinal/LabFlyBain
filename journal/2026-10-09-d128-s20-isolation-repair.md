# D128 — S20 consumer isolation and causal harness repair

Date: 2026-10-09 (Asia/Bangkok)
Repository baseline: `08acff8b198966efa33a0846ad7cdef8e6ac81ad`
Scope: one bounded LAB-002 S20 harness repair for D127 finding R1.

## Changes

- Added `src/lab002_synthetic_isolation.py`, a Windows AppContainer runner using
  fresh scripted child processes, challenged one-row IPC, private parent quota
  ledgers, token/affinity checks, CPU/RSS/wall monitoring, and fail-closed
  protocol/resource handling.
- Routed `replay_two` and `replay_population` through the isolated runner.
- Added seven executable D128 adversarial tests and updated S20 mechanics tests
  to use script source instead of same-process Python callbacks.
- Updated Gate 1 and implementation pin generation to include the isolation
  runner and D128 suite. Added the D128 report and checkpoint.
- Preserved the frozen D124 protocol source, generator/evaluator equations, and
  all four existing local DEVELOPMENT payload/manifest files byte-for-byte.

## OS boundary

Host: Windows 11 `10.0.26200`; CPython 3.14.4. The launching token was medium
integrity; Administrators membership was deny-only. No elevation, new Windows
account, machine-wide ACL or policy change was used. Windows AppContainer
profiles used unique package SIDs. Child tokens were queried and confirmed as
AppContainer tokens with the expected package SID. The child had no capabilities
and only three inherited handles (the anonymous IPC pipes). Its working
directory and environment did not contain project or corpus paths.

The runtime required package-SID read/execute ACLs for CPython. The runner
removed those temporary ACLs and deleted the AppContainer profiles on close.
After verification, `icacls` on the Python runtime root showed no D128 package
SID entries. The adversarial suite proved denial of absolute, extended-path and
traversal reads of both complete corpus files; a deliberately inheritable truth
file handle failed in the child with `STATUS_INVALID_HANDLE` (`0xC0000008`).
Private state and quota reset were exercised across repeated fresh children.

## Verification evidence

The CPython 3.14.4 `pin-implementation` command ran Gate 1 and passed:
13 S20 tests, 7 D128 isolation tests, 22 D124 tests, and 10/10 D125 frozen
source pins. Separate D128 run: 7/7; separate S20 run: 13/13.

Inherited suites passed: D122 16/16, D120 9/9, D118 3/3, D108 13/13, and
social radar 89/89. D124 22/22 also passed in Gate 1. Total with D128:
**172/172** (the historical D126 regression set remains 165/165).

`scripts/lab002_s20.py verify-dev` passed: 448 episodes, 114,688 rows, visible
SHA-256 `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`,
truth SHA-256 `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`.
Independent `Get-FileHash` checks matched both payloads and both manifests to
the D126 stored byte and SHA-256 pins (4/4).

During implementation, a hand-built environment block was rejected by Windows
with WinError 203; the launcher was changed to snapshot a temporarily stripped
supervisor environment and restore it immediately after `CreateProcessW`.
Initial adversarial scripts exceeded the frozen 100 ms CPU ceiling; the probes
were reduced to a one-row child diagnostic while full 256-tick replay continues
to enforce the original limit. A first CRT inherited-handle probe terminated
with invalid-handle status; the test now treats that exact OS failure as a
denial result. No limits were raised.

## Disposition

**S20 EXIT CANDIDATE pending independent review.** D128 does not open S30. A5
remains archived. No Code/Fly controller, locked data, benchmark, social raw
content or FlyWire material was accessed.

See `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D128.md`
and `experiments/LAB-002-social-news-radar/manifests/d128-s20-isolation-repair/checkpoint.json`.
