# D-087 — Lean corrective S60 replacement complete; independent review pending

Date: 2026-10-06, Asia/Bangkok. Startup commit:
`b60ada0c0e598972342f3e9846eca2c9fc9c49ba` (D-086).

One dev-only corrective controller run is complete. Canonical state stays
**S60 — BENCHMARK_READY**. This checkpoint supplies replacement evidence for
D-085; it does not approve S60 -> S70 or reopen locked execution.

## Startup and scope

Used Serena for repository reading/documentation and RDC Local for filesystem,
shell, processes, native Windows evidence and data processing. No GUI was needed.
Read AGENTS/current_state, ROADMAP, STATE_MACHINE, LAB_CHARTER, relevant DECISIONS,
HANDOFF_PROTOCOL, D-086/D-085, D-084 evidence/guide and the linked freeze/review
chain. Fetch succeeded; clean main == origin/main at the expected startup commit.
External TopTeam context resolved the canonical LabFlyBain workspace, with
repo_files_created=0. Team coordination and one-shot execution helpers stay external.

D-087 preserves the original D-084 broker, worker, verifier, sealer, tests and
scientific sources. There is no new S60 framework, calibration, threshold-pool
rebuild, scientific gate, timer, contestant, dataset/label/metric/budget change,
locked controller execution, or winner claim.

## Prelaunch clean-start proof

The passing read-only receipt verifies the missing D-085 facts:

- Frozen D-077/D-079 scientific pins and all D-084 source pins match.
- All 622 runtime files match the complete frozen D-079 runtime catalog.
- Final2 SID
  `S-1-15-2-2604308770-3323071879-514105288-4096622297-446520035-3812295410-3565608059`
  has no AppContainer registry mapping or named profile directory.
- Native DACL inspection finds zero Final2 SID matches across 16,765 paths:
  all 16,761 paths in the declared Final2 owned tree, plus the artifact parent
  and retained D-084 final/smoke3/final3 root checks. The pinned launcher confines
  Final2 ACL mutations to that owned tree; no original paths are modified.
- None of the 802 historical Final2 identities remains alive. PID reuse is
  distinguished by creation time. Inaccessible PIDs are independently resolved
  through CIM creation times/absence, and no live stage executable/command match
  remains.
- The replacement destination did not exist.
- Receipt and detached hash binding were written/flushed before the launch gate.
  The wrapper rechecks the exact receipt hash and destination absence, then
  invokes the original repository broker.

The receipt is 83,499 bytes, SHA-256
`ff5fa7389e2ca2aa5c62b6a376730b62b5cb7911566d022d342ee84932035f7e`.
The detached binding is SHA-256
`088835a1e4a983dc9d60fdb1e8b17176b40cea82c2b92c229026bc315ce8c8f5`.
Committed copies preserve the exact external receipt/binding bytes.

| Event | UTC Windows FILETIME, 100ns |
|---|---:|
| Receipt hash finalized | 134357199837414908 |
| Detached pin file persisted | 134357199837415555 |
| Broker preflight created | 134357200175328396 |
| Controller process 1 created | 134357200178651386 |

Receipt hash finalization was 2026-10-06T07:26:23.741479+07:00.
Process 1 was created at 07:26:57.8651386+07:00.
Thus hash finalization precedes process 1 by **34.1236478 seconds**, and the
persisted pin precedes it by **34.1235831 seconds**. The temporal receipt checks
the strict order `hash finalized < pin persisted < preflight < process 1`.

No separate or Final2 cleanup ran during this certifying run. The unchanged
D-084 per-process revocations and normal final profile close remained active.

### Preserved prelaunch evidence-query failure

The first read-only audit stopped at OpenProcess ACCESS_DENIED on a historical
PID. It wrote `a5-s60-d087-clean-start.json` and launched zero controllers.
Its earlier profile/ACL/pin checks passed; no stale isolation state requiring
cleanup was found. The fresh complete audit repeated every check from the start,
resolving inaccessible PIDs through CIM creation time/absence. Its passing
receipt is `a5-s60-d087-clean-start-02.json`. Both scripts and the failed receipt
remain external and hash-pinned. No cleanup was performed, and this was not a
partial controller run or a second scientific run.

## Completed unchanged harness and verification

The original D-084 broker completed exit 0:

- 336 dev streams, five fresh repetitions, Code and Fly: **3,360 processes**.
- 3,360 unique (PID, creation time) identities; 1,680 per controller.
- 672 launches per repetition; 1,680 pair records.
- 688,128 quality rows counted once; 3,440,640 quality rows verified.
- 3,440,640 discarded warm-up rows.
- 688,128 frozen numeric rows reconstructed.
- 240 F11 regular/jitter comparisons.
- 142,797 native ACCESS_DENIED probes, separate from 123,015 scheduler denials.
- 20,220 SILENCE numeric updates, zero SILENCE requests.
- 240 literal UNKNOWN events and 169,370 tainted suffix no-update rows.
- Zero numeric violations; all six accepted Code/Fly score/state/quality hashes exact.
- Fresh CPython 3.14.4 full conformance: **54 run, 54 passed, zero failures/errors/skips**.

