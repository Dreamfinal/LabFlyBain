# A5 Code S40 execution and review guide

This guide implements the unchanged D-073 frozen A5 Protocol V1 sections 1, 2,
4, 6, 7 and 8. Repository state and the D-077 checkpoint, once committed, govern
the lifecycle. This is Code-only work; Fly and locked controller execution are
outside this checkpoint.

## Implementation boundary

`src/labflybain/a5_v1/code.py` accepts the shared decoded wire event and one of
the 32 declared parameter tuples. Its only adaptive numeric memory is five
24-element binary64 arrays, 960 bytes. New arrays use the complete old state.
Channel sums run left-to-right. Every expression uses separate Python binary64
operations and `math.sqrt`; no FMA, clipping, episode/history cache, label, family,
seed or run-ID branch exists. Requests cannot change any numeric update.
UNKNOWN permanently quarantines the scheduled suffix; SILENCE updates with zero
input and never requests. Only constructing a new independent run resets state.

`tests/a5_v1/test_code.py` compares all state/score bits against a separately
written, 180-digit Decimal, per-operation rounding oracle for all 32 tuples.
It also checks guard/reset, threshold independence/equality, a two-sided change,
128 order-statistic positions, qualification/tie order and an independent full
causal scheduler. The runtime preflight checks ties-to-even, separate operations
and 1,005 sqrt results against exact rational midpoint squares.

## Hard process/filesystem boundary

The host broker copies only the exact D-074 dev payload bytes from both verified
builds and the exact D-076 dev-label path/hash into a NEW external staging area.
It verifies frozen protocol Git commit/blob/SHA, D-074 descriptor/source/runtime
pins, both dataset metadata seals, D-076 validator/report pins, each dev stream
from both builds and the dev-label bytes before staging. It opens no locked
stream/raw/ledger/label contents.

Historical D-074 whole-catalog validation must use its immutable revision
`f5ddd8936dbe550b21119dd9658067ca530aec5c`, with the recorded CPython runtime.
Its frozen `implementation_pins()` catalogs every flat `.py`/`.json` file and
compares that complete map with the sealed S20 manifest. S40 legitimately adds
`code.py` and `code-grid.json`, so invoking the historical whole-map checker from
the evolved S40 tree would reject those additions as catalog drift. Every
original D-074 file remains byte-identical; the S40 broker verifies exactly that
original pinned file set and both sealed metadata chains. Do not update D-074
manifests, weaken its checker, or regenerate its metadata from S40 to hide this
edition boundary. Rex/GPT may check the historical validator using the immutable
D-074 checkout; this session does not reopen locked data for such a rerun.

Each child runs in a fresh Windows AppContainer with zero capabilities and no
inherited handles. ACL grants apply only to this new stage, never the repository,
original data or owner runtime. A job restricts active processes to one and kills
the child on broker failure/exit. The process starts suspended, is attached to the
job and pinned to one CPU before resuming. Python runs `-I -S -B` using a pinned
copy of CPython 3.14.4, with no site-packages or inherited project/secret environment.
The broker deletes the ephemeral container profile after each process finishes.

The scorer may read only copied runtime, scorer source and anonymously numbered
dev payload files; it cannot read dev labels, family/run mapping or evaluator
inputs. The evaluator may read copied runtime, evaluation source, original pinned
dev labels, dev-only mapping and transferred dev scores; it cannot read scorer
inputs. Both may write only their own output directory and their private OS
container storage. They retain normal OS libraries needed to execute Python.

Before substantive work, the exact child checks its AppContainer token and tries
native `CreateFileW` and directory enumeration against both builds' locked trees,
raw/ledger files, original dev evaluator trees, D-076 locked/full label overlays,
original dev-label file, repository state and the other role's input directory.
All forbidden accesses must return native `ERROR_ACCESS_DENIED` (5); no contents
are consumed even if a probe unexpectedly opens a file. Positive controls require
readable but unwritable staged input. Every actual scoring/selection/replay
process repeats this probe before work; failure aborts before calibration.

