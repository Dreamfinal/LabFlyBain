# D-085 — Independent D-084 S60 exit review; FAIL on isolation clean-start ordering

Date: 2026-10-05, Asia/Bangkok. Reviewed commit:
`524f78fcfb70865661473f1aa03b8ac36d5bed37` (D-084).
Review base before D-084:
`1a1f14932809118098a942b9ee42671438622e3f` (D-083).

**Decision: S60 exit FAIL. Canonical state remains S60 — BENCHMARK_READY.
S70 has not begun and no locked Code/Fly controller execution is authorized.**

The blocker is not timer resolution, controller quality, or a baseline change.
The blocker is the interrupted-Final2 cleanup chronology. D-084 states that the
remaining Final2-owned SID grants/profile were cleaned before Smoke3 and that
Final3 was unaffected. Raw external artifact times and Final3 process creation
times show the cleanup script/log/receipt were created while Final3 was already
running, after more than one thousand Final3 controller launches. Therefore
Final3 did not start from the required demonstrably clean post-cleanup isolation
state.

## Startup and repository identity

Mandatory startup was performed from `AGENTS.md`, followed by
`current_state.md`, `ROADMAP.md`, `STATE_MACHINE.md`, `LAB_CHARTER.md`,
`DECISIONS.md`, `HANDOFF_PROTOCOL.md`, D-084 evidence, the D-083 through
D-073 freeze/review chain, and literal frozen A5 Protocol V1.

At review start:
- branch `main`;
- `git fetch origin` succeeded;
- `HEAD == origin/main == 524f78fcfb70865661473f1aa03b8ac36d5bed37`;
- divergence `0/0`;
- working tree clean.

The D-084 commit therefore exists on the fetched remote main and is the exact
checkpoint reviewed here.

## 1. Scope integrity — PASS

The actual D-083 -> D-084 diff adds S60 harness/instrumentation/evidence and
lifecycle documentation. An explicit frozen-path diff shows no change to
Protocol V1, Code/Fly frozen source/config, selected thresholds, payload
decoder, dataset/labels, calibration pools, metrics, budgets, or gates.

