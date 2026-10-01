# 2026-10-01 - S10 protocol v2 lock and S20 transition

## Intent

Complete the D-029 POC-first redesign by freezing an executable LAB-001 protocol before any benchmark/training/tuning work.

## Frozen artifacts

- `experiments/LAB-001-market-loom/PROTOCOL_V2.md`
- `experiments/LAB-001-market-loom/frozen_config_v2.json`

Protocol v1.0 remains preserved at `PROTOCOL.md` for audit.

## What v2 freezes

- GDELT GKG 15-minute observation stream;
- fixed ten-company pilot: INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU;
- existing D-014 PAGE_TITLE / decoded-URL surface matcher as the investment-news rule;
- development 2018, tuning 2019, final holdout 2020;
- free SEC EDGAR external event anchors;
- item-filtered 8-K targets for domestic issuers and a separately reported 6-K target class for BABA;
- observable-target rule so source-unobservable official events are not mislabeled as detector misses;
- deterministic positive and paired-negative episode selection;
- six-feature 15-minute causal numeric schema;
- development-only robust scaling;
- CODE-CUSUM, CODE-HGB/CODE-STRONG, LLM-LUNA, FLY-BIO, and Code/Fly hybrid routes;
- matched-negative FAR operating point;
- Cost-Time-Quality metrics;
- holdout sufficiency minimum;
- numeric fly/hybrid continuation and kill criteria.

## Anti-leakage boundary

No holdout result has been inspected.

No model has been trained, tuned, or benchmarked.

No threshold has been selected from POC outcomes.

The protocol was frozen from the design contract and prior instrumentation evidence only.

## SEC operational blocker

Automated SEC access requires a real requester identity and contact email in `SEC_USER_AGENT`.

The repository already fails closed when this is absent.

Do not invent an email or requester identity.

This is now an S20 acquisition blocker, not a reason to reopen POC source design.

Implementation that does not require live SEC access may continue.

## Tests

Added `tests/test_protocol_v2.py`.

- targeted protocol-v2 tests: 5 passed;
- full unittest suite before transition checkpoint: 88 passed;
- `git diff --check`: passes.

## Decision

Record D-030 and advance:

- from: `S10 — LAB_READY / redesign_required`
- to: `S20 — EXPERIMENT_LOCKED`

## Exact next action

Implement the v2 POC harness exactly to the frozen protocol.

First implementation block:

1. add a v2 config loader and split helpers without modifying v1 semantics;
2. add deterministic episode-window/hash-selection utilities;
3. add the six-feature 15-minute feature builder and unit tests;
4. prepare GDELT POC acquisition/normalization using existing D-014 matcher/instrumentation;
5. extend SEC event handling to support the frozen BABA 6-K target class, but do not perform automated SEC retrieval until `SEC_USER_AGENT` contains a real owner-provided contact email;
6. do not benchmark/train/tune or open final holdout results.
