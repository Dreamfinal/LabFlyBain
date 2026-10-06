# D-089 — Frozen S70 locked execution

Date: 2026-10-06, Asia/Bangkok. Startup commit:
`d25913ee8ab09eac2c28d3efc150ab6fca14ca14`.

Startup began with `AGENTS.md` and the mandatory repository sequence:
`current_state.md`, ROADMAP, STATE_MACHINE, LAB_CHARTER, DECISIONS,
HANDOFF_PROTOCOL, D-088/D-087/D-086 referenced evidence and frozen Protocol V1.
`git fetch origin` completed; the initially clean local main, origin/main and
live remote main all equalled the expected starting commit. Prelaunch source,
interpreter and complete runtime pins matched the accepted freeze before any
locked controller execution. The canonical external memory/workspace was
resolved with the TopTeam helper; no team-control files were created in the repo.

## Aborted S70 checkpoint; execution remains incomplete

S70 locked execution began in a new external stage after the passing clean-start
receipt was completed and hash-pinned. Expected shape: 832 locked primary streams
plus 64 F11 jitter twins, five fresh repetitions, two frozen controllers = 8,960
processes. No S80 analysis or winner claim is performed.

External stage:
`C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee\artifacts\a5-s70-d089-locked`.

The host binding is `d089-s70.py` in the external artifacts parent. It selects
the frozen locked registry entries from the existing S60 broker and changes
only state/split/count/provenance bindings. Worker, decoder, controller, scheduler,
measurement, native launcher, conformance, protocol and runtime files remain
byte-identical to the accepted D-087 sources. The original dev F01/run0 warmup,
locked-namespace ordering and all five repetitions are retained.

The structural verifier uses the same frozen per-row oracle and all isolation,
timing, repetition, F11 and guard checks. Acquired locked aggregate hashes replace
the inapplicable comparison to old dev aggregate hashes. The frozen worker's
literal `locked_controller_execution=false` is legacy metadata; host preflight
and launch map establish that S70 locked execution began. No completion receipt
exists. The exact prelaunch host-binding metadata's reference to `complete.json`
describes the expected completed-run provenance, which this aborted stage never
produced; see the pinned [provenance clarification](../experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/provenance-clarification.json).

Read-only TopTeam investigator review found no invalidating mechanical change
in the host binding. No optional scientific gate was added. The owner clarified
that native Codex filesystem/terminal/git capabilities are the preferred tooling;
Serena/RDC/Desktop are optional fallbacks. That changed no scientific scope.

## Actual failure boundary

The frozen broker completed **5,039 successful process records of the expected
8,960**, then aborted the entire stage with exit code 1. The next attempted
process was Fly, entry index 503, repetition 4, stage
`p-657925dde9fd4d8387f6a5bc4c559bc8`. The preceding Code process completed.
The failed child has no persisted launch record because the frozen broker writes
that record only after successful `wait_release()`.

The failed child's `out/error.txt` shows `a5_s50_probe.verify()` line 69 failing
to open `control/probe-release.json` with `PermissionError: [Errno 13]`.
Worker line 25 calls this verification before importing contestant adapters.
Its only output files are `probe-ready.json` and `error.txt`; no warmup, numeric,
timing, replay or quality result was produced by that failed child. The host had
already retained its native isolation proof. That proof is not completion of
the later bootstrap checks or scientific execution.

`complete.json` is absent. The post-run waiter recorded broker exit 1 and
stopped before invoking the full structural verifier or conformance suite.
Neither has a D-089 PASS receipt. The complete-run packaging and S80 transition
helpers were prepared but never executed. This partial stage is retained and
excluded from accepted completed-run evidence; no partial outputs are merged,
no failed run is dropped, and no resume/retry was performed.

## Bounded read-only failure review

The metadata release-read failure is mechanical execution availability, before
numeric execution. The root cause is unresolved. Post-abort ACLs on the failed
release file match a successful adjacent stage, with no deny ACE or read-only
attribute; the host can read it after abort. These observations cannot establish
the transient AppContainer permission or file-sharing state at the failed read.
Recurring event 10016 warnings occur during both success and failure and do not
distinguish the cause.

Read-only post-abort checks found no live D-089 broker or frozen worker process
and no matching LabFlyBain/D077 profile entries in the inspected registry/profile
locations. No isolation leak is evidenced. This does not certify all partial
scientific outputs: the full verifier did not run. No ACL/source/runtime changes
or controller execution occurred during the failure investigation, and no
quality/replay/timing/numeric outcomes were inspected by the investigator.

## Preservation and decision

Every raw stage file is retained externally and catalogued by relative path,
byte count and SHA-256: **76,229 files, 3,137,772,066 bytes**. The opaque external
catalog is 11,822,741 bytes, SHA-256
`3bd0b8ee3969df132f989a9432741a89a9f80579f1b1b188b756f85463af6cc5`.
Successful records are Code 2,520 and Fly 2,519; this is process accounting only.
The catalog and ancillary receipts are hash-pinned in
[external-artifact-pins.json](../experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/external-artifact-pins.json).
The committed [checkpoint](../experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/checkpoint.json)
preserves the prelaunch receipt/pin chronology, original frozen source manifest,
opaque label pins, exact host binding/diffs, broker exit, error traces and bounded
failure review. Original frozen sources/config/protocol and the stage runtime
still match their accepted pins. No outcome scoring or comparative analysis was
performed; raw `process_time_ns` remains unchanged.

The frozen `wait_release()` aborts on a nonzero child exit. The shared harness
requires whole-stage abort without skipped updates or a valid completed run.
Neither source nor guide defines automatic resume/restart. The owner's request
requires following frozen failure/restart semantics only. Therefore this session
does not invent retry behavior or launch a second stage.

Canonical state remains **S70 — RUNNING**, with status **aborted/incomplete**.
S70 locked execution began; S70 exit has not passed and S80 is not opened. No
winner or timing/cost advantage is claimed. D-087 remains accepted certifying S60
evidence; D-084 Final3 remains rejected historical mechanics evidence.

Exact next action: owner/Rex decides whether to authorize a fresh whole-stage
run under unchanged frozen sources. No mechanical repair is authorized here.
Any fresh run must preserve and exclude this partial stage, without resuming at
entry 503, concatenating partial output, tuning contestants or changing the
protocol, metrics, thresholds, runtime or timer. Complete raw evidence and the
existing verifier/conformance are still required before S80.
