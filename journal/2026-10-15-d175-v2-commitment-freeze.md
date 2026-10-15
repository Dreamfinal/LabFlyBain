# D-175 — V2 commitment-only freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

After D174 accepted the V2 implementation, two fresh independent 32-byte V2
seed masters and two fresh independent 32-byte salts were generated with CSPRNG
under evaluator-only external custody.

Published commitments:
- A 2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007
- B 07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95

Second-pass library verification returned A_match=true and B_match=true.
Secret bytes and PRNG masters were not emitted. ACLs are restricted to local
owner + SYSTEM.

The exact V2 one-pass plan pins implementation/frozen artifacts, fresh V2 batch
IDs/domains, Code9/Fly1, 600 s CPU, 64 MiB RSS, no-rerun, sealing and no-S80
boundaries. `verify_plan()` PASS.

No V2 locked batch or controller run exists.

Exact next: commit/push D175, then generate V2 A/B exactly once and seal
generation hashes before execution.
