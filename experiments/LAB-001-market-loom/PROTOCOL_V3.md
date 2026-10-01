# LAB-001 — Protocol v3: Stream-First Signal Routing

Status: frozen under D-036
State transition on freeze: S10 LAB_READY -> S20 EXPERIMENT_LOCKED
Protocol version: 3.0-stream-first
Owner-intent parent: D-035

## 1. Research question

Can a cheap stream-first Code or Fly detector continuously scan causal investment-information activity and decide where expensive semantic/editorial AI attention should go, while preserving useful-story recall and improving the Cost-Time-Quality tradeoff?

This is not an SEC-event-recognition benchmark. The detector must discover salience from the observed stream itself.

## 2. Business role

free stream collectors
-> deterministic normalization and entity association
-> 15-minute entity stream
-> Code or Fly cheap detector
-> IGNORE / WATCH / ROUTE
-> same downstream semantic editor for routed ticks
-> investigate / write decision

The cheap detector does not write articles and does not receive hidden labels, future market outcomes, or future source records.

## 3. Source contract

Owner hard gates:
1. investment relevance;
2. mandatory source/API/license-access fee = USD 0.

### 3.1 News leg — GDELT GKG

Reuse the existing GDELT 15-minute GKG acquisition, provenance, D-014 guarded issuer surface matcher, cache, exact-dedup primitives, and sidecar acceleration where compatible.

Causal clock: the GDELT observation/file-availability clock already accepted by the lab at 15-minute cadence.

### 3.2 Community leg — Hacker News official Firebase API

Protocol v3 selects Hacker News as the minimum viable community leg.

Reasons:
- the official API exposes public near-real-time items;
- no API authentication is required;
- the official documentation states there is currently no rate limit;
- items expose stable ids, author, item creation time, type, title/text/url fields;
- the max-item endpoint permits complete forward collection of newly allocated item ids.

Scientific restriction: historical Hacker News snapshots are NOT used for the primary v3 benchmark because the API returns current item state rather than a versioned historical content snapshot. Protocol v3 therefore captures Hacker News prospectively and stores first-observed content plus first-observed UTC time.

Allowed HN fields for detector construction:
- item id;
- first_observed_at_utc;
- item creation time for audit only;
- item type;
- author id;
- title/text/url as first observed;
- parent id for audit;
- dead/deleted state as observed.

Prohibited HN detector inputs:
- current/final score;
- descendants/comment count;
- front-page/top/best rank;
- any field fetched later and backfilled into an earlier detector tick.

Collection rule:
- poll maxitem at <=60-second cadence;
- fetch every newly allocated id range;
- retry transient holes for up to 10 minutes;
- preserve first observed payload for causal replay;
- later edits/deletions may be recorded as audit events but must not rewrite the earlier causal payload.

### 3.3 Official/primary leg — SEC EDGAR

The existing 302 acquired SEC current-report candidates are hidden auxiliary evaluation anchors only in Protocol v3.

SEC is:
- not detector input;
- not candidate construction;
- not stream-region selection;
- not the definition of editorial worthiness.

SEC may answer auxiliary questions after routing is frozen, such as whether a useful route appeared before/around an official filing.

### 3.4 Bounded source discovery decision

Stocktwits is not selected for Protocol v3 because new API registrations are currently closed and business API access is presented as Enterprise access.

Bluesky/AT Protocol remains a future fallback. Its public stream/archive is technically interesting, but full-network replay without server-side investment-content filtering creates a larger acquisition surface than needed for this bounded POC.

No additional social-source search is authorized for Protocol v3.

Source-documentation evidence frozen for this choice:
- Hacker News official API: https://github.com/HackerNews/API
- Stocktwits developer registration status: https://api.stocktwits.com/developers
- Bluesky Jetstream reference: https://github.com/bluesky-social/jetstream

These references document access mechanics, not a claim that all downstream content rights are transferred. The POC must preserve source provenance and comply with the applicable source/site terms.

## 4. Prospective collection epoch

Protocol v3 uses a prospective 28-day scientific collection.

