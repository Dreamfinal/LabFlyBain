# D-169 — Protocol V2 recovery freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING

D169 freezes LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2 before any V2 locked secret
or batch exists.

Single validity change:
- child process-CPU hard ceiling: 0.100 s (V1) -> 600.0 s (V2).

All frozen Code/Fly, generator, isolation shape, RSS, measurement,
CPU-qualification, inference, continuation and one-pass rules remain unchanged.

V2 uses fresh independent locked identities/secrets/batches and does not reuse or
reveal V1 D164/D165 custody.

Boundary at D169:
- V2 source implemented = false;
- V2 secrets generated = false;
- commitments published = false;
- locked batches generated = false;
- locked execution started = false;
- S80 open = false.

Exact next: independent D170 V2 freeze review.
