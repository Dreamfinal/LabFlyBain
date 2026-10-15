# D-169 — Freeze LAB-002 Synthetic Attention Protocol V2 recovery rules

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Status: FROZEN RECOVERY RULES

## Purpose

D169 converts the owner's D168 recovery authorization into a predeclared V2
protocol before any new locked secret, batch or run exists.

Historical V1 remains untouched. D166 remains INVALID under V1's 100 ms ceiling
and D164 execution authority remains consumed.

## The one scientific validity change

V2 child process-CPU hard validity ceiling:

**600.0 seconds per policy/configuration/episode.**

This is a safety ceiling, not a performance target.

Actual child CPU, encoder CPU, end-to-end CPU, wall time and RSS remain measured
and reported exactly as in the S60 contract. Comparative CPU claims remain
unqualified unless the frozen timer-step qualification rule is satisfied.

## Everything else stays frozen

V2 retains:
- condition A = Code9 / Fly1;
- condition B = NOT_MATCHED;
- frozen Code/Fly source and tuples;
- no retuning, reselection, rematching or hybrid;
- exact generator equations, draw addressing, schema and serialization;
- causal row release, private policy/quota state and 8-token quota;
- fresh one-core AppContainer child per policy/episode;
- 64 MiB peak RSS hard ceiling;
- existing CPU/wall/RSS measurement contract;
- existing CPU qualification rule;
- existing inference/continuation gates;
- hard resource breach => INVALID;
- one-pass-only/manual-rerun-prohibited discipline.

The existing 10 s per-tick watchdog remains a fail-closed hang/safety watchdog.
It is not a scientific latency budget or performance target.

## Fresh V2 locked custody

V1 locked A/B and V1 secrets are not reused or revealed.

V2 uses fresh identities:
- LAB002-V2-LOCKED-A
- LAB002-V2-LOCKED-B

Each receives a fresh independent >=32-byte seed and exactly-32-byte salt under
evaluator-only external custody.

V2 commitment domain:
`LabFlyBain/LAB-002/V2/locked-seed-commit/v1\0`

V2 PRNG-master domain:
`LabFlyBain/LAB-002/V2/prng-master/v1\0`

The generator mechanics after derivation remain the frozen V1/D120 mechanics.

Both commitments must be committed/pushed before any V2 batch generation.
No replacement, top-up, exclusion, seed search or outcome-based batch choice.

## V2 execution

After fresh generation seals are committed:
- run Code9/Fly1 exactly once on V2 A;
- run Code9/Fly1 exactly once on V2 B;
- retain raw action/resource traces;
- require input/consumed parity, AppContainer identity and one-core execution;
- enforce 600 s child CPU and 64 MiB RSS hard gates;
- seal run-output and analysis-input hashes before secret reveal;
- do no S80 inference in S70.

A 600 s hard breach remains INVALID and cannot be manually rerun.

## Boundary

D169 creates no V2 source implementation, secret, commitment, locked data or
controller run.

**Exact next:** fresh independent D170 review of the V2 freeze. No V2 locked
secret/batch/run before that review accepts the rules.
