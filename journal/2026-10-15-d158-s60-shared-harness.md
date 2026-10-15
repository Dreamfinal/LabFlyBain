# D-158 — S60 shared harness implementation work log

Date: 2026-10-15 (Asia/Bangkok)
State: S60 / BENCHMARK_READY

Implemented S60-only shared harness in commit `3f24f28`.

The harness does not change frozen Code/Fly. It replays only frozen condition A
(Code9/Fly1), validates one contestant-visible canonical tape before both
children, then releases identical row bytes causally through the inherited
AppContainer mechanics. Encoder CPU/wall and child CPU/wall/RSS are recorded
separately; end-to-end CPU is encoder+child.

A loader bug was caught fail-closed before any run: the DEV contestant manifest
uses episode key `sha256`, not `tape_sha256`. S60 loader was corrected before
source freeze.

A module/script naming collision was also caught before evidence freeze:
`scripts/lab002_s60.py` shadowed an initially named `src/lab002_s60.py`.
The library was renamed to `src/lab002_s60_shared.py`.

After those S60-local corrections:
- compile PASS;
- S60 5/5;
- S40 12/12;
- S50 10/10;
- D124 22/22;
- S20 15/15;
- S30 6/6.

Source committed at `3f24f28`.

Clean detached worktree replay:
- S60 5/5;
- S40 12/12;
- S50 10/10;
- D124 22/22;
- S30 6/6;
- D150 Code verifier PASS;
- D155 Fly verifier PASS;
- lane-swap two-AppContainer smoke PASS;
- tracked worktree clean.

Smoke proves byte parity, lane symmetry, AppContainer/one-core isolation, hard
resource ceilings, and frozen CPU timing UNQUALIFIED disposition.

No full DEV readiness run and no locked data access occurred.

Exact next: D159 precommitted full-448 DEV shared-harness plan, then one D160 run.