The existing full offline verifier returns PASS. Its committed receipt is
316,789 bytes, SHA-256
`5c239d559d49c80d8fa722e604965d76f2f3e7610b69638cd70677a8e21ad4b2`.
No smoke/prefix verification substitutes for the full result.

The complete D-087 execution-source-freeze.json is **byte-identical** to D-084.
Protocol V1 remains SHA-256
`797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.
Code config21/tuple/theta and Fly .05/.01/KC OFF/theta remain frozen.

## Resources and interpretation

Raw per-run medians over five repetitions:

| Controller | Full wall median range, ms | Maximum absolute peak RSS, bytes | Maximum incremental peak RSS, bytes | Persistent / working numeric bytes |
|---|---:|---:|---:|---:|
| Code | 112.6288–275.0982 | 31,993,856 | 6,811,648 | 960 / 1,280 |
| Fly | 46.2899–116.0758 | 32,022,528 | 7,008,256 | 192 / 704 |

RSS maxima use every process. Incremental RSS is below 128 MiB throughout;
persistent/working numeric storage remains below 4,096/65,536 bytes.
Aggregate RSS includes common runtime/parser/guard/logger and does not isolate
numeric-component RSS. Structural bytes are not subtracted from RSS.

Frozen `process_time_ns` is unchanged. Fine CPU timing/cost remains
**INCONCLUSIVE**, with qualified cost advantage null. Raw dev full-wall values
are operational descriptions; no comparative winner or speed/cost advantage
is inferred.

## Commands and retained artifacts

Explicit runtime:
`C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe`.

External artifacts root:
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts`.

Raw replacement stage: `a5-s60-d087-corrective`.

Execution used the pinned one-shot `d087-run.py` wrapper to invoke unchanged
`scripts/a5_s60/a5_s60_benchmark.py NEW_EXTERNAL_STAGE`. After broker exit 0,
`d087-verify-and-test.py` ran unchanged
`scripts/a5_s60/a5_s60_benchmark_verify.py NEW_EXTERNAL_STAGE NEW_VERIFICATION_FILE`,
then the standard unittest discover/runner for `tests/a5_v1`, equivalent to
`-m unittest discover -s tests/a5_v1 -v`.

`d087-seal.py` invokes the original D-084 sealer, then records D-087 identity,
clean-start ordering and replacement metadata without changing the sealer.
Its source reuse attestation is root bookkeeping, explicitly **not independent
exit approval**. Receipts, helpers, broker/verifier/conformance logs, raw stages,
source snapshots, runtime catalog and artifact pins are retained externally.
PowerShell redirected broker/post/seal logs are UTF-16; verification/conformance
logs and JSON receipts are UTF-8.

D-084 Final3 remains rejected certifying evidence under D-085; historical partial
and mechanics stages are retained unchanged. D-087 does not rewrite that history.

## Evidence and handoff

- [Checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/checkpoint.json)
- [Clean-start receipt](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start.json)
- [Detached pin](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start.pin.json)
- [Temporal ordering](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/clean-start-ordering.json)
- [Full verifier](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/independent-verification.json)
- [Conformance](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/conformance.json)
- [Source reuse attestation](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/source-risk-review.json)
- [External artifact pins](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/external-artifact-pins.json)
- [Unchanged execution freeze](../experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/execution-source-freeze.json)

Next: fresh Rex/GPT independently review the containing D-087 commit and answer
D-086's three questions: chronology closure, unchanged full harness/verifier/
conformance acceptance, and frozen/locked-boundary integrity. Only that passing
review may open S70. Codex stops at S60 after coherent commit/push; the containing
commit is this checkpoint's identity, avoiding a self-referential commit hash.
No winner exists. Apply the later frozen stop rule without post-locked retuning.

## Completion packaging checks

Packaging audit passes: immutable scientific pins match, ten committed evidence
pins reconstruct, execution/runtime freeze is identical to D-084, 22 new local
links resolve, and DECISIONS is append-only. Staged audit restricts the change
to 15 files: lifecycle documentation, this journal and the new D-087 evidence
manifest. All staged manifest Git blobs preserve the exact receipt bytes;
no frozen scientific or execution source is changed. Whitespace checks pass.
Serena file creation/reading worked; its replacement tool lacked a language
server, so RDC applied the remaining documentation edits.

External a5-s60-d087-packaging-audit.json and a5-s60-d087-staged-audit.json retain
those checks. Commit/push and clean main/origin/live-remote equality are recorded
in a5-s60-d087-git-closeout.json rather than embedding the containing commit hash.
