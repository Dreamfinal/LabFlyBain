# D-157 — Owner accepts D156 and opens S60 / BENCHMARK_READY

Date: 2026-10-15 (Asia/Bangkok)
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
State before: S50 / FLY_READY
State after: S60 / BENCHMARK_READY

## Owner decision

D156 independently accepted the S50 exit gate and explicitly reserved the
transition for a separate owner decision. The owner now replied:

`ลุยต่อเลย`

This is explicit authority to accept D156 and transition the sole active
LAB-002 experiment from S50 / FLY_READY to S60 / BENCHMARK_READY.

## Fresh transition verification

Immediately before D157:
- committed D150 Code verifier PASS, errors=[];
- committed D155 Fly verifier PASS, errors=[];
- frozen Code winner remains config 17 and frontier [9,10,17];
- frozen Fly winner remains config 18;
- frozen A=MATCHED Fly1/Code9 and B=NOT_MATCHED remain unchanged;
- tracked tree is clean apart from preserved unrelated untracked paths;
- main == origin/main.

Code and Fly are immutable from S60 onward.

## S60 authority

S60 is DEVELOPMENT-only harness/conformance/measurement readiness.

Authorized:
- shared Code/Fly input-parity and causal-order proof;
- common runtime/interpreter/parser/guard/logging/isolation boundaries;
- fresh-child one-core AppContainer execution parity;
- hard CPU/RSS ceiling verification;
- wall/CPU/RSS measurement-order and timing-qualification checks;
- source/config/runtime/input/output/logging pin freeze needed before S70;
- DEV/mechanics-only dry-runs.

No LAB-002 hybrid is retained: no deterministic Code+Fly rule was frozen by
Protocol V1 or S40/S50 development evidence. S60 may not invent one.

## Still prohibited

- no Code/Fly recalibration, reselection or contestant source change;
- no new hybrid/post-hoc rescue;
- no locked seeds/salts/batches/tapes/outcomes;
- no S70 execution;
- no benchmark winner/superiority claim;
- no protocol/schema/seed/split/DEV-corpus change;
- no real social raw content, FlyWire or A5 work.

## Exact next

Run a separate S60 DEV-only shared-harness/conformance/measurement-readiness
work block. Return S60 EXIT CANDIDATE or BLOCK. Fresh independent S60 exit
review and a separate owner S60 -> S70 decision are required before any locked
execution.
