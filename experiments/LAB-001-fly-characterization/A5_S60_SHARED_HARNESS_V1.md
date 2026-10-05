# A5 S60 shared harness

This is the dev-only conformance and measurement harness for the unchanged frozen
A5 Protocol V1. Canonical S60 does not authorize locked controller execution.
The D-077 Code tuple/theta and D-079 Fly constants/theta are immutable. This
harness has no threshold pool, selection step or controller repair.

## Execution boundary

`scripts/a5_s60/a5_s60_benchmark.py` accepts a **new external stage**. It verifies
the frozen D-077/D-079 trust roots and original source/config/protocol pins, the
D-074 registry and stored dev wire files, and the complete D-079 runtime catalog.
It saves executed source snapshots and rechecks live sources/runtime before every
child launch. The original dataset, repository and runtime ACLs are unchanged.
Before the first launch, it pins the current host CPU model, architecture,
OS compatibility string and native Windows version, Python version, timer
implementation and selected affinity mask. It rechecks that attestation before
every launch. Each child records the native Windows version before warm-up;
verification matches it to the host pin. `RtlGetVersion` supplies the native
OS identity because AppContainer compatibility strings may report another build.

The host creates both process input stages before either paired execution. It
compares actual whole-stream bytes, all 1,024 per-tick bytes and stored hashes.
Each child receives only opaque `input.jsonl` and prescribed dev F01/run0
`warmup.jsonl`. Family/run/split/member, ordering, labels, raw/evaluator/ledger,
calibration outputs and prior process logs remain inaccessible. The host-only
preflight, pair map and launch map are themselves native denial probes.

The pinned launcher creates fresh zero-capability AppContainer processes with
no inherited handles, one-process kill-on-close jobs and one-core affinity. Native
probes must return ACCESS_DENIED=5 for every forbidden open/list operation,
including the paired sibling and previous process stage. The host retains the
raw proof outside the child's readable tree, revokes bootstrap metadata and
releases the child. The child proves that metadata and host proof reads, and
release-channel writes, are denied before importing numeric adapters.

The broker serializes workers. It revokes each prior stage before the next
launch; a revocation error stops execution. Cleanup attempts every owned revoke
and profile deletion even when an earlier cleanup fails. A stalled child aborts
the entire stage; no timeout skips an update or produces a completed valid run.

## Shared causal path

`src/labflybain/a5_v1/benchmark.py` provides one strict decoder, integer-to-binary64
conversion, reliability guard and causal scheduler for both controllers. The
numeric adapters consume only the same `s`, kind and frozen threshold. The
original frozen `code.py`, `fly.py` and `payload.py` are unchanged; independent
verification compares every resulting state/score/request to those originals.

The guard advances every scheduled tick. OBS, including degenerate OBS, and
SILENCE perform one update. First UNKNOWN taints the complete scheduled suffix:
ABSTAIN, no further numeric call, no zero imputation or recovery, no mid-run reset.
Reset occurs only at the predefined independent run boundary.

Each controller has the same separate four-grants-per-fixed-64-tick-window
scheduler. It grants the first four requests in time order, at most one per tick,
and drops later requests. No queue, carryover, future ranking or label priority
exists. Scheduler output never enters a numeric update.

Deterministic quality rows include score, intrinsic before/after state, request,
explicit denial, grant/delivery and guard. Fly also records w_before/w_after/x/r;
Code records its five state vectors. Quality rows contain no run identity or
timing. `replay.json` and decompressed `quality.jsonl.gz` have deterministic hashes;
raw clock/resource evidence is separately retained in `timing.json`.

## Section 8 wiring

Each stored dev run/controller is replayed in **five fresh processes**. Each child
first executes the complete discarded dev F01/run0 warm-up, then constructs fresh
numeric state, decoder, guard and scheduler. Initial-state hashes prove reset.

The host exercises the literal repetition-0 ordering recipe using the frozen
`A5-PCV1/locked/{family}/{run}/order/0` SHA draw, 0=Fly first, 1=Code first.
Repetitions 1..4 alternate that order. The locked namespace here is public ordering
metadata; all executed inputs remain dev. No ordering identity reaches a child.

`process_time_ns` brackets only `update_numeric` and request computation. Decoder,
guard, numeric safety checks, diagnostic reconstruction, scheduler and logging
are excluded. Guard CPU is recorded separately for every tick. Initialization
CPU/wall is separate and CPU is also amortized over 1,024 ticks. Full-run CPU and
full wall include initialization, input decoding, diagnostics, scheduler and
quality logging. Numeric cost uses known, untainted ticks, including SILENCE;
full-run cost uses all 1,024 ticks. Five-repetition medians and raw values remain
separate from scientific interpretation.

Windows GetProcessTimes accounting was independently diagnosed at 15.625ms in
D-081/D-082. Raw zero or coarse readings are preserved. Fine per-tick ceilings,
numeric cost and comparative cost interpretation remain **INCONCLUSIVE**;
qualified values are null. No QPC/thread/cycle numerator, batching or changed
amortization is introduced. Full wall time remains separate operational evidence.

Same-method idle, absolute and peak RSS are measured using GetProcessMemoryInfo.
Incremental peak is conservatively absolute peak minus idle current RSS; both
idle current and peak values remain available. Structural numeric state/working
storage are reported separately from measured process RSS, which includes the
common parser/logger/guard and runtime overhead. RSS does not isolate those
common components, and structural bytes are not subtracted from RSS. The actual
incremental ceiling is checked for every process, without relying on a median.

## Reproduction and independent exit review

From the repository root, with explicit pinned CPython 3.14.4:

```powershell
$env:PYTHONPATH = "src"
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m unittest discover -s tests/a5_v1 -v
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" scripts/a5_s60/a5_s60_benchmark.py "NEW_EXTERNAL_STAGE"
& "C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe" scripts/a5_s60/a5_s60_benchmark_verify.py "NEW_EXTERNAL_STAGE" "NEW_VERIFICATION_FILE"
```

`--limit` and verifier `--smoke` are explicitly partial smoke paths. They cannot
certify full S60 coverage or accepted full-cohort hashes. Full verification
requires the complete 336 stored dev streams, both controllers and five fresh
repetitions, including all 24 F11 regular/jitter pairs.

The independent offline verifier derives identities from the canonical D-074
registry, replays the frozen controllers, reconstructs every scheduler decision,
checks exact isolation coverage and fresh process identities, and reconstructs
raw timing/resource calculations. It projects deterministic rows to the accepted
D-077/D-079 legacy format and requires exact score/state/full-quality hashes.
Frozen numerics and scheduler decisions are reconstructed for repetition 0 of
each entry/controller/input identity: 688,128 rows in the full collection.
Every repetition independently validates its input and warm-up pins, parses all
1,024 quality rows and checks its own decompressed quality hash and replay summary.
Repetitions 1–4 require exact quality-byte equivalence to the fully reconstructed
repetition 0. This verifies 3,440,640 quality rows while every process retains its
own timing, resource, native identity and isolation checks. The cache binds entry,
controller and canonical input SHA-256 and is populated only after successful replay.
Repeated quality counts once; timing repetitions are not independent quality
samples. It neither builds threshold pools nor reads labels/locked inputs.

The evidence checkpoint must pass a new **Rex/GPT independent S60 exit review**
before a canonical S70 transition. This dev broker does not execute locked mode.
Any later S70 driver must preserve this reviewed common worker and input/resource
contract, apply the state gate explicitly, and retain the same five-process
ordering methodology. There is no Code-vs-Fly winner from S60 conformance.
