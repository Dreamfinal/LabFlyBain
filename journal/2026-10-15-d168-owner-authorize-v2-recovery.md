# D-168 — Owner authorizes LAB-002 versioned recovery V2

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING, invalid/incomplete under Protocol V1

## Owner decision

The owner explicitly authorizes a versioned V2 recovery with a 10-minute hard
CPU ceiling, while preserving V1/D166/D167 in full and requiring new rules to
be frozen before the next locked run.

## Historical V1 remains immutable

D166 remains the valid historical outcome of the V1 execution attempt:
- Code9 observed process CPU = 0.109375 s;
- V1 hard ceiling = 0.100000 s;
- V1 disposition = INVALID;
- D164 one-pass authority is consumed;
- no same-plan retry.

D168 does not rewrite or reinterpret D166.

## Authorized V2 design boundary

Target protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2.

Authorized change:
- hard child process-CPU validity ceiling = **600.0 seconds per episode**.

Preserved:
- frozen condition A Code9/Fly1;
- condition B = NOT_MATCHED;
- no retuning, reselection, rematching or hybrid;
- RSS hard ceiling = 64 MiB;
- causal input/isolation/one-core rules;
- CPU measurement/qualification/reporting semantics;
- statistical inference/continuation gates;
- one-pass/no-manual-rerun discipline.

V2 must use fresh independent commitments and fresh locked batches. V1 locked
A/B and V1 secrets are not reused, because V1 authority is consumed and batch A
has already been entered by the failed V1 controller attempt.

## Transition-only boundary

D168 creates no V2 protocol freeze, source, secret, commitment, locked data or
controller run.

Exact next: freeze and independently review Protocol V2 before any V2 locked
secret/batch/run.
