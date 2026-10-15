# D-163 — S70 locked-protocol implementation / conformance

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `8749d51`

## Verdict

**S70 locked adapter IMPLEMENTATION VALIDATED; commitment-only checkpoint is next.**

D163 adds only new S70 generation/execution/sealing code and tests. It does not
change frozen S20 generator mechanics, Code, Fly, S60 harness, DEVELOPMENT data,
Protocol V1 or comparator selections.

No real locked seed, salt, commitment, batch, tape or controller output exists
in D163.

## Frozen seed/PRNG mechanics implemented

The adapter implements the exact Protocol V1 domains:
- commitment:
  `SHA256("LabFlyBain/LAB-002/D120/locked-seed-commit/v1\0" || batch_id || NUL || salt || seed)`;
- locked generator master:
  little-endian integer from the first eight bytes of
  `SHA256("LabFlyBain/LAB-002/D120/prng-master/v1\0" || batch_id || NUL || salt || seed)`.

Batch IDs are fixed:
- LAB002-D120-LOCKED-A
- LAB002-D120-LOCKED-B

Secret validation requires seed >=32 bytes and salt exactly 32 bytes.

## Generator/materialization conformance

Clean detached worktree at exact commit `8749d51` passes S70 tests 5/5.

The tests include:
- literal commitment and PRNG-master vectors;
- fail-closed secret shape checks;
- a complete 448-episode dummy locked batch generation/quality validation;
- target/decoy nuisance/leakage checks with max one-column BA <=0.55;
- deterministic 448/448 regeneration;
- public seal contains no seed/salt/master;
- S70 materializer run with DEV master reproduces canonical D135 observation
  SHA `2f71a15d...ea7d` and truth SHA `09faa9a8...1b32` exactly.

This proves the S70 adapter preserves frozen generator serialization and
presentation-order mechanics.

## Locked execution wrapper conformance

A clean-worktree DEV-only probe runs S70 raw-action retention on DEV ordinals
0, 1, 223 and 447 through real AppContainer lanes.

For each probe episode:
- tape hash matches canonical DEV;
- Code9 action SHA matches frozen D150 Code9;
- Fly1 action SHA matches frozen D155 Fly1;
- raw action trace is exactly 256 encoded actions;
- AppContainer identity, one-core affinity and no-capability boundary pass;
- hard CPU/RSS gates pass.

Probe verdict: PASS, errors=[].

## Inherited frozen gates

From the same clean implementation checkpoint:
- D150 Code verifier PASS/errors=[];
- D155 Fly verifier PASS/errors=[];
- D160 S60 verifier PASS/errors=[];
- review worktree clean.

No frozen Code/Fly/S60 source/data diff exists.

## Exact next

Create D164 commitment-only checkpoint:
1. generate real evaluator-only secrets outside Git/shared workspace without
   echoing secret bytes;
2. publish only the two commitments;
3. freeze/pin exact S70 implementation, frozen results/runtime, batch IDs and
   generation/execution plan;
4. commit/push D164 before any locked batch generation.

No real locked generation is authorized before D164 is pushed.
