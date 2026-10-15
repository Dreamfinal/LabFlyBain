# D-173 — V2 recovery implementation/conformance

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

Implementation source committed at `bd8e607`.

Clean conformance:
- 5/5 V2 tests PASS;
- full 448 DEV tapes / 896 fresh children PASS;
- frozen Code9 and Fly1 action hashes match every episode;
- input/consumed parity PASS;
- CPU limit scopes 0.1 -> 600 -> 0.1;
- max CPU Code 0.078125 s, Fly 0.0625 s;
- max RSS ~11 MiB;
- D150/D155/D160 verifiers PASS.

No V1 frozen source changed. No V2 secret/commitment/batch/run exists.

Exact next: independent D174 implementation review before V2 locked custody.