Before T0:
1. implement both collectors;
2. run a 24-hour shakedown that is excluded from all scientific splits;
3. require schema/integrity checks to pass;
4. write and commit collection_epoch_v3.json before any reference labeling or model fitting.

T0 is the first 00:00 UTC after the successful shakedown checkpoint.

Fixed split relative to T0:
- development: days 1-10;
- tuning: days 11-18;
- holdout: days 19-28.

No date may be replaced because it is quiet, inconvenient, or contains an observed result.

If source-integrity or reference-sufficiency gates fail, the POC is inconclusive and returns to S10. The collection window is not extended post hoc.

## 5. Entity universe

Reuse the ten D-014/D-016 pilot issuers unchanged:
INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU.

Reasons:
- the registry and ambiguity guards already exist;
- changing the universe is not needed to test the stream-first routing thesis;
- no post-hoc issuer replacement is allowed.

HN entity association must reuse the same hand-reviewed alias/guard intent as D-014, adapted only to first-observed title/text/url surfaces. Ticker-only ambiguous matches remain fail-closed.

## 6. Stream-first candidate unit

The scientific candidate grid is entity x 15-minute decision tick.

For every one of the ten entities, every 15-minute tick in the 28-day epoch exists whether or not any source record appears.

Definitions:
- current tick records: records first observable since the prior tick and no later than the current tick;
- active tick: at least one matched record exists in the trailing 60 minutes;
- inactive tick: no matched record exists in the trailing 60 minutes.

Cheap detectors process all ticks, including zeros.

LLM paths are eligible to run only on active ticks. This active gate is deterministic, stream-derived, identical for all LLM paths, and independent of hidden labels and detector scores.

No SEC event, editorial label, future price move, future article, or detector output may create, delete, or select candidate ticks.

## 7. Record normalization and dedup

Each normalized record contains:
- source_class: news or community;
- source_record_id;
- first_observed_at_utc;
- entity_id;
- namespaced origin_id;
- normalized text surface;
- canonical content hash;
- provenance pointer.

Origin identity:
- GDELT: publisher/source common name when present;
- HN: namespaced author id when present;
- blank origins never create a fake independent origin.

Exact duplicate text keeps the earliest causal copy for duplicate counting while retaining provenance links to later copies.

Near-duplicate clustering reuses the deterministic text-cluster primitive already present in the repository. It is used only for causal features, never to select which ticks receive reference labels.

## 8. Frozen causal feature schema

Decision cadence: 15 minutes.
Model-visible history: current tick plus previous seven ticks.
Scaling: development-only per-feature median/MAD, denominator max(1.482602218505602*MAD, 0.25), clip [-8, 8].

Features:
1. log_mentions_15m = log1p(all matched records in current 15m)
2. log_mentions_60m = log1p(all matched records in trailing 60m)
3. growth_15m = log1p(current_15m) - log1p(previous_45m / 3)
4. acceleration_15m = growth_15m(t) - growth_15m(t-1)
5. log_unique_origins_60m = log1p(distinct nonblank namespaced origins in trailing 60m)
6. origin_growth_60m = log1p(origins_current_60m) - log1p(origins_previous_nonoverlap_60m)
7. log_news_mentions_60m = log1p(GDELT matched records in trailing 60m)
8. log_community_mentions_60m = log1p(HN matched records in trailing 60m)
9. cross_leg_count_60m = number of active source classes in trailing 60m, in {0,1,2}
10. duplicate_ratio_60m = 1 - unique_text_clusters_60m / max(mentions_60m,1)
11. novelty_ratio_60m = fraction of current-60m clusters unseen in the prior 24h for the entity
12. silence_fraction_24h = fraction of 15-minute bins in trailing 24h with zero matched records

The cheap detectors receive only scaled numeric history plus pseudonymous entity id. They do not receive ticker/company names or raw text.

## 9. Cheap-detector states

Both Code and Fly emit exactly:
- IGNORE;
- WATCH;
- ROUTE.

