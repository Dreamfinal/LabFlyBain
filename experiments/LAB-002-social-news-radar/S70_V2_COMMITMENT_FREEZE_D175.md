# D-175 — Protocol V2 fresh commitment freeze and one-pass locked plan

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Implementation commit: `bd8e607`
Implementation review commit: `0829176`

## Verdict

**V2 COMMITMENTS + ONE-PASS PLAN FROZEN — locked generation not started.**

After D174 accepted the V2 implementation, two new independent V2 seed masters
and two new independent exactly-32-byte salts were CSPRNG-generated under local
evaluator-only custody outside Git/shared workspace.

Secret bytes and derived masters were never emitted to the conversation or Git.

Published V2 commitments:
- LAB002-V2-LOCKED-A:
  `2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007`
- LAB002-V2-LOCKED-B:
  `07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95`

A second library-based read of external custody recomputed both commitments and
returned `A_match=true`, `B_match=true`.

ACL inheritance was removed and explicit access restricted to the local owner
account and SYSTEM.

## Frozen V2 plan

The D175 plan pins:
- Protocol V2 and D174 accepted implementation evidence;
- exact V2 implementation commit and Git-clean source blobs;
- frozen Code/Fly/S60/generator/V1 historical artifacts;
- frozen condition A Code9/Fly1; B=NOT_MATCHED;
- fresh V2 batch IDs A/B;
- V2 commitment/PRNG domains;
- 448 episodes per batch;
- one-pass-only / manual-rerun-prohibited execution;
- 600.0 s child CPU hard validity ceiling;
- 64 MiB peak RSS hard ceiling;
- 10 s tick watchdog as hang/safety watchdog only;
- unchanged timer qualification/reporting rules;
- generation seals before execution;
- raw run-output + analysis-input seals before reveal;
- no S80 inference in S70.

Plan JSON parses and `verify_plan()` returns PASS under pinned CPython 3.14.4.

Run-plan bytes = 10,421
Run-plan SHA-256 =
`343e1dbbcf14381b10d3f156499eafdda4a00fd8b8f4a646459864d04e076a96`

Commitments SHA-256 =
`471cb9d0dc56114c94232301f46f5cf027b11b375b6627eb83779f43d8481190`

## V1 separation

Historical V1 D166/D167 remains immutable. D164 authority remains consumed.
V1 locked batches and V1 secrets are not reused or revealed.

## Boundary

At D175:
- V2 secrets exist externally = YES;
- V2 commitments frozen = YES;
- V2 derived masters revealed = NO;
- V2 locked A/B generated = NO;
- V2 controller execution = NO;
- S80 analysis = NO.

**Exact next:** commit/push D175. Only after `origin/main` contains D175 may
fresh V2 locked A and B be generated exactly once from the precommitted secrets.
Generation hashes must be sealed before controller execution.
