# D-160 — Full DEVELOPMENT shared-harness readiness run

Date: 2026-10-15 (Asia/Bangkok)
State: S60 / BENCHMARK_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Run plan: D159
Execution commit: `a6a9229c65eca7e02aca7805473bea7a6814fe67`
Implementation commit: `3f24f28`

## Verdict

**S60 EXIT CANDIDATE — full DEV shared-harness readiness run passed.**

The single D159-authorized run completed all 448 DEVELOPMENT tapes using frozen
condition A only: Code config 9 and Fly config 1.

Execution:
- 448 DEV tapes;
- 896 fresh AppContainer children;
- one pass only;
- Code/Fly lane balance 224/224 each;
- no manual rerun;
- no hybrid;
- no evaluator truth input to the replay harness;
- no locked data.

## Input/action parity

Independent D160 verification confirms for all 448 episodes:
- canonical contestant tape hash matches DEV manifest;
- Code and Fly receive the same tape SHA;
- each child consumed SHA equals input SHA;
- Code9 action hash matches frozen D150 Code9 action hash;
- Fly1 action hash matches frozen D155 Fly1 action hash;
- one-core AppContainer identity passes;
- hard CPU/RSS ceilings pass.

Verifier errors: **[]**.

## Measurement readiness

Frozen measurement contract was exercised exactly:
- encoder CPU via `time.process_time_ns`;
- encoder wall via `time.perf_counter_ns`;
- child CPU via GetProcessTimes launch-through-exit;
- child wall via monotonic launch-through-exit;
- end-to-end CPU = encoder CPU + child CPU;
- end-to-end wall = encoder start through child completion;
- peak RSS = whole-child peak working set.

Observed maxima:
- encoder CPU: 0.015625 s;
- encoder wall: 0.0108786 s;
- Code child CPU: 0.078125 s;
- Fly child CPU: 0.078125 s;
- Code end-to-end CPU: 0.09375 s;
- Fly end-to-end CPU: 0.09375 s;
- Code child wall: 0.1826403999948525 s;
- Fly child wall: 0.16362189999927068 s;
- Code end-to-end wall: 0.1953593 s;
- Fly end-to-end wall: 0.1770027 s;
- Code peak RSS: 11,010,048 bytes;
- Fly peak RSS: 11,014,144 bytes.

Hard child CPU ceiling 0.100 s: PASS.
Hard child RSS ceiling 64 MiB: PASS.

## CPU qualification

Both policies have:
- CPU-qualified episodes: 0 / 448.

Therefore comparative CPU timing is **UNQUALIFIED** under the frozen timer-step
rule. D160 makes no CPU speed advantage claim. This is not a hard-ceiling
failure and does not invalidate shared-harness readiness.

## Reproducibility

Result artifact:
- bytes: 1,113,401
- SHA-256:
  `70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab`
- deterministic harness SHA-256:
  `1456a8b20910028417cf481e34ddfe34b7240b61861d176f5cf6293d203ecd58`

The stdlib-only verifier independently recomputes:
- all 448 DEV tape hashes from contestant bytes;
- all 448 frozen Code9/Fly1 action-hash matches;
- lane assignment/balance;
- per-run input/consumed parity;
- resource and isolation gates;
- summary maxima and CPU qualification;
- all five DEV artifact pins;
- run-log 32..448 sequence;
- deterministic harness hash.

Audit verdict: **PASS, errors=[]**.

## Scope

Frozen Code/Fly were not retuned or changed.
No hybrid exists.
No locked seed/salt/batch/tape/outcome was generated or inspected.
No S70 execution or Code-vs-Fly winner claim occurred.

## Disposition

D160 is **S60 EXIT CANDIDATE**.

Exact next: fresh independent S60 exit review of D160 evidence. If accepted,
request a separate owner decision before S60 -> S70 / RUNNING. S70 locked
execution remains CLOSED.

Evidence:
- `manifests/d160-s60-dev-readiness/shared-dev-readiness.json`
- `manifests/d160-s60-dev-readiness/result-audit.json`
- `manifests/d160-s60-dev-readiness/verify_result.py`
- `manifests/d160-s60-dev-readiness/run-stdout.json`
- `manifests/d160-s60-dev-readiness/run-stderr.log`