Only ROUTE invokes the downstream semantic editor in hybrid systems.
WATCH is an internal cheap-detector state and never invokes the LLM by itself.

No semantic-call cooldown is used in the benchmark. Repeated routes are measured as route burden rather than hidden by a downstream suppression rule.

## 10. Blind independent reference protocol

Reference selection is independent of detector output.

Reference universe:
- every entity-day in all three fixed splits;
- 10 entities x 28 days = 280 entity-day review units.

A review unit is selected solely by entity registry and calendar membership. Quiet days are still part of the universe.

### 10.1 Reference evidence

The reference editor receives:
- all normalized GDELT/HN records for that entity-day;
- up to 2 hours of causal context before and after the day boundary only to resolve cross-midnight story continuity;
- timestamps, source class, origin, text/title/url surface and provenance id.

The reference editor does NOT receive:
- Code/Fly score/state/threshold/output;
- LLM-everything output;
- SEC anchors;
- market prices/returns;
- future days outside the fixed context window.

### 10.2 Reference output

For each real story worth editorial attention, output:
- reference_story_id;
- entity_id;
- label: INVESTIGATE or WRITE;
- earliest_investigable_tick_utc, quantized to the first 15-minute tick at which the available stream evidence justified escalation;
- last_support_tick_utc;
- supporting source_record_ids;
- short rationale for audit only.

INVESTIGATE means an expensive editor should inspect/verify it.
WRITE means the observed evidence supports a publishable investment-news story subject to normal verification.

Primary positive reference = INVESTIGATE or WRITE.
WRITE-only recall is a secondary metric.

### 10.3 Blind review process

Reference judge A:
- model: gpt-5.6-sol;
- reasoning effort: high;
- tools/web: off;
- detector outputs: hidden.

Reference judge B:
- a second independent gpt-5.6-sol high-reasoning pass;
- no access to judge A output;
- same evidence and rubric.

Adjudication is required when:
- one pass finds a story the other does not;
- INVESTIGATE vs WRITE differs;
- earliest_investigable_tick differs by more than 30 minutes.

Adjudication target is the owner/editor or a separately pinned high-reasoning adjudicator. The adjudicator sees raw evidence and the two reference proposals, never detector outputs.

Holdout reference labels must remain inaccessible to training/tuning code until S80 analysis. A committed manifest may expose only hashes and aggregate sufficiency counts before then.

SEC 302 anchors are evaluated separately and cannot alter these labels.

## 11. Comparator definitions

### 11.1 CODE-CUSUM

A deterministic stateful change detector over the frozen 12-feature history.
Tunable only on development/tuning:
- CUSUM threshold;
- activity/growth/source/novelty arm weights;
- WATCH threshold;
- ROUTE threshold.

### 11.2 CODE-HGB

HistGradientBoostingClassifier over flattened 8-tick x 12-feature history.

Frozen grid:
- max_iter: 100, 200;
- learning_rate: 0.03, 0.10;
- max_leaf_nodes: 7, 15;
- l2_regularization: 0.0, 1.0.

Training labels come only from development reference stories mapped to causal ticks.
Hyperparameter/route-threshold selection uses tuning only.

### 11.3 CODE-STRONG

CODE-STRONG is whichever of CODE-CUSUM or CODE-HGB achieves the best pre-frozen tuning operating point:
1. satisfy reference-story recall >= 0.90 if possible;
2. among satisfying variants, minimize ROUTE fraction on active ticks;
3. tie: higher WRITE recall;
4. tie: lower p95 decision latency;
5. tie: lower measured compute.

If no code variant reaches 0.90 tuning recall, select highest recall and mark the target-recall gate failed.

### 11.4 FLY-BIO

FLY-BIO remains a connectome-constrained LPLC2 -> Giant Fiber abstraction, not a whole-brain simulation.

Four functional arms:
- Activity: log_mentions_15m, log_mentions_60m
- Growth/acceleration: growth_15m, acceleration_15m
- Source spread: log_unique_origins_60m, origin_growth_60m, cross_leg_count_60m
- Novelty: novelty_ratio_60m and inverse duplicate pressure

