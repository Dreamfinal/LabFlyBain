# D-127 — Independent Rex/GPT review of D126 S20 implementation

Date: 2026-10-09 (Asia/Bangkok).
Reviewed implementation commit: `05c871600132df126395210d3a0f57a9a19ffb7a`.
Reviewed D126 checkpoint HEAD: `e279ba5ce22c8c797c744bd1bd23bf42a36fa7a4`.
Frozen protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` (D125 exact D124 bytes).
State: **LAB-002 S20 / EXPERIMENT_LOCKED; A5 S99 archived.**

**Independent verdict: ACCEPT reproducible DEV data / Gate 2 evidence;
HOLD S20 EXIT pending ONE S20 harness isolation repair.**
This is not an S10 protocol defect and does not revoke the D125 freeze.

## Scope and checks

- Followed AGENTS.md startup, read D125 frozen source/handoff,
  D126 implementation report/checkpoint, implementation source, CLI and tests.
- Git main/remote matched `e279ba5` at review start; tracked worktree was clean.
- Fresh conformance/regression suites: 13 S20, 22 D124, 16 D122,
  9 D120, 3 D118, 13 D108, 89 social radar: **165/165 PASS**.
- Fresh `py -3.14 scripts/lab002_s20.py gate1` PASS,
  frozen source pins **10/10**.
- Fresh `py -3.14 scripts/lab002_s20.py verify-dev` PASS,
  regenerated complete DEV observation and truth byte streams:
  observation SHA-256 `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`;
  evaluator-sidecar SHA-256 `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`.
- Independent local file bytes/SHA match all FOUR D126 stored
  corpus/manifest pins; visible 24,371,638 bytes and 114,688 lines,
  truth 898,894 bytes and 448 lines.
- Independently split visible JSONL into 448 contiguous 256-row tapes and
  recomputed **448/448 per-episode SHA-256** equal to visible manifest.
  Parsed truth: 112 positive, 112 paired decoy, 224 background negative,
  448 distinct split+episode IDs. First observation has exact seven-field
  allowlist and no target/episode/family fields.

Those checks support valid, reproducible synthetic DEV acquisition.
They do NOT by themselves prove a secure causal/evaluator execution boundary.

## BLOCKER R1 — the S20 harness does not enforce evaluator/future isolation

D125's Gate 1/2 handoff explicitly requires evaluator isolation and
one-row causal consumer execution before qualifying an experiment corpus.
The frozen D124 Protocol prescribes a fresh one-core contestant child
process per policy/configuration/episode, with one row released per action
and no future rows or hidden truth crossing the contestant boundary.

D126 `src/lab002_synthetic_s20.py::replay_two()` instead invokes
arbitrary Python callable consumers **in the same interpreter process**.
It preloads `rows = tape.splitlines(keepends=True)` into the parent.
The callback receives only the current row argument, but has ordinary
Python filesystem/global access with no child process, sandbox or
evaluator access restriction.

D126 `scripts/lab002_s20.py::assemble()` writes the whole future
observation stream at
`data/processed/lab002_s20_dev/contestant/observations.jsonl`,
and the evaluator's hidden truth at
`data/processed/lab002_s20_dev/evaluator/truth-sidecar.jsonl`,
readable to the same executing user. Separate directories and separate
JSONL manifests are data-organization, not access isolation.

**Minimal independent dynamic counterexample (DEV synthetic only):**
A scripted consumer passed to `replay_two()` used ordinary
`pathlib.Path.read_bytes()` inside its per-row callback to open
both the complete future observations file and evaluator truth file.
It returned SKIP on every tick. Every one of its 256 invocations
could read both files, while `replay_two()` still reported
`byte_identical=True`. This proves current tests verify byte parity,
NOT absence of forbidden filesystem side channels. The replay callback
can potentially see future observations/target truth before ROUTE.
No real Code/Fly policy exploited this; none has yet been implemented.

Because the D125 exit gate calls for isolated evaluator access and causal
consumer delivery, calling Gate 1 fully PASS and opening S30 now would
overstate the harness conformance. This is **implementation isolation**,
not a failed dataset hash, generator result or Fly performance finding.

## Bounded D128 S20 repair (no renewed planning cycle)

Work only on S20 isolation/harness mechanics and its proofs:
1. Establish a real per-episode scripted-consumer subprocess protocol:
   fresh child, one canonical observation-row IPC at a time,
   required action response before the next row, private quota ledger,
   bounded time/resource accounting scaffold; still NO Code/Fly policy.
2. Isolate the evaluator-only sidecar and entire future tape from the
   consumer's accessible filesystem/environment. Mere sibling folders,
   Python module-level privacy, or changing working directory alone is
   not an enforceable sandbox on the same Windows user. Explicitly
   document and prove the implemented trust boundary.
3. Add NEGATIVE canary tests: attempted consumer access to evaluator
   truth, full future tape, parent process state and out-of-order row
   must be denied or terminate FAIL CLOSED. The consumer's sole
   successful observation should be the row delivered by IPC.
   Verify divergent scripted actions never change future input bytes.
4. Retain **exact frozen D124 protocol** and generator/encoder/evaluator
   algorithms. Update implementation hashes and runtime pins coherently
   if harness/code changes. Do not silently alter frozen expected vectors.
5. Verify the already-generated DEV data remains **byte-identical** to
   the D126 observation/sidecar/episode hashes; avoid changing seeds
   or generating/replacing a different DEV corpus. If implementation
   changes require regeneration to validate, compare exact bytes before
   deciding the corpus remains qualified.
6. Run all S20 and inherited tests plus adversarial isolation tests.
   Return a new S20 exit candidate for independent review. No automatic
   S30 transition; owner S20 exit decision remains separate.

If actual access isolation cannot be implemented on the available
Windows execution path, report the concrete limitation and STOP.
Do not downgrade the frozen no-future/no-oracle requirement to an
informal assumption or claim isolation from directory names alone.

## Decision

**Gate 2 data-content/reproducibility: ACCEPT.**
**Gate 1 implementation mechanics: partially validated; isolation FAILS.**
**S20 exit: NO_GO until isolated harness proof. S30 stays CLOSED.**

D127 adds documentation/evidence only; no generator, frozen D124 bytes,
local DEV payload, Code/Fly contestant, social data, FlyWire source or A5
artifact is modified. DEV data is synthetic, not a benchmark. The
independent reviewer does not select performance thresholds or labels.