AppContainer isolation is a Windows kernel access-control boundary, supplemented
by the actual negative probes, not a Python accessor claim. It is not a proof
against vulnerabilities in the operating system. Relevant Microsoft API basis:
[AppContainer isolation](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation),
[CreateAppContainerProfile](https://learn.microsoft.com/en-us/windows/win32/api/userenv/nf-userenv-createappcontainerprofile),
[process attributes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute).

## One dev cycle and frozen evidence

The original cycle output must never be overwritten, resumed or replaced after
feedback. `a5_s40_score.py calibrate` creates an exclusive cycle marker, runs the
predeclared grid without thresholds affecting state and emits all score sequences,
per-run/all-run intrinsic-state hashes, numeric checks and separate timing/resource
diagnostics. The sorted order-statistic pool includes all known nonquarantined
OBS ticks of all 336 dev streams; SILENCE and quarantined scores are excluded.
F11 twins and F13 remain present in this pool, but their quality weights remain
zero in R/L/Q as frozen. Controller scoring uses one stream at a time; evaluator
history retained for analysis never enters the controller.

The required host gate `scripts/a5_s40_handoff.py` validates all 336 unique stream
identities, exact input-manifest/mapping bytes against the preflight and D-074
registry, every score row/kind/UNKNOWN suffix, all 32 grid members and all measured
CPU/RSS/storage ceilings before transfer. The handoff and post-freeze verification
sources are independently pinned to SHA-256 and Git blobs before invocation in
`acceptance-source-freeze.json`; these pins enter the handoff seal and checkpoint.
The trusted host invocation rechecks these pins before importing either gate.
Failed or incomplete data cannot enter the accepted selection path. A stalled
process remains incomplete: there is no invented wall-time edition parameter.

The host transfers only the resulting score files and manifest to the evaluator's
read-only input tree after this gate passes. Direct evaluator launch without this
handoff seal is outside the supported S40 acceptance procedure.
`a5_s40_select.py` creates its own exclusive selection marker,
evaluates exactly the declared candidates, retains every threshold/family count
and computes R/L/Q/J. Delivery predicates are equivalent to a full scheduler:
a requested tick is granted exactly when fewer than four earlier requests occur
in its fixed 64-tick window. No queue/carryover or state feedback exists.
The qualification pool and all tie breakers are applied globally over all 32
configurations. An empty feasible pool selects maximum J under the same tie order
and explicitly marks `CALIBRATION_UNQUALIFIED`.

Once selected, two fresh-process replays of that exact tuple/threshold verify the
frozen baseline. Replays do not rebuild candidates or select again. They retain
hexadecimal before/after states, scores, guard, requests and delivery records in
compressed deterministic-quality logs; CPU/wall fields remain separate.
`scripts/a5_s40_verify.py` independently reconstructs the full selected causal
scheduler and objective, checks recorded selection/tie order, all 24 jitter pairs,
SILENCE/UNKNOWN compliance and score/state/full-quality replay equality.

## Reproduction without a second tuning cycle

Use the explicit interpreter:
`C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe`.
Run `-m unittest discover -s tests/a5_v1 -v` from the canonical repository.
Read the D-077 checkpoint and verify every source/config/runtime/input/evidence pin
before any reuse. Preserve D-074/D-076 and the original cycle.

To reproduce the selected baseline on this host, use the original sealed stage:

```powershell
& $referencePython scripts/a5_s40_checkpoint.py replay $stage replay <frozen-config-index> <frozen-threshold-hex> <NEW-replay-suffix>
```

The suffix must be new: output creation is exclusive. The broker verifies staged
runtime, frozen source, original broker/test/config and dev-payload pins before
launching; the same AppContainer probe runs again. Compare score/state/quality
hashes with D-077. Do not invoke `score ... calibrate` or `select` again. A new
baseline/tuning cycle requires a documented V2 protocol path, not a replay label.

S40 timings are local diagnostics, not S70 five-repetition measurements or a
Code/Fly speed result. Windows process CPU accounting is quantized; tiny observed
per-tick values do not establish a speed advantage. Locked safety/evidence/resource
gates still belong to the sequential frozen benchmark.
