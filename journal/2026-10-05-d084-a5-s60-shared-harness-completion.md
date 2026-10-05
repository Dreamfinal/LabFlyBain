# D-084 — S60 shared-harness completion

Date: 2026-10-05, Asia/Bangkok

D-084 records the completed dev-only shared input, decoder, reliability guard,
scheduler, numeric adapter, logging, replay, isolation, resource-accounting,
and timing-order work under the unchanged A5 Protocol V1. Canonical state stays
S60 — BENCHMARK_READY. The next action is a new independent Rex/GPT S60 exit
review; this journal entry is not that approval and does not open S70.

## Completion counts

The final run used 336 dev streams, five fresh repetitions, and two frozen
controllers, for 3,360 fresh controller processes. The quality ledger counts
688,128 rows once. Two separate verifier quantities are retained: 3,440,640
warm-up rows were discarded before quality scoring, and 3,440,640 quality rows
were verified by frozen repetition-0 replay and exact quality-byte equivalence
across repetitions. Cached verification
reports 688,128 frozen-replay rows with zero mismatches and 3,440,640 quality
rows with exact bytes. The run contains 240 F11 regular/jitter checks and
169,370 tainted suffix rows across five repetitions with no numeric update,
triggered by 240 UNKNOWN events across those repetitions.

The accepted frozen hashes are unchanged:

- Code score: `7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57`
- Code state: `47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44`
- Code quality: `561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd`
- Fly score: `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`
- Fly state: `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`
- Fly quality: `bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178`

## Frozen scope and isolation

Protocol V1 and Code D-077/D-078 plus Fly D-079/D-080 remain byte- and
parameter-frozen. No tuning, recalibration, threshold repair, calibration-pool
rebuild, label change, budget change, locked controller execution, or S70 work
was performed. Each child received only opaque stored input and warm-up bytes;
host identity and evaluator metadata stayed outside the child boundary.

Strict current-host OS, CPU, interpreter, affinity, and timer attestation was
captured before the first launch. Isolation evidence is actual AppContainer
native `ACCESS_DENIED` output. Original protected files received no ACL changes.
The first partial stage stopped after 193 processes when live source pinning
detected cleanup hardening. Final2 was intentionally stopped after 802 processes
because review found that historical D079 host evidence did not pin the current
host before launch. PowerShell interruption then left its outer runtime uncleared.
Its completed
child directories had already been revoked, but outer-runtime/root grants and a
temporary profile remained. A separate audited cleanup removed only the
final2-owned SID recursively inside its verified external stage and deleted the
exact profile identified by the SID mapping. The native ACL audit covered
16,761 paths and passed: remaining owned-SID grants `0`, `profile_deleted`
`true`, `original_paths_modified` `false`, and `icacls` return `0`. Smoke3
passed ten processes. These partial and smoke records are retained mechanics
evidence and are not added to the final process count. The cleanup audit and
pinned revoke log are retained at
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s60-d084-partial2-cleanup.json`,
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s60-d084-partial2-acl-revoke.txt`,
and `C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\cleanup-d084-partial2.py`. Final3 was unaffected.

