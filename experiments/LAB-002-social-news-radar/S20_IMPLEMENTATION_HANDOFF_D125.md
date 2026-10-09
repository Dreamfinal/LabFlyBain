# LAB-002 — S20 implementation handoff (D125 owner freeze)

Date: 2026-10-09, Asia/Bangkok
Repository: Dreamfinal/LabFlyBain
Canonical state after D125: **S20 / EXPERIMENT_LOCKED**
Active frozen protocol ID: **LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1**
A5: **S99 ARCHIVED**; never retune or reuse locked results.

## Mandatory startup and primary authority

Read repository `AGENTS.md` and follow its entire mandatory startup sequence.
The source of truth is repository state, NOT this handoff or chat history.
Read `current_state.md`, `ROADMAP.md`, `STATE_MACHINE.md`,
`LAB_CHARTER.md`, `DECISIONS.md`, `HANDOFF_PROTOCOL.md`,
the D124 correction/review/checkpoint and this D125 journal/checkpoint.

**Read the D125 freeze manifest FIRST before touching experiment code:**
`experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json`.

The exact Git blob bytes for the frozen D124 Protocol, generator/mechanism
spec, machine plan, canonical D120 schema, D124 golden vectors and static
fixtures are authoritative, despite their historical S10/V0 filenames.
Do not rewrite the D124 text or invent a new protocol.

Use Rex Desktop Bridge: Serena for code/symbol editing, RDC/CLI for
filesystem, programmatic checks and Git; GUI only if strictly necessary.
Confirm `main == origin/main` and list pre-existing untracked assets,
preserving `docs/`, `third_party/`, `translations/` and the unrelated
2026-10-06 S40 journal without staging them.

## S20 goal — build reproducible data mechanics, not a winner

Implement only the frozen synthetic generator, shared causal encoder,
isolated evaluator/truth sidecar and replay/harness mechanics.
One fixed codebase must deterministically reconstruct the
256-row `lab002.synthetic.obs.v1` canonical tape and hidden truth
for every declared episode address. No social network access is needed.

**Gate 1 — prior to any development corpus:**
- Validate every freeze-manifest SHA-256, blob ID and source ref unchanged.
- Pin source-file hashes/runtime/interpreter and Python dependency inventory.
- Implement addressed SplitMix64, bounded draws/rejection and exact
  recipe/decoy/drop/background addressing from D124; match golden vectors.
- Implement canonical UTF-8 sorted-key compact JSONL (final LF), strict
  seven-field schema and whole-tape SHA-256. Reject unknown/duplicate keys,
  invalid ranges/types, CRLF and noncanonical bytes.
- Enforce unique `episode_identity_v1` ID addressing on literal episode
  indices, distinct from pair-shared recipe streams, and sidecar joins
  using `(split_namespace, episode_id)`.
- Implement evaluator-only prefix-sufficiency witness/deadline/target
  identity; no future evidence or secret field crosses contestant input.
- Implement two-consumer replay that delivers one row at a time,
  waits for each action before the next row, and proves byte parity under
  divergent policy-local ROUTE decisions.
- Implement deterministic invalid/overflow/collision/no-witness failures;
  NO redraw, seed hunting, silent repair or changing frozen scenarios.
- Prove fixture/golden hashes, structural invariants and isolated
  evaluator access using static/mechanics tests BEFORE corpus generation.

**Gate 2 — bounded DEV acquisition and S20 exit evidence:**
- Only after Gate 1 passes, generate the predeclared DEVELOPMENT address set:
  7 families x 64 episodes = 448 episodes (112 target positives).
- Development master is frozen; preserve natural role-to-slot mapping:
  0–15 targets, 16–31 their decoys, 32–63 independent background negatives.
- Maintain canonical tape hash and evaluator sidecar hash separately;
  the contestant path exposes the tape only.
- Validate full 256-tick/episode shape, prefix causality, target witnesses,
  decoy/background non-targets, pair balance, no single-field leakage,
  episode-ID uniqueness, rerun exact SHA determinism and source hashes.
- Protect hidden evaluator truth from contestant APIs, debug logs and
  exposed test fixtures; leakage or role mismatches FAIL CLOSED.
- Record S20 checkpoint, manifest, runtime/version/dependencies, every
  test command/pass count, SHA-256, sizes, corpus scope and error reasons.
- S20 -> S30 is NOT automatic: stop for independent validation of its
  source/data/schema evidence after the full S20 exit gate is met.

## Strictly prohibited in this S20 implementation block

- No Code-32 or Fly-inspired-32 contestant implementation/tuning/calibration:
  these belong in separate S40 and S50 phases respectively.
- No Code/Fly quality/winner comparison, Story Recall claim or locked
  performance run; S70 alone runs frozen locked benchmark.
- No social raw posts (D099/D100), Bluesky capture, new archive search,
  FlyWire/connectome weights/code or LLM/embedding before ROUTE.
- No reuse/retuning of A5 archived code/results as locked evidence.
- No creation/reveal of locked batch secret material in Git or to
  contestant processes. Locked data remain unopened; new commitments
  and escrow must follow the frozen D124 plan before any later locked run.
- No editing the frozen D124 protocol/plan/generator formulas to satisfy
  implementation; on an inconsistency STOP, present a minimal reproduction
  and return via versioned S10 decision.

This stage establishes engineering conformance only.
Passing S20 cannot prove Fly beats Code or works on real investment news.

## Required handoff from S20 worker

Return exact commit SHA, changed file list, pinned generator/encoder/evaluator/
harness hashes and runtime, deterministic DEV corpus counts/hashes if Gate 1
qualified, complete no-network conformance and regression results,
remaining invalid episodes or blockers, and one explicit S20 exit verdict.
Preserve unrelated untracked files and verify origin/main after push.

If unable to satisfy frozen contract without implementation choices not
specified in the frozen design, STOP without selecting favorable seeds,
changing test expectations or skipping invalid episodes.
