# D-171 — Protocol V2 historical pin normalization correction

Date: 2026-10-15
State: S70 / RUNNING
Protocol candidate: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2

## Purpose

D171 corrects only the historical evidence pin representation blocked by D170.

D169 scientific V2 rules are copied unchanged.

## Correction

All tracked historical artifacts are now pinned as:
- Git-clean committed blob byte length;
- SHA-256 of the Git-clean blob bytes;
- Git blob SHA-1;
- exact pin commit.

Verification must use `git cat-file` / `git rev-parse`, never checkout or
worktree bytes.

Pin base commit: `2d5c39e`.

## No scientific change

Unchanged from D169:
- V2 CPU hard ceiling = 600.0 s/episode;
- RSS hard ceiling = 64 MiB;
- Code9/Fly1 condition A;
- B = NOT_MATCHED;
- no retuning/reselection/rematching/hybrid;
- generator/schema/causal/isolation/quota rules;
- measurement and CPU-qualification rules;
- inference/continuation gates;
- hard-breach INVALID disposition;
- one-pass/no-manual-rerun discipline;
- fresh V2 batch IDs/domains/secrets/batches;
- no V1 reuse/reveal.

D171 creates no V2 implementation, secret, commitment, batch or run.

## Exact next

Fresh D172 independent review must:
1. prove D169 and D171 scientific semantics are identical after removing pin
   representation/correction metadata;
2. independently verify every Git-clean historical pin;
3. confirm no V2 locked custody exists;
4. only then activate Protocol V2.
