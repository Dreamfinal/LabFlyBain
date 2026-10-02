# 2026-10-02 — S10 Raw-News Signal Arena v4 redesign

## Why this redesign exists

Owner clarified that LAB-001 must not test contestants on referee-precomputed matrices or signal features.

The desired experiment is:

raw old news → autonomous Code / autonomous Fly / Luna High

Each contestant must independently decide:
- which news belongs together;
- what relationships/matrices are emerging;
- what normal/baseline activity looks like;
- whether a pattern is WATCH or SIGNAL;
- when to surface it.

The referee's job is transport, chronology, hidden scoring, resource measurement, and reporting — not signal discovery.

## What this supersedes

D-049 returns LAB-001 from S40 to S10.

Protocol v3.1 and D-046 remain preserved as exploratory evidence only.

D-048's active local-Gemma semantic direction is superseded.
The final v4 semantic/reasoning competitor must be Luna High.

The previously exposed v3.1 windows cannot be v4 final windows.

## v4 durable design files

- experiments/LAB-001-market-loom/S10_RAW_NEWS_SIGNAL_ARENA_V4.md
- experiments/LAB-001-market-loom/raw_news_signal_arena_plan_v4.json
- experiments/LAB-001-market-loom/CODEX_HANDOFF_V4.md
- DECISIONS.md — D-049
- current_state.md
- ROADMAP.md

## Fairness contract

All three contestants receive the same raw historical news records in the same causal order.

Referee may supply only raw transport/integrity fields.

Referee must not supply:
- matrix candidates;
- topic clusters;
- embeddings;
- N/S/B;
- SignalScore;
- baseline;
- novelty/growth/acceleration;
- WATCH/SIGNAL/ROUTE;
- SEC/market/future information.

Any internal matrix/baseline/signal feature is contestant intelligence and must be created inside that contestant.

## Contestants

### CODE-STRONG-v4

Raw news only.

May internally use deterministic/classical text processing, its own dedup/clustering, entity/co-occurrence graph, N/S/B, owner SignalScore formula, baselines, CUSUM, TF-IDF/MinHash, or classical ML.

No LLM.

All preprocessing counts in Code CPU/RAM.

### FLY-BIO-v4

Same raw news only.

Includes a deterministic no-LLM sensory front-end inside the Fly contestant.

The front-end may create sparse lexical/entity/source/co-occurrence sensory channels but may not consume Code's internal outputs.

Biological core remains based on pinned FlyWire FAFB v783 LPLC2→DNp01/Giant-Fiber topology.

WATCH is first-class.

v4 Fly objective is discovery coverage + precision + relation quality + early detection, not minimum route count.

### Luna High

Same raw news only.

Luna, High reasoning, tools/web off.

No local LLM substitute.

Luna may maintain its own private rolling state derived only from prior raw news.

All tokens/calls/state replay count as Luna cost.

## Hidden gold

Gold exists only for evaluation.

Contestants never see it.

Gold captures:
- discoverable story/relation;
- entities/concepts;
- matrix/relation;
- earliest observable timestamp;
- supporting record ids;
- last support;
- INVESTIGATE/WRITE importance.

Luna High may not be its own sole judge.

Preferred reference process is two independent blind high-reasoning reviews plus adjudication.

## Scoring

Quantity:
- Recall

Quality:
- Precision
- MatrixMatchQuality

Primary tied score:
- F2 = 5PR / (4P + R)
- DiscoveryScore = 100 × F2 × MatrixMatchQuality

Time:
- detection delay from earliest observable gold point;
- percent caught within 15/30/60 minutes;
- compute latency.

Cost:
- Luna calls/tokens/USD;
- Code CPU/RAM;
- Fly sensory+circuit CPU/RAM;
- cost/compute per true discovery.

Planned owner-facing composite:
- Discovery 70%
- Time 15%
- Cost 15%

Transforms are frozen before holdout and raw metrics remain primary.

## Data contamination rule

Do not reuse v3.1 dates as v4 final windows:
- 2018-10-17
- 2019-08-21
- 2020-02-18

Select v4 dates using source availability/coverage only.
No story-content selection.

Freeze new timestamps before gold construction/tuning.

## State ownership

This Rex session performs redesign/checkpoint only.

Codex owns:
- remaining S10 freeze;
- new raw-feed replay;
- untouched split selection;
- Code-v4;
- Fly-v4;
- Luna High;
- blind gold;
- development/tuning;
- fairness dry-run;
- one-shot holdout;
- scoring/report;
- state-by-state checkpointing.

## Exact handoff

Codex must begin with AGENTS.md and repository source of truth, then read CODEX_HANDOFF_V4.md.

Do not use chat history as scientific state.


## Redesign checkpoint verification

Before commit:
- full unittest suite: 170 / 170 passed;
- git diff --check: passed;
- only Windows LF→CRLF warnings were emitted;
- local HEAD and origin/main were equal before the redesign commit: 4a9fd166a551e4a97e9fad76595a81dde67fae53;
- no v4 benchmark or holdout was executed in this Rex handoff block.

The next durable action after this journal entry is to commit/push the complete v3.1 exploratory checkpoint plus D-049/v4 redesign, then verify local main == origin/main and a clean working tree.