Twenty-seven D-077/D-079 frozen source/config/protocol pins were rehashed from
current bytes: 27 checked, 0 mismatches. Protocol V1 remains 34,270 bytes,
SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`
and git blob `606ff3c418b1dd3bcb75d3cf348ae3c38352854d`.

Frozen baselines remain:
- Code: A5-Code-Adaptive24-V1, config 21,
  `(0.05,0.10,0.05,0.90,0.50)`, theta
  `0x1.64b1e5e797e9ap+1` = 2.786679018099517;
- Fly: A5-Fly-AL2020-PN24-V1, alpha=.05, beta=.01, KC OFF, theta
  `0x1.b27a5bdadee8fp-3` = 0.2121474434060144.

No recalibration, threshold-pool rebuild, reselection, controller repair, or
protocol adaptation was performed in this review.

## 2. Shared input equivalence — no blocker found before isolation failure

Source inspection confirms one shared strict decoder calls the canonical payload
decoder and performs the single integer -> binary64 division boundary. The broker
creates paired Code/Fly stages from the same stored dev bytes, checks whole-stream
and per-tick equality before execution, and keeps host identity metadata outside
the contestant stage.

Raw Final3 contains exactly 1,680 pair records covering 336 entries x 5
repetitions, and exactly 3,360 opaque process-stage directories. No contrary
input-asymmetry evidence was found before the isolation clean-start blocker made
S60 exit impossible.

## 3. Decoder / guard / UNKNOWN / SILENCE / reset — PASS fresh conformance

Fresh CPython 3.14.4 conformance exercises the shared decoder, UNKNOWN suffix
quarantine/no numeric update, run-boundary reset, SILENCE known-zero behavior,
and mixed 1,024-tick equivalence against the frozen controller classes.

The fresh full A5 test suite passes **54/54**.

## 4. Scheduler — PASS fresh conformance

The shared scheduler is a causal first-four-per-fixed-64 implementation with no
queue/carryover/future ranking/label priority. Fresh adversarial-oracle tests and
no-scheduler-feedback tests pass. The scheduler outcome is not fed into either
controller recurrence.

D-084's committed verifier reports 123,015 scheduler denials across the five
repetitions. This review did not complete a second full 3.44M-row verifier after
the independent isolation blocker became conclusive.

## 5. Deterministic logging — no blocker found before isolation failure

Source inspection confirms deterministic quality records contain tick/kind,
guard, score, request, grant/denial/delivery, Fly w/x/r diagnostics or Code
state diagnostics. CPU/wall timestamps are written separately and are not part
of deterministic quality hashing. Fresh tests reject changed repetition quality
digests.

## 6. Frozen-output reproduction — accepted hashes remain pinned; full fresh verifier stopped after blocker

D-084's committed evidence records the exact accepted D-077/D-079 hashes:
- Code score `7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57`;
- Code state `47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44`;
- Code quality `561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd`;
- Fly score `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`;
- Fly state `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`;
- Fly quality `bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178`.

A fresh full offline-verifier run was started against raw Final3, but was stopped
after the clean-start isolation contradiction independently made S60 exit FAIL.
No partial review-verifier receipt was created. This decision therefore does not
upgrade D-084's committed full verifier into independent acceptance.

## 7. Process / repetition / accounting — PASS structural reconstruction

Independent raw-stage reconstruction finds:
- 3,360 process directories;
- 3,360 isolation proof files;
- 3,360 launch records;
- 3,360 unique `(pid, creation_time_100ns)` identities;
- Code 1,680 launches; Fly 1,680 launches;
- repetitions 0..4 each contain 672 launches;
- 336 distinct dev entries;
- 1,680 pair records, 336 per repetition;
- completion seal: 336 streams, 5 repetitions, 3,360 processes;
- completion explicitly records `S70_execution=false` and
  `locked_contents_opened=false`.

This matches `336 x 5 x 2 = 3,360`. D-084's accounting formulas for
688,128 primary quality rows and 3,440,640 warm-up/verification rows are
arithmetically consistent with the stage shape.

## 8. Isolation implementation — native mechanism is strong, but S60 isolation exit FAILS on chronology

The worker/broker uses the frozen zero-capability AppContainer launcher, no
inherited handles, one-process job limit and single-core affinity. The retained
Final3 stage has 3,360 isolation files. The D-084 verifier reconstructs native
`ACCESS_DENIED=5` probes and the fresh tests cover verifier rejection behavior.

However these facts do not cure the temporal clean-start failure below.

## 9. Partial-run / ACL cleanup incident — **FAIL / S60 BLOCKER**

D-084 journal states that Final2 stopped after 802 launches; an audited cleanup
removed its remaining SID grants/profile; Smoke3 then passed ten processes; and
Final3 was unaffected.

Raw artifact chronology contradicts that ordering:
- Smoke3 preflight: **2026-10-05 10:21:29 +07:00**;
- Final3 preflight: **2026-10-05 10:22:51 +07:00**;
- Final3 first process creation: **10:22:52.2596833 +07:00**;
- cleanup script creation: **10:48:19.6868943 +07:00**;
- cleanup revoke-log creation: **10:48:51.6235942 +07:00**;
- cleanup receipt creation: **10:48:54.1115885 +07:00**;
- Final3 last process creation: **11:30:06.3276651 +07:00**.

By the time the cleanup script itself existed, **1,263 Final3 launches** had
already occurred. By revoke-log creation, **1,286** had occurred; by cleanup
receipt creation, **1,288** had occurred.

The cleanup script is not a passive report generator. At startup it opens the
Final2 AppContainer SID mapping, reads its display name, removes that SID from
the Final2 stage ACL recursively, audits every path, calls
`DeleteAppContainerProfile`, and only then writes the receipt. Because that
script succeeded, the Final2 profile mapping necessarily still existed when
the script ran during Final3.

The three run SIDs are distinct:
- Final2:
  `S-1-15-2-2604308770-3323071879-514105288-4096622297-446520035-3812295410-3565608059`;
- Smoke3:
  `S-1-15-2-639666419-2601731437-3300831143-3826329446-653567995-57113297-301242833`;
- Final3:
  `S-1-15-2-3134503640-750435714-148867469-3254574523-3745936757-283233736-2539824004`.

Distinct SIDs reduce the likelihood of direct cross-run access, but the review
gate requires stronger evidence: no stale SID/profile/grants and a clean
isolation state **before** Final3 starts. That condition is contradicted by the
raw chronology, so it cannot be waived as harmless after the fact.

Current after-the-fact state is clean: a live read-only `icacls /findsid`
scan processes all 16,761 Final2 paths with no matching SID, and the Final2
profile registry mapping is absent. That proves cleanup eventually succeeded;
it does not retroactively establish a clean Final3 start.

This is the decisive S60 blocker.

## 10. Runtime / host attestation — no independent blocker

Final3 preflight pins CPython 3.14.4, native Windows build 26200,
`AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD`, affinity mask 1 and
`GetProcessTimes()`. Broker source captures host attestation before first
launch and checks it before each launch. No AppContainer compatibility string is
used as the native OS pin.

## 11. Timing methodology — PASS source/conformance; result remains INCONCLUSIVE

The worker performs the prescribed dev F01/run0 discarded warm-up, resets,
uses five fresh processes, frozen locked-namespace ordering with alternation,
one core, `process_time_ns` around numeric update/request only, separate guard
CPU, separate initialization and full wall time, known/untainted normalization,
full-run /1024 reporting and no skipped timeout updates.

Fine CPU timing remains resolution-limited. Qualified CPU values remain null and
timing/cost remains **INCONCLUSIVE**. This is not the S60 blocker and no alternate
timer/batching method is introduced.

## 12. Full wall time — wiring accepted as operational evidence only

Full wall measurement encloses initialization plus the complete measured run and
therefore includes common decoder/logger/scheduler infrastructure after warm-up.
D-084's dev median ranges remain operational descriptions only, not locked
comparative evidence or a winner claim.

## 13. Resource accounting — no independent blocker

The same worker/method records idle runtime, absolute peak RSS, incremental peak
RSS, initialization, numeric CPU, guard CPU and full wall time for both
controllers. Structural numeric counts remain separate from aggregate RSS:
Code 960/1280 bytes persistent/working; Fly 192/704 bytes. No structural-byte
subtraction is used to fabricate isolated numeric RSS.

## 14. Conformance — PASS

Fresh explicit CPython 3.14.4 run:
**54 tests run, 54 passed, 0 failed**.

Coverage includes shared decoder equivalence, mixed 1,024-tick frozen behavior,
UNKNOWN/SILENCE/reset, adversarial scheduler oracle, no scheduler feedback,
malformed canonical-wire rejection, verifier rejection tests, legacy Code/Fly
conformance, and timing-resolution rejection logic.

## 15. Locked boundary — PASS

No locked Code/Fly controller was executed in this review. The raw Final3
completion seal says `S70_execution=false` and `locked_contents_opened=false`.
The review verifier is offline and never launches a controller; it was stopped
after the blocker became conclusive.

There is still no Code-vs-Fly winner.

## Independent decision

**S60 exit: FAIL. State remains S60 — BENCHMARK_READY.**

D-084 has substantial valid dev-harness evidence, but its partial-run cleanup
chronology is not merely undocumented: raw evidence shows the cleanup occurred
after Final3 began. The mandatory clean-isolation-start condition is therefore
not satisfied.

Exact next action:
1. Preserve Protocol V1, D-077 Code, D-079 Fly, dataset, labels, budgets, metrics,
   thresholds and timing method unchanged.
2. Do not repair/recalibrate either contestant.
3. Before any replacement final dev S60 run, prove the interrupted Final2 SID
   grants/profile are absent and pin that proof **before preflight and before the
   first controller launch**.
4. Run a new dev-only S60 final stage from that clean isolation state, with a new
   external destination and no reuse of Final3 as certifying evidence.
5. Rerun the full offline verifier and 54-test conformance suite against the new
   final stage.
6. Submit a new independent S60 exit review.
7. Only a passing review may transition to S70. Locked execution remains closed.
