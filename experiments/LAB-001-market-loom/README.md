# LAB-001 — Market Loom Detector

**Status:** S10 — LAB_READY / Raw-News Signal Arena v4 design handoff under D-049.

## Purpose

Test whether a connectome-constrained fly mechanism can discover emerging investment-news signals from ordinary chronological news more effectively on the Cost–Time–Quality frontier than strong classical Code and Luna High.

Target newsroom scale remains roughly 2,000 investment-news articles/day.

## Active owner-intent design

Read:
- S10_RAW_NEWS_SIGNAL_ARENA_V4.md
- raw_news_signal_arena_plan_v4.json
- CODEX_HANDOFF_V4.md
- repository-root current_state.md
- DECISIONS.md — D-049

Final intended competitors:
1. CODE-STRONG-v4
2. FLY-BIO-v4
3. Luna High

## Critical fairness rule

All three contestants receive the same chronological raw historical news.

The referee may transport raw records but must not create the signal intelligence being tested.

Do NOT give contestants shared:
- matrix/entity-pair candidates;
- topic clusters;
- N/S/B;
- SignalScore;
- baseline;
- novelty/growth/acceleration;
- WATCH/SIGNAL/ROUTE states;
- SEC/market/future information.

If a contestant uses a matrix, baseline, duplicate grouping, source count, or signal formula, it must derive that internally from the raw news.

Same task/feed does not mean same algorithm.

## v4 data rule

v4 requires new untouched development/tuning/holdout windows.

Do not reuse v3.1 final dates:
- 2018-10-17
- 2019-08-21
- 2020-02-18

Select new windows from source availability/coverage only before inspecting story content.

All contestants receive the same causal raw-news warm-up before scored periods.

## Luna requirement

The semantic/reasoning competitor is Luna with High reasoning.

Local Ollama/Gemma/Qwen is not an authorized substitute for the final v4 competition.

## v3.1 status

Protocol v3.1 and D-046 are preserved as exploratory/audit evidence.

Preliminary pairwise result:
- Fly: 13/13 stories, 67 routes
- Code: 12/13 stories, 88 routes
- Code materially faster locally

This is not the final LAB-001 result and must not be used to tune/select v4.

## Scoring direction

Raw metrics include:
- Qty / Recall
- Quality / Precision
- MatrixMatchQuality
- detection delay
- compute time
- CPU/RAM or Luna tokens/calls/cost

Primary tied discovery score:

F2 = 5 * Precision * Recall / (4 * Precision + Recall)

DiscoveryScore = 100 * F2 * MatrixMatchQuality

Planned owner-facing composite:
- DiscoveryScore 70%
- TimeScore 15%
- CostScore 15%

Transforms/weights must be frozen before holdout.
Raw metrics remain authoritative.

## Ownership

This Rex session ends after redesign/checkpoint/push.

Codex owns:
- remaining S10 technical freeze;
- v4 implementation;
- new untouched split selection;
- Code/Fly autonomous contestants;
- Luna High runner;
- blind gold;
- tuning on development/tuning only;
- fairness gate;
- one-shot holdout;
- final scoring/report.

The exact next action is authoritative in repository-root current_state.md.
