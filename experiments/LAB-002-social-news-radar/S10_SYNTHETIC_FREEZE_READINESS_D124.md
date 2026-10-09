# LAB-002 Synthetic Freeze Readiness — D124

Date: 2026-10-09 (Asia/Bangkok)
State: **S10 / LAB_READY / UNFROZEN**
Verdict: **FREEZE_CANDIDATE** — fresh independent review accepted commit `54e64a30c4aadd2601de1a5e482d2a9938810356`; separate owner freeze approval remains pending.

| Gate | Evidence | Status |
|---|---|---|
| C1 executable route accounting | D124 action inputs are chronological and grouped per episode. Static replay starts each episode with 8 tokens and computes delivered, denied, successes, false requests/deliveries, late, duplicate, premature and wrong-group classifications. The worked trace yields 12 requests, 10 deliveries, 2 denials; the first denial follows 8 prior deliveries in that same episode. | PASS |
| C1 impossible trace rejection | A five-request legacy claim of 4 delivered/1 denied is replayed as 5 delivered/0 denied and rejected as `DECLARED_LEDGER_MISMATCH`. Nonchronological ticks and supplied outcome flags are rejected. | PASS |
| C2 global Code frontier | Frontier is computed across all 32 already-evaluated DEV Code tuples. Per-Fly global weak-dominance veto occurs before matching; a Code dominator outside the symmetric band makes that Fly tuple `NOT_COMPETITIVE`. Match candidates are restricted to the non-dominated Code frontier. | PASS |
| C2 counterexamples and dispositions | D123 A and B out-of-band dominators both return `NOT_COMPETITIVE`. Exact Code metric ties canonicalize to the lowest tuple index. The machine plan states nonoverlapping precedence: all vetoed is `NOT_COMPETITIVE`; `NOT_MATCHED` requires a surviving Fly tuple with no eligible frontier comparator; otherwise `MATCHED`. Regression covers the all-vetoed plan disposition. | PASS |
| C2 locked comparison | Full DEV frontier, per-Fly veto result, condition status and comparator tuple identities freeze before locked access. Continuation and `CODE_DOMINATES` use only the same frozen frontier-selected pair(s); locked outcomes never recompute/select/rematch. | PASS |
| Independent review | Fresh read-only Rex/GPT review accepted the follow-up commit as `FREEZE_CANDIDATE`; owner freeze decision remains separate. | PASS |
| C3 episode IDs | Recipe draws retain pair-shared slots only on streams 1–6. Identity uses literal `episode_index` in `episode_identity_v1`: stream 7, ordinal 0. Static enumeration verifies 448/448 unique DEV IDs; collision fails closed without retry/rekey. | PASS |
| C3 evaluator sidecar | Join key is `(split_namespace, episode_id)` and each join verifies family/index address. Duplicate keys, ID collisions and address mismatches reject; target and decoy share recipe address but have distinct identity IDs. | PASS |
| Preserved boundaries | Code/Fly grids remain 32 each; D120 seed custody, locked batch IDs, bootstrap, generator families/mechanisms, schema, synthetic-first boundary, A5 S99 and no-oracle contract are unchanged. No locked datasets or policies were created/run. | PASS |
| JSON, pins and repository | D124 JSON/schema values parse and agree; D124 artifact pins plus D122/D123 references are recorded in checkpoint. `DECISIONS.md` append-only, `git diff --check` clean, only intended D124 files and current-state/decision updates staged; unrelated untracked assets preserved. | PASS |
| Focused and inherited tests | D124 22; D122 16; D120 9; D118 3; D108 13; social radar 89. Total **152/152 PASS**. | PASS |

No new concrete scientific, fairness or reproducibility contradiction remains within the targeted C1/C2/C3 correction. This is a design/static-fixture checkpoint only. It does not freeze the protocol or authorize S20. Workstream B rights remain separate and unresolved; A5 remains S99 archived and unchanged.
