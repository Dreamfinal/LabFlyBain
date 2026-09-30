# LAB-001 — Market Loom Detector

**Status:** protocol locked in `PROTOCOL.md`; experiment not yet run.

## Purpose

Test whether a fly biological circuit or fly-inspired mechanism can detect rapidly emerging market-relevant events in noisy temporal signals at a useful Cost–Time–Quality tradeoff.

## Planned competitors

1. Strong classical code / change-detection baseline.
2. LLM baseline.
3. Fly/connectome path.
4. Hybrid Fly → LLM path.

## Candidate input family

Structured temporal features such as mention rate, acceleration, independent-source growth, cross-source spread, repetition/noise, and novelty.

Raw text semantics are intentionally not the primary fly input in this first lab.

## Business question

Can a cheap pre-reasoning detector preserve useful-event recall and detection speed while reducing the amount of expensive LLM reasoning required for a newsroom targeting ~2,000 investment-news stories/day?

## Frozen protocol

The experimental contract is `PROTOCOL.md` (v1.0, locked 2026-10-01). It freezes the FNSPID + SEC EDGAR data/provenance plan, qualifying 8-K target definition, 12-feature causal input schema, Code/LLM/Fly/Hybrid competitors, Cost–Time–Quality metrics, chronological splits, leakage rules, and numeric continuation/kill criteria.

Current state is S20 — EXPERIMENT_LOCKED. The next work is reproducible acquisition/harness construction only; no benchmark result exists yet.
