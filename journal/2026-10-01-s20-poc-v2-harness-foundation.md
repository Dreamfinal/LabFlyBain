# 2026-10-01 - S20 POC v2 harness foundation

## Intent

Implement the first S20 block under locked Protocol v2 without training, tuning, benchmarking, or final-holdout inspection.

## Implemented

### v2 configuration

- Added `load_frozen_config_v2` while preserving the v1 config loader.
- Added `feature_schema_v2.json`, pinned to the frozen v2 config by SHA-256.

### Episode and feature utilities

Added `src/labflybain/poc_v2.py` with deterministic helpers for:

- global 15-minute episode ticks;
- eight-bin causal source-feature warm-up;
- hash-stable positive ordering;
- weekly negative-anchor candidate generation;
- target-distance checks;
- observable-target presence;
- emitted-episode activity;
- exact-record deduplication;
- GDELT stamp/path loading and source-file provenance;
- D-014 surface-filtered POC record extraction;
- frozen six-feature construction;
- development-only robust median/MAD scaling.

### SEC current-report support

Added a backward-compatible POC helper that supports:

- item-filtered non-amendment 8-K targets;
- exact non-amendment 6-K targets for the frozen BABA exception.

The existing v1 8-K path is unchanged.

No SEC network request was made.

## D-031 implementation freeze

Frozen before SEC episode acquisition:

- `experiments/LAB-001-market-loom/implementation_config_v2.json`
- `experiments/LAB-001-market-loom/IMPLEMENTATION_SPEC_V2.md`

The freeze records:

- 120-minute source-feature warm-up;
- exact dedup identity `sha256(source|url|PAGE_TITLE)`;
- missing required bins fail closed;
- positive admission only with an eligible matched negative;
- +/-1 through 26 week deterministic negative candidates;
- same-split full-source-window requirement;
- hash-ordered negative selection.

## Development-only real-source smoke

Used only the pre-existing local GDELT cache.

Ticker:
- GOOG

Development timestamps:
- 2018-01-02 00:00 UTC
- 2018-01-02 00:15 UTC
- 2018-01-02 00:30 UTC
- 2018-01-02 00:45 UTC

Result:

- 4 / 4 required GDELT files available;
- 7 D-014 surface-matched records after exact deduplication;
- 4 six-feature rows produced.

Machine-readable evidence:
- `experiments/LAB-001-market-loom/manifests/poc-v2-development-smoke.json`

This is an implementation smoke test, not a coverage result, target result, model result, or benchmark.

## Evidence boundary

Not performed:

- SEC network access;
- model training;
- model tuning;
- threshold selection;
- benchmark execution;
- final holdout inspection;
- final Recall / NTAR;
- final latency / cost / quality analysis.

## External blocker

`SEC_USER_AGENT` is currently unset on the local machine and there is no existing SEC cache under the project data directory.

Automated SEC retrieval requires a real requester identity containing a real contact email.

Do not invent one.

## Tests and checks

- v2 harness/unit tests cover config compatibility, episode timing, warm-up, hash selection, missing-bin semantics, exact dedup, GDELT surface filtering, six-feature causality, robust scaling, and 8-K/6-K current-report handling.
- Development smoke manifest is pinned to the current frozen config and feature schema.
- Full suite at this checkpoint: 108 passed, 0 failed.
- `git diff --check`: passes.

## Exact next action

Remain in S20.

After a real owner-provided SEC contact identity is available:

1. set `SEC_USER_AGENT` to an identifying string containing that real email;
2. acquire/hash SEC submission histories for the frozen ten issuers for 2018-2020 only;
3. construct domestic 8-K and BABA 6-K target candidates exactly per Protocol v2;
4. classify source-observable candidates from GDELT without model outputs;
5. generate deterministic positive-negative pairs under D-031;
6. acquire/hash all required GDELT source bins;
7. build episode feature files and the development-fitted scaling manifest;
8. run dataset/split/temporal integrity checks;
9. remain in S20 until the reproducible dataset/schema is complete; then evaluate the S30 transition gate.

Until the SEC identity is supplied, do not reopen source design and do not train/tune/benchmark.
