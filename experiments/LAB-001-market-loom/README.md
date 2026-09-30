# LAB-001 — Market Loom Detector

**Status:** candidate protocol; not yet locked or run.

## Purpose

Test whether a fly biological circuit or fly-inspired mechanism can detect rapidly emerging market-relevant events in noisy temporal signals at a useful Cost–Time–Quality tradeoff.

## Planned competitors

1. Strong classical code / change-detection baseline.
2. LLM baseline.
3. Fly/connectome path.
4. Hybrid Fly → LLM path.

## Candidate input family

Structured temporal features such as mention rate, acceleration, independent-source growth, cross-source spread, repetition/noise, and appearance of authoritative sources.

Raw text semantics are intentionally not the primary fly input in this first lab.

## Business question

Can a cheap pre-reasoning detector preserve useful-event recall and detection speed while reducing the amount of expensive LLM reasoning required for a newsroom targeting ~2,000 investment-news stories/day?

## Before implementation

Freeze the exact protocol, dataset, labels, metrics, leakage rules, budgets, comparison fairness rules, and continuation/kill thresholds in S20.
