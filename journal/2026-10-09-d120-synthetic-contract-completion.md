# D-120 — Final synthetic protocol contract completion

Date: 2026-10-09 (Asia/Bangkok). Base: `ba00ab5ac650bff3e9b56b79a7d9f95daff27fc3`.

## Intent and startup

Followed repository `AGENTS.md` startup. Read current state, roadmap, state machine, charter, append-only decisions, D119 review/journal/checkpoint, D118 protocol/spec/plan/fixture/readiness/report/journal, and the D092 archived A5 analysis. Verified local `HEAD == origin/main == ba00ab5ac650bff3e9b56b79a7d9f95daff27fc3`. Baseline tracked tree was clean. Pre-existing untracked `docs/`, `translations/`, `third_party/`, and `journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded.

## Work performed

Created the D120 revised Protocol, generator/evaluator/mechanism specification, machine-readable plan, canonical wire schema, freeze-readiness matrix, correction report, golden vectors, and no-network two-consumer fixture/test. Updated the state-machine amendment, roadmap, charter, current state, and appended D-120 to `DECISIONS.md`.

The wire contract includes the literal `schema` field and strict bytes/hash rules. Two independent readers see one immutable tape while action scripts and policy-local quota ledgers diverge. Generation is addressed by PRNG field/ordinal, with fixed recipes, matched nuisance fields, explicit intended co-occurrence differences, deterministic drop masks, witness validation, bounded records/tick, and fail-closed errors. The role-to-slot mapping now assigns background negatives their own episode-index slots while matched decoys share their target's pair slot. F3 metrics, development objective and matched points are executable formulas; locked tuples cannot be selected or interpolated. Two locked batches use a pooled paired primary estimator and one pinned bootstrap rule, with separate A recall and B workload direction gates and explicit exact-zero handling. Seed master minimum length and exact 32-byte salt length are specified consistently. S10 design pins are separated from S20 executable pins; D118 low-entropy locked commitments are excluded.

## Validation

- D120 static no-network fixtures: 9/9 PASS.
- D118 fixture regression: 3/3 PASS.
- D108 browser mechanics: 13/13 PASS.
- Social-radar regressions: 89/89 PASS with `PYTHONPATH=src`.
- Four D120 JSON files parse successfully; `git diff --check` passes.
- An internal read-only review found three concrete contract ambiguities (background-negative PRNG slot, salt length, and A/B zero-direction handling); corrections were made across the specification, plan, readiness matrix and D120 test. Independent read-only re-review is pending.

No controller, generator, episode, locked data, or benchmark was run. No social raw content or FlyWire material was accessed. No A5 change, Protocol freeze, or S20 transition occurred.

## Disposition and next action

Binary recommendation: **FREEZE_CANDIDATE**. The D120 package closes the S10 design contract to the best of this pass. Fresh independent acceptance and a separate owner freeze decision are still pending. If independent review shows a concrete fairness/reproducibility contradiction, its exact evidence changes the verdict to `NO_GO`; optional stylistic preferences do not.

Next: finish artifact hash validation and Git scope review, commit and push this coherent D120 checkpoint, then return its SHA/evidence and candidate verdict for fresh independent acceptance. Owner freeze remains separate. Preserve all unrelated untracked files.
