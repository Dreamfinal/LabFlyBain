# D-082 — Independent D-081 review; S60 exit remains FAIL

Date: 2026-10-05, Asia/Bangkok. Reviewed commit:
`f0cb639ca971a103ddbf31e9b9b87e02df246321` (D-081).
Independent-review base before D-081:
`2ae4eca8944d44d2782b9e2d6936ff740e28030c` (D-080).

**Decision: D-081's synthetic timer diagnosis is valid, but its interpretation as
a standalone S60 -> S70 execution blocker is not accepted. Frozen Protocol V1
already classifies resolution-limited timing as INCONCLUSIVE. S60 nevertheless
fails because the required shared fair-input/measurement harness was not completed
or frozen. Canonical state remains S60 — BENCHMARK_READY. S70 has not begun.**

## Startup and repository identity

Mandatory startup was performed from `AGENTS.md`, then `current_state.md`,
`ROADMAP.md`, `STATE_MACHINE.md`, `LAB_CHARTER.md`, relevant `DECISIONS.md`
entries, D-081/D-080/D-079/D-078/D-077/D-076/D-074/D-073 evidence, the exact
frozen protocol and `HANDOFF_PROTOCOL.md`.

`git fetch origin` succeeded. At review start:
- branch `main`;
- `HEAD == origin/main == f0cb639ca971a103ddbf31e9b9b87e02df246321`;
- divergence `0/0`;
- working tree clean.

The D-081 commit therefore exists remotely and is the canonical Codex checkpoint
being reviewed.

## 1. Scope integrity — PASS

Actual Git diff D-080 -> D-081 changes only lifecycle documentation plus new
`scripts/a5_s60/` synthetic timer diagnostic source/tests and D-081 evidence.
No frozen protocol, S20/S30 recipe/labels, Code/Fly source, Code/Fly selected
config, threshold, metric, budget or gate file is modified.

An explicit frozen-path diff returned exit 0. Current hashes remain:
- protocol SHA-256
  `797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`;
- selected Code config SHA-256
  `924679e1af8e2a669402845bc98c13a7e11b325fef7b0918ae70a0aee0a77a30`;
- selected Fly config SHA-256
  `030a5ef49e20a0adc45eeece31adcfc2420f2f6afb9fc4b1b675b007b9c95770`.

Frozen baselines remain exactly:
- Code: A5-Code-Adaptive24-V1 config 21,
  `(0.05,0.10,0.05,0.90,0.50)`, theta
  `0x1.64b1e5e797e9ap+1` = 2.786679018099517.
- Fly: A5-Fly-AL2020-PN24-V1, alpha=.05, beta=.01, KC OFF, theta
  `0x1.b27a5bdadee8fp-3` = 0.2121474434060144.

No recalibration or controller adaptation occurred.

## 2. Runtime input equivalence — NOT RUN / S60 BLOCKER

D-081 does not contain a shared Code/Fly controller harness. The new S60 directory
contains only the timer broker, synthetic worker and offline verifier. There is no
new final shared decoder/input contract and no paired dev controller execution.

Therefore D-081 provides no new proof that Code and Fly receive the same stored
contestant bytes, ordering, tick count, canonical decoder result,
known/SILENCE/UNKNOWN classification, reliability-guard decision, or absence of
contestant-visible metadata in the final S60 harness.

This objective is not failed by observed asymmetry; it is **not implemented or
measured**, so the S60 exit gate cannot be accepted.

## 3. Guard/reset equivalence — NOT RUN / S60 BLOCKER

No final shared guard/reset implementation or paired controller replay exists in
D-081. UNKNOWN taint equivalence, no-update-after-taint, run-boundary-only reset,
and identical SILENCE semantics are therefore not newly certified at S60.

Historical D-077/D-079 controller-specific conformance remains accepted and
unchanged, but it is not a substitute for the final shared S60 harness.

## 4. Scheduler equivalence — NOT RUN / S60 BLOCKER

D-081 adds no shared scheduler implementation or S60 scheduler oracle. It does not
newly prove 4 grants per 64-tick window, first-four request ordering, one
request/tick, no queue/carryover/future ranking/label priority, identical Code/Fly
logic, or no scheduler feedback.

Historical calibration scheduler evidence remains frozen, but the final shared
benchmark scheduler is not certified.

## 5. Deterministic quality logging — NOT RUN / S60 BLOCKER

No final shared Code/Fly deterministic quality logger is added or exercised.
Required intrinsic state, score, request, grant/denial, delivery, guard state,
Fly w_before/w_after/x/r and frozen Code diagnostics are not produced by a common
S60 harness. Timing separation from deterministic quality hashing is therefore
also not newly certified.

## 6. Frozen-output reproduction — BASELINES INTACT; SHARED S60 REPLAY NOT RUN

The D-080 -> D-081 diff and direct hashes prove the frozen controller source/config
bytes are unchanged. D-078 and D-080 previously and independently reproduced the
selected Code and Fly dev behavior. D-081 does not invalidate those accepted
freezes.

However D-081 intentionally performs no Code/Fly controller execution. Thus there
is no fresh reproduction through the final shared S60 harness, because that
harness does not yet exist. No threshold pool is rebuilt and no recalibration is
performed in D-082.

## 7. Isolation — PASS FOR TIMER DIAGNOSTIC ONLY; FINAL CONTROLLER ISOLATION NOT RUN

