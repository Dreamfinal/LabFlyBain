# D-148 — S40 Code performance correction work log

Date: 2026-10-14 (Asia/Bangkok)
State: S40 / BASELINES_READY
Authority: D147 CPU hard-ceiling blocker

D147 blocked the D146 official run before config 0 aggregate completion after
one child consumed 0.109375 s process CPU against the frozen 0.100000 s ceiling.

D148 preserves the ceiling and all frozen Code-32 semantics. It optimizes only
the S40 child implementation: canonical-byte vector extraction replaces generic
JSON decode, fixed arithmetic is inlined, and the delimiter-safe S40 bootstrap
uses fixed nonce/tick offsets plus precomputed R00..R15 payloads.

Correction source commit:
`2571b31`.

Fresh validation:
- S40 12/12 PASS;
- D124 22/22 PASS;
- S20 15/15 PASS;
- S30 6/6 PASS;
- 32 configs x 4 independent synthetic tapes = 32,768 ticks of exact
  action and complete internal-state equivalence PASS;
- clean-worktree 128-child AppContainer stress probe PASS, max CPU 0.0625 s,
  max RSS 11,091,968 bytes;
- clean-worktree groups-0..15 transport smoke PASS, group 10 correct in both
  lanes, max CPU 0.015625 s.

The clean correction worktree remained Git-clean. Canonical DEVELOPMENT hashes,
frozen S20 source and scripts/lab002_s40.py are unchanged.

No official selection retry occurred. No winner/frontier exists. D146 remains
consumed and must not be rerun.

Exact next: commit D148 evidence, freeze a new D149 one-pass DEVELOPMENT run
plan referencing 2571b31, commit/push D149, then and only then start another
official Code-32 selection attempt.
