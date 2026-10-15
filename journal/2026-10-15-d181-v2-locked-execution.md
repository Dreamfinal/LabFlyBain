# D-181 — V2 locked execution and sealing

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Plan: D179
Generation: D180

Batch A completed once:
- raw output SHA e1c0f73e...6b21b
- max Code/Fly child CPU 0.078125 / 0.078125 s
- hard gates PASS.

A later attempt to launch B with an unnecessary PYTHONPATH override failed at
module import before verify_plan/controller startup. The pre-controller event is
preserved and did not consume scientific B authority.

Batch B then completed once under the correct frozen CLI environment:
- raw output SHA a60c70a2...ff94f
- max Code/Fly child CPU 0.078125 / 0.0625 s
- hard gates PASS.

Independent execution-seal verifier checks all 448 ordinals/tape hashes per
batch, raw action hashes, lane/input parity, isolation/resource gates and
analysis-input sealing. PASS/errors=[].

Analysis-input manifest SHA:
de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2

No evaluator truth was used by the verifier and no locked quality/inference
metric was computed. Secrets remain unrevealed.

Exact next: commit/push D181, then independent D182 execution-seal review before
secret reveal.