Opponent/inhibitory signals:
- negative growth/contraction;
- duplicate_ratio_60m;
- increasing silence_fraction_24h;
- loss of origin breadth.

Architecture:
- half-wave rectification;
- opponent inhibition;
- divisive normalization;
- state decay;
- integrate-and-fire-style WATCH/ROUTE thresholds;
- relative LPLC2 -> GF topology/weights from the preserved FlyWire v783 path when frozen at S50.

Topology is not learned from market labels.

Allowed tuning parameters only:
- global excitatory gain;
- global inhibitory gain;
- state decay;
- normalization constant;
- WATCH threshold;
- ROUTE threshold.

No per-issuer parameters.

### 11.5 EDITOR-LLM

Downstream semantic model:
- model: gpt-5.6-luna;
- reasoning effort: medium;
- tools/web: off.

At an eligible tick it receives:
- actual entity identity;
- all causal normalized records from the trailing 60 minutes;
- timestamps, source class and origin;
- no future records;
- no SEC/reference labels;
- no market prices/returns.

Output:
- IGNORE;
- INVESTIGATE;
- WRITE.

Input packaging/dedup/truncation must be identical for all LLM paths and frozen before S40.

### 11.6 LLM-EVERYTHING

Run EDITOR-LLM on every active tick.
This is the expensive semantic reference path, not the hidden ground truth.

### 11.7 CODE -> LLM

Run EDITOR-LLM only on CODE-STRONG ROUTE ticks.

### 11.8 FLY -> LLM

Run EDITOR-LLM only on FLY-BIO ROUTE ticks.

The same EDITOR-LLM prompt, model, causal evidence package, and output parser are mandatory for all three semantic paths.

## 12. Story-route matching

A detector receives credit for a reference story when a ROUTE for the same entity occurs from 30 minutes before earliest_investigable_tick through 60 minutes after last_support_tick.

A route may credit at most one reference story.
When story windows overlap, assign the route to the unmatched story with nearest earliest_investigable_tick; ties go to the earlier story.

First-route offset is measured against earliest_investigable_tick.

Routes outside any reference-story window are reference-negative route burden.

## 13. Frozen metrics

### Quality
- reference_story_recall;
- WRITE_story_recall;
- missed_story_count;
- route_reference_yield;
- active_tick_route_fraction;
- reference_negative_routes_per_1000_active_ticks;
- duplicate_routes_per_recalled_story;
- median_first_route_offset_minutes.

### Time
- p50 cheap-decision latency ms;
- p95 cheap-decision latency ms;
- ticks per second;
- p50/p95 semantic-call latency;
- end-to-end first useful route latency.

### Cost
- process CPU time;
- peak RSS;
- cheap compute per 1000 entity ticks;
- LLM request count;
- LLM input/output/reasoning tokens;
- billed LLM USD;
- LLM calls and cost per 1000 active ticks;
- projected daily routing cost using measured active-tick rate.

### Auxiliary
- SEC-anchor coverage and first-route lead/lag;
- news-only versus news+community feature ablation on development/tuning only, never used to alter the holdout contract.

## 14. Tuning and holdout firewall

Development:
- collector/feature diagnostics;
- fit scaler;
- train CODE-HGB;
- development-only debugging.

Tuning:
- select CODE-STRONG;
- select Code thresholds;
- tune only the permitted global Fly parameters;
- validate fixed EDITOR-LLM schema;
- choose the single frozen operating point per system.

Holdout:
- no fitting;
- no threshold changes;
- no prompt changes;
- no feature changes;
- no issuer replacement;
- no source replacement;
- no record deletion based on outcomes;
- no performance inspection before S70 execution completes.

Reference-judge prompts are frozen before reference labeling begins.

## 15. Source/data integrity gates

Before S20 -> S30:
- both collectors pass schema/provenance validation;
- no split date is replaced;
- GDELT missing-bin fraction across the 28-day epoch <= 1%;
- no HN collector outage longer than 60 consecutive minutes;
- HN first-observed payloads are immutable in the replay store;
- all entity-tick grids are complete and monotonic;
- holdout reference contains at least 20 INVESTIGATE-or-WRITE stories across at least 5 issuers.

