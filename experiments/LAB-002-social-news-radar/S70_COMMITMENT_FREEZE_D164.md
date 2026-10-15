# D-164 — S70 locked seed commitment-only freeze

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `8749d51`
D163 evidence commit: `64f9027`

## Verdict

**COMMITMENT-ONLY FREEZE READY. No locked batch has been generated.**

Two independent real seed masters (32 bytes each) and two independent salts
(exactly 32 bytes each) were generated with the local CSPRNG under evaluator-only
custody outside the repository/shared workspace. ACL inheritance was removed and
custody was restricted to the local user and SYSTEM.

Secret bytes and derived PRNG masters were never printed into the chat/tool
output and are not written to Git.

## Published commitments

- LAB002-D120-LOCKED-A:
  `62c059b7c8c6032498d48e757a3806105dffb277f1c284aed8b959ac675d2538`
- LAB002-D120-LOCKED-B:
  `78dbe657ae23eb2b84f3ce8056a2aaa3acedc0f9977264609366ff89368e40b7`

Each was recomputed from the external secret file through the D163 implementation
and matched the public commitment exactly.

## Frozen plan

D164 pins:
- exact D163 S70 implementation blobs;
- frozen S20 generator source;
- frozen Code/Fly/S60 source and result artifacts;
- Protocol V1 / generator spec / machine plan hashes;
- CPython 3.14.4;
- exactly batches A and B, 448 episodes each;
- no replacement/top-up/exclusion/retry;
- frozen condition A Code9/Fly1 only;
- B remains NOT_MATCHED;
- one-pass locked execution with 896 fresh children/batch;
- raw 256-byte action traces retained for S80 without policy rerun;
- hard CPU/RSS and timer-qualification rules;
- generation seals before execution;
- run-output and analysis-input seals before secret reveal.

The D164 run plan passes `verify_plan()` under pinned CPython 3.14.4.

## Boundary

At D164:
- real secrets exist externally: YES;
- public commitments exist: YES;
- derived PRNG masters revealed: NO;
- locked A generated: NO;
- locked B generated: NO;
- locked controllers run: NO;
- S80 analysis: NO.

**Exact next:** commit/push D164. Only after remote publication may locked A/B
generation begin. Generation is exactly once; any frozen generator failure is
INVALID and must not be repaired by a new seed.