The D-081 timer broker reuses the unchanged D-079 native AppContainer launcher and
restricts ACL mutation to a newly created external stage. `Container.grant()`
and `revoke()` reject paths outside that stage root.

The committed D-081 offline verifier was rerun independently and reconstructed:
- 5 fresh diagnostic processes;
- 2,628,838 raw clock rows;
- 170 native forbidden denials;
- 34 ACCESS_DENIED=5 probes per process;
- zero capabilities, no inherited handles, one-process job and one-core affinity.

Metadata revocation, inaccessible host proof and unwritable release-channel checks
also reconstruct. This proves the timer diagnostic boundary only. It does not
certify the future shared Code/Fly S60/S70 controller process.

## 8. S70 timing methodology — IMPLEMENTATION INCOMPLETE

Frozen Protocol V1 Section 8 requires, among other things:
- 5 fresh processes per locked run/controller;
- discarded dev F01 run0 warm-up before each measured process/run and reset;
- repetition-0 controller order from frozen locked `U(2)` / name `order`,
  then alternation for repetitions 1..4;
- one CPU core;
- `process_time_ns` around numeric update/request only;
- decoder/logger/scheduler excluded from numeric CPU numerator;
- guard CPU separate;
- full wall time separate;
- initialization separate and amortized;
- known/untainted-tick normalization, full-run /1024 metric and median over five;
- no skipped timeout updates;
- absolute and incremental peak RSS.

D-081 implements none of the controller timing/order/warm-up/resource wiring.
It only tests the resolution/attribution behavior of the frozen CPU clock.
Therefore the S70 timing harness is not ready, independent of whether a
resolution-limited final statistic is permitted to be INCONCLUSIVE.

## 9. Timing-resolution risk — DIAGNOSTIC CONFIRMED; NOT A STANDALONE EXECUTION BLOCKER

D-081's committed raw evidence is valid. Reference CPython 3.14.4 timer tests rerun
7/7 PASS and the committed offline verifier reproduces the exact D-081 result.

D-082 also ran one completely fresh synthetic recheck through the same pinned
broker into a new external stage, with no controller or dataset execution. The
fresh verifier reconstructed:
- 5 processes;
- 2,696,865 raw clock rows;
- 170 native ACCESS_DENIED=5 probes;
- positive CPU-step minimum/GCD = 15,625,000 ns in every process;
- CPU-delta-over-enclosing-wall counts = 39, 36, 38, 41, 42.

Fresh stage:
`C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/a5-s60-d082-timer-recheck`

Its `timer-resolution.json` is 15,316 bytes, SHA-256
`63030f6fdc5b38d14ce207bae542b7cf5db1ada1f5ae47de4daf5bf86a576db1`.
Its preflight is byte-identical to the D-081 final preflight: 80,413 bytes,
SHA-256
`2ea0b99293c6bc6d8e738f2e9d141bf7c631ab1c661e6f0358f3d5c8570747d0`.

The observed process CPU accounting quantum is therefore coarser than the frozen
10 ms p99 ceiling and cannot reliably attribute narrow per-tick numeric work.
Raw all-sample p99=0 is not evidence that the work costs zero CPU.

However the frozen protocol already specifies the disposition of this case:
Section 8 says tiny cost differences below clock resolution/noise are inconclusive;
Section 9 says timer-resolution-limited denominators are inconclusive and lists
resolution-limited timing under INCONCLUSIVE. Accordingly, D-082 does **not**
accept D-081's timer finding as a standalone reason to prohibit S70 execution.
The frozen `process_time_ns` method must remain unchanged and the raw evidence
must be retained; any resolution-limited S70 cost/resource conclusion is reported
INCONCLUSIVE and cannot support a speed/cost advantage. A different timer,
batching method or protocol interpretation would require an explicit versioned
change, but no such change is required merely to continue implementing the
already-frozen harness.

## 10. Resource accounting — NOT RUN / S60 BLOCKER

The final same-method accounting for persistent numeric state, working numeric
memory, idle runtime, incremental/absolute RSS, numeric CPU, guard CPU,
initialization and full wall time is not implemented in D-081. Historical S40/S50
resource numbers are not fresh S60 shared-harness measurements.

## 11. Locked boundary — PASS

D-081 executed no Code/Fly controller and no dataset replay. D-082 also executed
only synthetic timer diagnostics and offline verification. No locked controller
outcome was opened. S70 has not begun.

## Independent decision

**S60 exit: FAIL. State remains S60 — BENCHMARK_READY.**

The failure is caused by the unfinished S60 fair-input/conformance/measurement
harness, not by an observed Code/Fly asymmetry and not by timer resolution alone.
D-081 is accepted as a valid environment-specific timing diagnostic; its
standalone execution-blocker interpretation is superseded by the frozen
protocol's explicit INCONCLUSIVE handling.

Exact next action:
1. Preserve both frozen baselines and exact Protocol V1; do not recalibrate.
2. Complete the still-missing dev-only final shared decoder/guard/reset/input
   contract, paired byte equivalence, scheduler, deterministic logging,
   frozen-output replay, controller isolation, resource accounting and complete
   warm-up/reset/five-repetition/order timing wiring.
3. Keep the frozen `process_time_ns` method. Test/log it exactly as specified;
   mark resolution-limited cost/resource interpretation INCONCLUSIVE rather than
   substituting another timer or claiming a speed result.
4. Perform a new independent S60 exit review.
5. Only after the S60 fair-input/harness gates pass may canonical state advance
   to S70. Locked execution remains closed until that transition.
