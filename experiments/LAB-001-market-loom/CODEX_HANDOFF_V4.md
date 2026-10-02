# Codex Handoff — LAB-001 Raw-News Signal Arena v4

Repository:
- GitHub: Dreamfinal/LabFlyBain
- Local: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain

## Mandatory startup

Do not reconstruct state from this handoff or chat history.

Repository files are authoritative.

Read in order:
1. AGENTS.md
2. current_state.md
3. ROADMAP.md
4. STATE_MACHINE.md
5. LAB_CHARTER.md
6. DECISIONS.md
7. files/journal referenced by current_state.md
8. experiments/LAB-001-market-loom/S10_RAW_NEWS_SIGNAL_ARENA_V4.md
9. experiments/LAB-001-market-loom/raw_news_signal_arena_plan_v4.json

Then:
- inspect git status;
- inspect latest commit;
- git fetch origin;
- verify local main == origin/main before changing anything.

## Owner intent — do not reinterpret

The final LAB-001 test is:

CODE-STRONG-v4 vs FLY-BIO-v4 vs Luna High

All three must receive the SAME chronological RAW OLD NEWS.

They must NOT receive referee-generated signal intelligence.

The referee must not hand them:
- matrix candidates;
- topics/clusters;
- N/S/B;
- SignalScore;
- baseline;
- novelty/growth/acceleration;
- WATCH/SIGNAL labels.

Each boxer must observe ordinary news and independently decide:
- what is related;
- what normal/baseline means;
- what relation/matrix is forming;
- whether it is noise or signal;
- when to WATCH;
- when to SIGNAL.

This is the core scientific question.

## Superseded directions

D-049 supersedes the active execution direction of v3.1/D-048.

Specifically:
- do NOT continue the local Ollama/Gemma semantic baseline;
- do NOT substitute any local LLM for Luna High;
- do NOT treat the v3.1 2020-02-18 holdout as final evidence;
- do NOT reuse v3.1 route-minimization as the Fly-v4 objective.

Keep all older decisions/artifacts as audit history.

## Why the previous v3.1 result is not final

v3.1 produced real exploratory evidence:
- Fly 13/13 story recall, 67 routes;
- Code 12/13, 88 routes;
- Code was about 4.95x faster locally.

But v3.1:
- exposed its holdout;
- precomputed structured features for contestants;
- optimized routing partly toward fewer routes;
- did not implement the required Luna High baseline in the correct state order.

Therefore it cannot be the final raw-news arena.

## Active state

D-049 returns LAB-001 to:

S10 — LAB_READY / raw_news_arena_v4_design

This is a material protocol redesign.

Do not skip directly to holdout.

## Required v4 raw feed

Use historical GDELT for the first POC.

The feed may be bounded by a predeclared investment universe for tractability.

Preferred initial scope:
- the existing fixed ten-company universe;
- existing audited issuer surface guards may define feed admission;
- once admitted, pass raw record fields identically to all contestants.

Common referee fields may include only:
- stable record id;
- causal observed-at UTC;
- source/domain;
- headline/title if available;
- URL;
- same reproducibly available raw text/snippet if available.

No shared semantic/signal preprocessing.

Preserve duplicates/news repetition unless it is literally a duplicate ingestion of the same source record.
Contestants should decide internally how duplication matters.

## New untouched chronology

Do NOT use any v3.1 final windows:
- 2018-10-17;
- 2019-08-21;
- 2020-02-18.

Select new development/tuning/holdout windows by source coverage only.

Rules:
- never inspect story content to choose a date;
- deterministic selection rule/seed;
- freeze timestamps before reference construction;
- same raw-news warm-up for every contestant;
- holdout is opened once only after S60.

Exact warm-up/window lengths must be frozen in S10 after estimating Luna High token feasibility without inspecting story outcomes.

## Boxer 1 — CODE-STRONG-v4

Input: raw news only.

Code is allowed to create its own intelligence internally:
- tokenize/entity extraction;
- duplicate/near-duplicate handling;
- relation/co-occurrence/matrix discovery;
- historical baseline;
- N/S/B and the owner's simple SignalScore formula as an internal candidate strategy;
- sparse clustering/TF-IDF/MinHash;
- graph metrics;
- CUSUM/change detection;
- classical ML on development where appropriate.

No LLM inside Code.

All processing CPU/RAM counts toward Code cost.

Tune on development/tuning only.

Select for discovery performance, NOT simply fewest routes.

## Boxer 2 — FLY-BIO-v4

Input: the same raw news only.

Fly needs its own sensory front-end because LPLC2 does not understand text.

