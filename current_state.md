---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: raw_news_arena_v4_design_handoff
last_updated: 2026-10-02T08:00:06+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-049 resets LAB-001 to **Raw-News Signal Arena v4**.

Final target:

**CODE-STRONG-v4 vs FLY-BIO-v4 vs Luna High**

All three contestants must receive the same chronological raw historical news and autonomously discover:
- what news is related;
- what entity/topic/relation/matrix is emerging;
- what normal/baseline means;
- when a pattern deserves WATCH;
- when it becomes a SIGNAL.

The referee may transport raw news but must not precompute the intelligence being tested.

## Active owner-intent design

Read first:
- experiments/LAB-001-market-loom/S10_RAW_NEWS_SIGNAL_ARENA_V4.md
- experiments/LAB-001-market-loom/raw_news_signal_arena_plan_v4.json
- experiments/LAB-001-market-loom/CODEX_HANDOFF_V4.md
- DECISIONS.md — D-049

### Referee may supply only
- stable raw record id;
- causal observed-at timestamp;
- source/domain;
- headline/title if available;
- URL;
- same reproducibly available raw text/snippet;
- deterministic chronology/integrity.

### Referee must NOT supply
- matrix/entity-pair candidates;
- topic clusters;
- embeddings;
- N / S / B;
- VolumeLift / SourceFactor / SignalScore;
- baseline;
- novelty/growth/acceleration;
- precomputed WATCH/SIGNAL/ROUTE;
- SEC;
- market outcomes;
- future data.

Any such structure must be created internally by the contestant that uses it.

## Contestants

### CODE-STRONG-v4
Raw news only.

Code may internally implement:
- lexical/entity extraction;
- dedup/clustering;
- relation/matrix discovery;
- N/S/B and the owner's simple SignalScore formula;
- baseline statistics;
- graph/change detection;
- classical ML.

No LLM inside Code.

All Code preprocessing counts toward Code CPU/RAM cost.

### FLY-BIO-v4
Same raw news only.

Fly includes its own deterministic sensory front-end plus the pinned FlyWire FAFB v783 LPLC2→DNp01/Giant-Fiber biological core.

The sensory front-end:
- is part of the Fly contestant;
- uses no LLM/semantic model;
- may discover sparse lexical/entity/source/co-occurrence channels;
- may not consume Code's discovered matrix/signal;
- counts toward Fly CPU/RAM cost.

WATCH is first-class.

Do not optimize Fly merely for the fewest routes.

### Luna-High-v4
Same raw news only.

Required:
- Luna;
- High reasoning;
- no local-LLM substitute;
- tools/web off during benchmark;
- private state may contain only information derived from previously observed raw news;
- all calls/tokens/state replay count toward Luna cost.

D-048's local Gemma/Ollama direction is superseded for active v4 execution.

## Evaluation

Hidden gold is for scoring only and never input to contestants.

Gold must be independent of Code/Fly/Luna outputs.
Luna High may not be its own sole judge.

Primary raw metrics:
- Recall / Qty;
- Precision / Quality;
- MatrixMatchQuality;
- detection delay;
- compute latency;
- CPU/RAM or Luna tokens/calls/cost.

Primary tied discovery score:

F2 = 5 * Precision * Recall / (4 * Precision + Recall)

DiscoveryScore = 100 * F2 * MatrixMatchQuality

Planned owner-facing composite:
- 70% DiscoveryScore
- 15% TimeScore
- 15% CostScore

TimeScore transform and CostScore conversion must be frozen before holdout.
Raw metrics remain authoritative.

## New untouched data requirement

Protocol v3.1 windows are contaminated for final v4 evaluation because their content/results have already been inspected.

Do NOT use these as v4 final windows:
- 2018-10-17
- 2019-08-21
- 2020-02-18

v4 needs new development/tuning/holdout windows selected using source availability/coverage only, before content inspection.

All contestants receive the same raw warm-up history before scored intervals.

## v3.1 historical result status

Preserve all v3.1 artifacts and D-046 measured result as exploratory/audit evidence.

Observed preliminary pairwise evidence:
- CODE-STRONG: 12/13 holdout stories, 88 routes;
- FLY-BIO: 13/13 holdout stories, 67 routes;
- Code local p95 decision path was about 4.95× faster.

This is NOT the final LAB-001 result because:
- the old holdout has been exposed;
- v3.1 supplied structured derived features rather than raw news;
- Fly selection favored lower route fraction after equal recall;
- Luna High did not compete in the correct protocol/state order.

Do not retune or reinterpret v3.1 as v4 evidence.

## Current state boundary

LAB-001 is back in **S10 — LAB_READY**.

Allowed:
- finish/freeze v4 scientific protocol;
- inspect data availability/coverage without reading story outcomes;
- estimate Luna High token/call feasibility;
- freeze untouched split-selection rule;
- freeze gold-reference method;
- freeze Code/Fly/Luna constraints;
- freeze scoring transforms/stop criteria.

Not allowed yet:
- v4 benchmark claims;
- v4 holdout execution;
- selecting dates because they contain interesting stories;
- feeding referee-derived signals to contestants.

## Exact next action — Codex

Codex owns the next implementation/execution block.

1. Follow AGENTS.md mandatory startup.
2. Read CODEX_HANDOFF_V4.md and D-049.
3. Verify git clean and local main == origin/main.
4. Finish the remaining S10 technical freeze:
   - exact raw-feed boundary;
   - deterministic new-window selection algorithm;
   - warm-up/scored-window durations based on availability + Luna High feasibility only;
   - blind-gold construction/matching protocol;
   - CODE-v4 candidate family/tuning objective;
   - FLY-v4 sensory mapping/tuning grid;
   - exact Luna High prompt/schema/settings;
   - TimeScore/CostScore transforms;
   - continue/kill criteria.
5. Freeze the v4 protocol and transition through states sequentially.
6. Implement all three autonomous contestants against identical raw news.
7. Execute a NEW untouched holdout once only after S60.
8. Generate the final Qty/Quality/Time/Cost/Overall report for the owner.
9. Journal, tests, commit, push at every state checkpoint.

## Read next

- experiments/LAB-001-market-loom/CODEX_HANDOFF_V4.md
- experiments/LAB-001-market-loom/S10_RAW_NEWS_SIGNAL_ARENA_V4.md
- experiments/LAB-001-market-loom/raw_news_signal_arena_plan_v4.json
- DECISIONS.md — especially D-049
- journal/2026-10-02-s10-raw-news-arena-v4-redesign.md
- journal/2026-10-02-historical-core-v3-1-first-experiment-checkpoint.md
- results/historical-core-v3-1-local-holdout.json
- ROADMAP.md
- STATE_MACHINE.md
