# D-181 — Protocol V2 locked A/B execution and analysis-input seal

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Run plan: D179
Generation seals: D180
Execution: frozen condition A Code9/Fly1 only

## Verdict

**PASS — both V2 locked controller executions completed exactly once and all
S70 output/analysis-input hashes are sealed. Secrets remain unrevealed.**

Batch A and batch B each executed 448 episodes with frozen Code9/Fly1 under the
D179 one-pass plan. Raw action/resource traces remain evaluator-only outside Git.

Public run seals:
- A raw output bytes: 1,266,519
- A raw output SHA-256:
  `e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b`
- B raw output bytes: 1,266,735
- B raw output SHA-256:
  `a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f`

Analysis-input manifest SHA-256:
`de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2`

## Resource gates

Batch A:
- max Code child CPU = 0.078125 s
- max Fly child CPU = 0.078125 s
- max Code RSS = 11,051,008 bytes
- max Fly RSS = 11,005,952 bytes

Batch B:
- max Code child CPU = 0.078125 s
- max Fly child CPU = 0.062500 s
- max Code RSS = 11,014,144 bytes
- max Fly RSS = 11,055,104 bytes

All values pass Protocol V2 hard ceilings:
- child process CPU <= 600.0 s/episode
- peak RSS <= 67,108,864 bytes

CPU-qualified episodes are 0/448 for both policies in both batches, so
comparative CPU remains **UNQUALIFIED** and D181 makes no speed advantage claim.

## Independent execution-seal verification

A stdlib-only verifier checks:
- D179 pair, one-pass and 600 s/64 MiB rules;
- D180 contestant-visible tape hashes and episode manifests;
- all 448 run ordinals in each batch;
- exact alternating lane assignment;
- action-trace byte shape and action SHA-256;
- input/consumed SHA parity;
- AppContainer identity, one-core affinity, zero exit code;
- child CPU/RSS hard gates;
- end-to-end CPU arithmetic and wall ordering;
- public run-seal resource summaries;
- analysis-input manifest bytes/hash;
- absence of locked scoring/winner fields in raw run outputs;
- no secret-reveal artifact.

Verifier verdict: **PASS, errors=[]**.
The verifier reads no evaluator truth content and computes no locked quality
metric.

## B pre-controller invocation record

Before the real B scientific run, one CLI invocation failed during Python import
because `PYTHONPATH=src` caused script/library module-name shadowing.

That event is preserved separately. It occurred before `verify_plan()`, before
any controller process, and before any raw output/seal/failure artifact existed.
It therefore did **not** consume D179's B scientific one-pass authority.

The corrected CLI environment passed import preflight, after which the one and
only B controller execution completed successfully. No B controller rerun
occurred.

## Custody / analysis boundary

- D180 locked observations/truth remain evaluator-only outside Git.
- D181 raw action/resource traces remain evaluator-only outside Git.
- generation hashes are sealed;
- run-output hashes are sealed;
- analysis-input hash is sealed;
- seed/salt/derived PRNG masters remain unrevealed;
- no S80 inference, recall, route, continuation, dominance or winner metric has
  been computed.

## Exact next

Commit/push D181. Then perform a fresh independent D182 review from the committed
checkpoint. Only after D182 accepts the sealed execution may the V2 seed/salt
reveal occur for reproducibility. S80 remains closed until a later explicit
transition.

Evidence:
- `manifests/d181-v2-locked-execution/run-A-seal.json`
- `manifests/d181-v2-locked-execution/run-B-seal.json`
- `manifests/d181-v2-locked-execution/analysis-input-seal.json`
- `manifests/d181-v2-locked-execution/execution-verification.json`
- `manifests/d181-v2-locked-execution/verify_execution_seals.py`
- `manifests/d181-v2-locked-execution/run-B-preflight-import-failure.json`