Requirements:
- sensory frontend is inside FLY contestant;
- deterministic and causal;
- no LLM/semantic model;
- do not reuse Code's discovered matrix/signal;
- map raw text/source/co-occurrence changes to sparse sensory channels;
- count sensory frontend + circuit CPU/RAM together.

Biological core:
- use pinned FlyWire FAFB v783 LPLC2→DNp01 topology.

Critical correction from v3.1:
- WATCH is first-class and must be preserved;
- do not optimize for minimum route count at equal recall;
- objective is discovery coverage + precision + relation quality + early detection.

Tune only development/tuning.
No holdout/per-entity fitting.

## Boxer 3 — Luna High

This is mandatory.

Model:
- Luna
- reasoning High

No local LLM substitute.

Input:
- same raw news records and chronology;
- no hidden referee features;
- no gold labels;
- no future data;
- no SEC/market outcome;
- tools/web off for benchmark.

Luna may maintain its own rolling state/memory generated from past raw news.
Count all calls/tokens/state replay in cost.

Freeze exact prompt/schema/settings before holdout.

## Common OUTPUT only

Same output schema does NOT mean same reasoning.

At each tick each contestant emits zero or more:
- WATCH or SIGNAL;
- own discovery id;
- own label;
- own entities/concepts;
- own relation/matrix description;
- evidence raw-record ids;
- confidence;
- first detection timestamp.

Do not require exact wording.

## Hidden gold

Build gold only for evaluation after windows are frozen and before holdout contestant outputs are inspected.

Gold represents real discoverable stories/relations:
- gold id;
- description;
- entities;
- relation/matrix;
- earliest observable time;
- supporting raw ids;
- last support time;
- INVESTIGATE or WRITE.

Gold is never input to contestants.

Luna High cannot be its own sole judge.

Use two independent blind high-reasoning reviews plus adjudication when possible.

## Scoring

Quantity:
- Recall = TP/(TP+FN)

Quality:
- Precision = TP/(TP+FP)
- MatrixMatchQuality = 0..1 relation/entity/evidence quality on matched discoveries

Tie quantity and quality:

F2 = 5PR/(4P+R)

DiscoveryScore = 100 * F2 * MatrixMatchQuality

This prevents:
- alerting everything to win Qty;
- over-filtering to win Precision;
- vague/incorrect relations from scoring like correct matrices.

Time:
- median/p90 detection delay from earliest observable gold time;
- percent found within 15/30/60 min;
- wall/CPU/p50/p95 tick latency.

Cost:
Luna:
- calls/tokens/billed cost.

Code:
- CPU seconds/peak RSS/RAM-seconds.

Fly:
- sensory+circuit CPU seconds/peak RSS/RAM-seconds.

Also report cost per true discovery.

Owner-facing composite, frozen before holdout:
- DiscoveryScore 70%
- TimeScore 15%
- CostScore 15%

Raw metrics are authoritative.
Freeze TimeScore transform and CostScore conversion before holdout.
Run sensitivity analysis on final weights.

## State progression you must follow

S10:
- finish/freeze exact feed boundary;
- exact new window selection algorithm;
- warm-up duration;
- gold protocol/matcher;
- Code-v4 candidate family;
- Fly-v4 sensory mapping/tuning grid;
- Luna High prompt/runtime/schema;
- TimeScore and CostScore transformations;
- stop/continue criteria.

S20:
- implement raw feed/replay only.

S30:
- build/freeze blind gold and validate no leakage.

S40:
- implement/tune/freeze Code-v4 and Luna High using development/tuning only.

S50:
- implement/tune/freeze Fly-v4.

S60:
- dry-run all three on non-holdout data;
- prove identical raw input ids/timestamps and measurement instrumentation.

S70:
- execute untouched holdout once.

S80:
- calculate Qty/Quality/Discovery/Time/Cost/Overall; no retuning.

S90:
- record owner decision.

## Final owner report

Produce a simple table plus detailed appendix.

For each boxer report:
- gold signals found / total;
- Recall;
- Precision;
- MatrixMatchQuality;
- DiscoveryScore;
- misses;
- false discoveries;
- median/p90 detection delay;
- percent caught within 15/30/60 min;
- compute latency;
- CPU/RAM or Luna tokens/calls/USD;
- cost per true discovery;
- TimeScore;
- CostScore;
- OverallScore.

Then explain:
- who found the most real signals;
- who found the right relations most accurately;
- who was fastest;
- who was cheapest;
- whether Fly adds real value over strong Code;
- whether Luna's extra semantic capability justifies its cost;
- whether results are robust to score-weight sensitivity.

## Completion discipline

At every transition:
- journal evidence;
- append decisions;
- update current_state;
- tests/checks;
- commit/push;
- verify local main == origin/main;
- verify clean tree.

Do not broaden scope to prospective HN/social until v4 historical arena reaches a decision.
