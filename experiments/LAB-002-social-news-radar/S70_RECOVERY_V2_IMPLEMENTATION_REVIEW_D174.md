# D-174 — Independent acceptance of Protocol V2 implementation

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S70 / RUNNING
Reviewed commit: `0246498`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

## Verdict

**ACCEPT — V2 implementation/conformance is technically satisfied.**

D174 reviews the final committed D173 checkpoint from a fresh detached clean
worktree and performs an independent source/evidence audit without trusting the
V2 implementation as its own proof.

## Independent findings

D174 verifies:
- accepted protocol = LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2;
- V2 child CPU hard validity ceiling = 600.0 s;
- RSS hard ceiling = 64 MiB;
- D173 implementation commit = `bd8e607`;
- implementation commit adds only four new V2 files;
- frozen historical V1 Code/Fly/S60/S20/S70 source has no diff;
- source contains scoped CPU-limit set/restore paths;
- execution checks use V2 600 s CPU and unchanged RSS gate;
- frozen Code9/Fly1 sources still come through inherited S60 frozen-source path;
- D173 clean unit transcript passes 5/5.

## Independent full-DEV digest

Without importing the V2 adapter, D174 recomputes the expected replay digest
directly from:
- raw contestant-visible DEVELOPMENT tape bytes;
- frozen D150 Code9 per-episode action hashes;
- frozen D155 Fly1 per-episode action hashes.

Independent triplet SHA-256:
`4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`

This exactly matches the D173 full 448-episode / 896-child replay artifact.

D173 replay invariants also verify:
- Code action hashes match 448/448;
- Fly action hashes match 448/448;
- all input/consumed parity PASS;
- CPU limit scope = 0.1 / 600 / 0.1;
- hard RSS/CPU gates PASS;
- errors=[].

## Custody boundary

No V2 commitment, secret, locked-generation or locked-execution artifact exists
at D173/D174 review time. Historical V1 evidence remains immutable.

## Disposition

**D174 accepts the V2 implementation.**

Fresh V2 evaluator custody may now begin, but must follow the frozen sequence:
1. generate fresh independent V2 seed/salt secrets outside Git/shared workspace;
2. publish only the V2 commitments and exact one-pass generation/execution plan;
3. commit/push that commitment-only checkpoint;
4. only then generate fresh V2 locked A/B.

No V2 locked batch or controller run occurs in D174.
