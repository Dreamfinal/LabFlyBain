# D-173 — Protocol V2 recovery implementation/conformance

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2, ACTIVE
Implementation commit: `bd8e607`

## Verdict

**V2 IMPLEMENTATION/CONFORMANCE PASS — independent implementation review required before locked custody.**

D173 adds only new V2 source/runner/tests. Frozen V1 Code/Fly/S60/S20 files are
unchanged.

The V2 implementation scopes the inherited isolation CPU validity gate from
0.100 s to 600.0 s only while a V2 runner is active, and restores it to 0.100 s
on normal close and constructor failure paths. RSS remains 64 MiB. The existing
10 s per-tick watchdog remains a fail-closed hang/safety watchdog, not a
scientific latency budget.

## Clean conformance

From clean detached commit `bd8e607`:
- V2 unit/conformance tests: **5/5 PASS**;
- dummy V2 locked generation: 448 episodes / 112 pair checks / max nuisance BA 0.5;
- V2 commitment/master fixed vectors PASS;
- public seal excludes secret/master fields;
- scoped CPU gate test proves `0.1 -> 600 -> 0.1`.

## Full DEVELOPMENT replay

A DEV-only full replay covers all 448 contestant-visible DEV tapes:
- 448 episodes;
- 896 fresh AppContainer children;
- Code lane 0/1 = 224/224;
- Fly lane 0/1 = 224/224;
- Code9 action hashes match frozen D150: 448/448;
- Fly1 action hashes match frozen D155: 448/448;
- input/consumed byte parity: PASS;
- AppContainer + one-core: PASS;
- CPU limit before/inside/after = 0.1 / 600.0 / 0.1 s;
- max Code child CPU = 0.078125 s;
- max Fly child CPU = 0.0625 s;
- max Code RSS = 11,018,240 bytes;
- max Fly RSS = 11,014,144 bytes;
- replay triplet SHA-256 =
  `4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`;
- errors = [].

CPU-qualified episodes remain 0 for both policies, so no comparative CPU claim
is made.

## Historical immutability

D150 Code, D155 Fly and D160 shared-harness verifiers all pass from the clean
V2 implementation checkpoint. Git diff confirms the implementation commit adds
only V2 files; frozen V1 policy/generator/harness files are unchanged.

## Boundary

No V2 secret, commitment, locked batch or locked controller execution exists.
V1 D166/D167 remains immutable historical INVALID evidence.

**Exact next:** commit/push D173, then perform a fresh independent D174
implementation review. Only after D174 accepts may V2 evaluator secrets and
commitments be created.