If any gate fails: result = inconclusive, return to S10, no FlyBrain success/failure verdict.

## 16. Frozen operating-point rule

For Code and Fly, tuning chooses the ROUTE threshold that:
1. achieves reference_story_recall >= 0.90 when possible;
2. minimizes active_tick_route_fraction;
3. tie: higher WRITE_story_recall;
4. tie: earlier median_first_route_offset;
5. tie: lower p95 local latency.

WATCH threshold is the highest threshold below ROUTE that preserves monotonic IGNORE < WATCH < ROUTE state ordering and is tuned only on development/tuning.

## 17. Numeric continuation / kill criteria

### 17.1 FLY-BIO local quality floor

Fly-specific continuation requires:
- holdout reference_story_recall >= 0.80; and
- recall loss versus CODE-STRONG <= 0.05.

### 17.2 Any cheap-filter hybrid versus LLM-EVERYTHING

A hybrid is operationally useful only if:
- LLM request count or billed cost is reduced by >= 40%; and
- reference_story_recall loss versus LLM-EVERYTHING <= 0.05; and
- median first useful route is no more than 15 minutes later than LLM-EVERYTHING.

### 17.3 Fly hybrid versus code hybrid

Continued fly-specific investment additionally requires FLY -> LLM to have at least one material advantage over CODE -> LLM:
- >= 10% fewer LLM calls or billed LLM cost; OR
- >= 5 percentage points higher reference_story_recall; OR
- >= 20% lower cheap-prefilter p95 latency;

while FLY -> LLM reference_story_recall is no more than 5 percentage points below CODE -> LLM.

### 17.4 Kill rule

Stop expansion into harder FlyBrain labs when:
- CODE-STRONG Pareto-dominates FLY-BIO on measured Quality, Time and Cost; and
- CODE -> LLM meets or beats FLY -> LLM under the frozen tolerances above.

A negative result is a successful lab outcome.

### 17.5 Inconclusive rule

Do not issue a fly verdict if the source/data sufficiency gates fail or holdout contains fewer than 20 positive reference stories across fewer than 5 issuers.

## 18. Statistics

Report:
- exact counts;
- point estimates;
- 95% bootstrap confidence intervals where defined;
- paired bootstrap differences by entity-day/reference story where appropriate;
- fixed bootstrap seed 20261002.

No significance test may replace the frozen business thresholds.

## 19. Cost fairness

Measure, do not assume:
- wall time;
- process CPU time;
- peak RSS;
- model latency;
- token usage;
- billed USD when available.

Cheap-detector startup/preprocessing cost must be reported separately from steady-state per-tick cost.

Common deterministic normalization/entity matching is shared infrastructure and reported once, not charged selectively to one detector.

## 20. Prohibited actions

Protocol v3 explicitly prohibits:
- SEC-conditioned candidate selection;
- matched-negative episode sampling as the main universe;
- using source-observable SEC events to decide what is evaluated;
- detector-output-driven reference labeling;
- future market returns as detector input;
- HN score/rank/descendant counts as historical detector features;
- historical HN current-state snapshots pretending to be causal old snapshots;
- open-ended social-source research;
- post-hoc issuer/date replacement;
- Protocol v2 benchmark execution.

## 21. State consequence

With this protocol and frozen_config_v3.json committed under D-036, the S10 exit gate is satisfied:
- hypothesis frozen;
- candidate/data plan frozen;
- bounded source roles frozen;
- independent reference protocol frozen;
- competitors frozen;
- causal features frozen;
- chronological split rule frozen;
- Cost-Time-Quality metrics frozen;
- leakage/fairness rules frozen;
- numeric go/no-go/kill criteria frozen.

LAB-001 may enter S20 only for implementation/acquisition of this protocol.

No training, tuning, benchmark, holdout performance inspection, or FlyBrain verdict is authorized in S20.
