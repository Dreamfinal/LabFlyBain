# LAB-001 — Market Loom Detector

**Status:** S20 — EXPERIMENT_LOCKED / Protocol v3 locked under D-036; implementation v3 frozen under D-037; 24-hour shakedown pending.

## Purpose

Test whether a connectome-constrained fly looming circuit can act as a cheap stream-first attention allocator for investment-information activity, compared fairly with strong classical code and LLM routing paths.

The business target is the newsroom Cost–Time–Quality frontier for a pipeline intended to scale toward ~2,000 investment-news articles/day.

## Active frozen contract

- `PROTOCOL_V3.md` — active human-readable stream-first contract.
- `frozen_config_v3.json` — active machine-readable scientific contract.
- `IMPLEMENTATION_SPEC_V3.md` / `implementation_config_v3.json` — D-037 frozen S20 collection/replay implementation contract.
- `S10_SIGNAL_DISCOVERY_REDESIGN_V4.md` / `signal_discovery_redesign_plan_v4.json` — D-035 owner-intent parent artifacts.
- `PROTOCOL_V2.md` / `frozen_config_v2.json` — audit/reusable infrastructure only; not authorized for future benchmark execution.

Protocol v3 freezes:
- a deterministic ten-issuer × 15-minute candidate grid independent of hidden labels;
- GDELT as the news leg;
- prospective first-observed Hacker News capture as the bounded community leg;
- SEC current reports as hidden auxiliary evaluation only;
- blind all-entity-day editorial-worthiness reference construction;
- Code, Fly, LLM-everything, Code→LLM, and Fly→LLM comparators;
- causal features, chronology, Cost-Time-Quality metrics, leakage rules, and numeric decision gates.

## S20 boundary

Allowed now:
- use the D-037 frozen S20 collector/replay harness without changing its scientific semantics;
- after the D-037 checkpoint is committed, initialize the prospective no-backfill HN cursor once;
- run the excluded 24-hour collector shakedown and integrity checks;
- after shakedown success only, freeze `collection_epoch_v3.json` and begin the fixed 28-day prospective collection.

S20 CLI entry point:
`PYTHONPATH=src python -m labflybain.poc_cli_v3`

The CLI contains collection/integrity commands only; no training or benchmark command exists.

Not allowed now:
- model training or tuning;
- benchmark execution;
- holdout model-performance inspection;
- changing the fixed universe/calendar because of observed outcomes;
- SEC-conditioned candidate construction;
- performance/cost claims or a FlyBrain verdict.

Reusable v1/v2 code under `src/labflybain/` is implementation material only where its semantics remain compatible with Protocol v3.

The exact next action is authoritative in the repository-root `current_state.md`.