The raw stage is retained at
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s60-d084-final3`.

## Timing and memory interpretation

The frozen `process_time_ns` method remains the declared timing method. Raw
timing is retained, qualified timing values are null, and the timing/cost
interpretation is INCONCLUSIVE. No speed or cost advantage is claimed.

Structural numeric memory is reported separately from measured aggregate RSS.
Aggregate RSS includes common runtime, parser, reliability guard, and logger
memory. Numeric structural bytes cannot be subtracted from aggregate RSS to
claim isolated numeric memory. The raw resource summary and denial totals are
reported in the committed D-084 independent-verification record.

## Raw dev resources

Raw resource summary (336 per-run medians of five repetitions per controller):

| Controller | Full wall median range, ms | Maximum absolute peak RSS, MiB | Maximum incremental peak RSS, MiB | Numeric persistent bytes | Numeric working bound, bytes |
|---|---:|---:|---:|---:|---:|
| Code | 109.095–235.864 | 30.531250 | 6.347656 | 960 | 1280 |
| Fly | 48.041–110.484 | 30.480469 | 6.355469 | 192 | 704 |

RSS maxima use every process, rather than a median. Every incremental peak is below
128 MiB; numeric persistent and working storage are below 4,096 and 65,536 bytes.
Numeric violations are zero. These dev wall measurements are operational descriptions;
they do not establish a CPU/cost advantage. Exact byte/ns values and raw five-repetition
medians remain in the checkpoint and independent verification records.

The independent verifier reconstructs 142,797 native
`ACCESS_DENIED` probes and 123,015 scheduler budget denials
across five repetitions. It verifies 20,220 SILENCE
numeric updates; SILENCE requests are zero. Native access denials and attention
budget denials are distinct measurements.

## Verification and reproducibility

Startup followed the repository entry/handoff sequence and fetched a clean
`main == origin/main` at D083 `1a1f14932809118098a942b9ee42671438622e3f`.
The new shared decoder converts each stored wire event once and supplies only
`s` and kind to both numeric adapters. Every tick advances the same guard;
first UNKNOWN quarantines the whole suffix with unchanged numeric state.
Fresh construction after the discarded F01/run0 warm-up proves run-boundary reset.

The independent verifier anchors D074 identities and wire/warm-up pins, reconstructs
688,128 repetition-0 rows against frozen controller
state/score/request and first-four-per-64-tick scheduler decisions, and verifies
3,440,640 quality rows through exact decompressed byte equivalence
bound to entry, controller and canonical input identity. Every repetition is parsed
and checked against its own replay summary. It matches all six accepted legacy hashes,
checks exact native denial sets,
and reconstructs raw CPU/wall/RSS calculations and medians. Source/runtime catalogs,
retained source snapshots, child identities, prelaunch host metadata and launch order
are checked. Sealing additionally checks compressed quality/replay byte identity
across repetitions and F11 whole-stream/per-tick equality. Repeated quality counts
once; F11 jitter members are diagnostics, not a second independent quality sample.

54/54 A5 tests pass on CPython 3.14.4, including mixed
1024-tick frozen-controller equivalence, an independent adversarial scheduler oracle,
no scheduler feedback, malformed inputs and verifier rejection cases.
Internal source-risk review passes for this dev evidence. It is separate from the
pending Rex/GPT independent S60 exit review.

The host and every child share native Windows build 26200 (`RtlGetVersion`).
The host CPU is `AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD`, affinity is
mask 1, and the timer is unchanged `GetProcessTimes()`. The AppContainer compatibility
OS string may report build 26100; it is retained diagnostically and is not the native
OS pin. See [the harness guide](../experiments/LAB-001-fly-characterization/A5_S60_SHARED_HARNESS_V1.md)
for source contracts and exact reproduction commands.

Execution/verification used explicit CPython 3.14.4 with
`scripts/a5_s60/a5_s60_benchmark.py` and `scripts/a5_s60/a5_s60_benchmark_verify.py`;
the broker completed the entire final3 stage and returned zero. The sealer writes
the committed checkpoint and pins every quality/replay/timing/isolation/input artifact.

## Evidence

- [D-084 checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/checkpoint.json)
- [D-084 independent verification](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/independent-verification.json)
- [D-084 source-risk review](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/source-risk-review.json)
- [D-084 conformance](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/conformance.json)
- [D-084 external artifact pins](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/external-artifact-pins.json)
- [D-084 execution source freeze](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/execution-source-freeze.json)
- [D-083 checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d083/checkpoint.json)
- [D-083 owner replan](../journal/2026-10-05-d083-owner-s60-business-priority-replan.md)
- [D-073 Protocol V1 freeze](../journal/2026-10-05-d073-a5-protocol-v1-freeze.md)
