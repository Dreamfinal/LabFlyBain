# 2026-10-01 — S10 source-screen plan freeze

## Intent

Execute the D-018 exact next action: preserve the intended 100-issuer LAB-001 scope and freeze a development-only replacement/complement source-screen contract before inspecting any new candidate-source coverage.

This checkpoint does not inspect new candidate-source coverage, does not pin a source, does not draft protocol v1.1, and does not authorize S20 or any benchmark/training/tuning work.

## Startup consistency

- state: S10 — LAB_READY
- status: redesign_required
- starting HEAD: 574e804 — record broad GDELT universe feasibility failure
- working tree before edits: clean
- `git fetch origin` completed
- local `main` == `origin/main` at `574e8041ce5fecfbe5fce8aae79a63349e4595b7`
- D-016, D-017, and D-018 treated as immutable

## Frozen artifacts

- `experiments/LAB-001-market-loom/source_screen_plan.json`
  - SHA-256: `453243ef7fa2c3a7ff17d1f28b470cd4a69de3b35092b87c646fa8f0e29fb4d7`
- `experiments/LAB-001-market-loom/S10_SOURCE_SCREEN_PLAN.md`
  - SHA-256: `8ecbfd06cc9aa0b5093b9d5d021aeac4e6b3b38f65dfb843245c06e594e959eb`

The machine-readable plan is the controlling contract. The Markdown companion explains the same rules for human review.

## Predeclared source-screen design

The plan freezes:

- candidate source classes: structured multi-publisher archives, licensed aggregator/wire archives with origin identity, open commercially usable news/event indexes, federated original-publisher archives, and explicit multi-source complements;
- development-only evidence interval: 2018-01-01 through 2020-12-31 UTC;
- fixed 96-bin D-016 screening calendar at 15-minute bins;
- architecture chronology gate: at least 90% requested bins available and at least 3 sampled days with available data in every development year;
- admissible causal clocks: documented original publication time or documented first-observed/feed-availability time, with raw semantics retained;
- independent source identity: original publisher/editorial origin, not a portal/aggregator host;
- commercial-use hard gate: NonCommercial/research-only/personal-use-only/unclear terms fail closed;
- scalable issuer association: source-native stable entity ID with deterministic effective-dated mapping, or unchanged D-017 name registry;
- source-screen candidate pool bounded to the frozen 889 FNSPID development candidates;
- explicit cross-source deduplication hierarchy for complement architectures;
- deterministic missing/unavailable states and no zero-imputation/shifting;
- coverage feasibility: at least 100 issuers must pass all unchanged D-016 recurring multi-source viability floors after the architecture chronology gate.

## Selection firewall

The plan explicitly prohibits source/issuer selection influence from:

- 2021-2023 candidate-source coverage;
- SEC target outcomes;
- future market returns/prices;
- Code/LLM/Fly/Fly-inspired/hybrid model performance;
- Recall, NTAR, benchmark latency, benchmark cost, or benchmark quality.

Manual review may reject or annotate an issuer mapping but may not add a post-coverage alias/mapping. Deduplication rules may not be changed after coverage counts are observed.

## Prior evidence boundary

- D-018 direct GDELT failure remains immutable; do not rerun it with relaxed D-016/D-017 rules.
- Yahoo/CommonCrawl remains unsuitable as a primary foundation under prior evidence because structured source identity collapses to finance.yahoo.com and the license is NonCommercial.
- GDELT may be considered only inside an explicitly new complement architecture obeying the frozen D-019 contract.

## Decision

Record D-019 to freeze the source-screen contract before new coverage evidence.

## Tests and checks

- Added tests/test_source_screen_plan.py with 3 contract-integrity tests.
- Full unittest suite: 52 passed, 0 failed.
- source_screen_plan.json parses successfully.
- git diff --check passes.
- No new candidate-source coverage was inspected before or during this freeze checkpoint.

## Exact next action

After this freeze checkpoint is committed and pushed, begin candidate-source instrumentation in the predeclared order:

1. documentation/terms gate for chronology, clock, source identity, commercial use, and issuer association;
2. development-only schema/provenance probe on the fixed 96-bin calendar;
3. freeze any source-specific parser and source-native entity crosswalk before broad coverage;
4. broad 2018-2020 coverage against the frozen candidate pool;
5. fail closed unless every hard gate passes and at least 100 issuers qualify.

No 2021-2023 source-selection evidence, protocol v1.1, S20, benchmark, training, tuning, Recall, NTAR, benchmark latency, cost, or quality work is authorized.
