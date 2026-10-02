# LAB-001 — Protocol v3.1 Historical Core POC

Status: frozen under D-040 after owner-directed simplification D-039.
Protocol version: 3.1-historical-core.

## Purpose

Start the experiment now using historical GDELT news already compatible with the lab's causal 15-minute observation clock.

Question:

> Can cheap Code or Fly temporal detectors discover which parts of a historical investment-news stream deserve expensive editorial attention, without using SEC/future labels to decide where they look?

This is a core POC, not the final production architecture.

## Scope

Phase A now:
- historical GDELT news only;
- fixed ten-issuer universe;
- three fixed historical replay windows;
- blind editorial reference independent of detector output;
- Code vs Fly vs LLM-everything vs Code->LLM vs Fly->LLM.

Deferred Phase B:
- Hacker News / social-community leg;
- prospective collection;
- 24-hour collector shakedown;
- 28-day prospective epoch.

Phase B must not block Phase A.

## Source

GDELT GKG 15-minute files only.

Reuse:
- D-014 guarded issuer matcher;
- existing GDELT cache;
- source ZIP hashes/provenance;
- Protocol-v3 GDELT text sidecars where useful.

SEC 302 remains hidden auxiliary evaluation only:
- not input;
- not candidate selection;
- not reference truth.

## Historical replay windows

Dates were chosen only from local GDELT cache coverage by year, before inspecting detector outputs or editorial labels.

All windows are UTC and half-open.

Development:
- replay: 2018-10-17 16:00 to 2018-10-18 00:00
- feature warm-up source start: 2018-10-17 14:00

Tuning:
- replay: 2019-08-21 16:00 to 2019-08-22 00:00
- feature warm-up source start: 2019-08-21 14:00

Holdout:
- replay: 2020-02-18 16:00 to 2020-02-19 00:00
- feature warm-up source start: 2020-02-18 14:00

Each replay window:
- 8 hours;
- 32 decision ticks per issuer;
- 10 issuers;
- 320 entity-ticks.

Total:
- 960 entity-ticks across three chronological splits.

No date/window replacement is allowed after freeze because of news content, labels, or model results.

## Candidate unit

Every frozen issuer x every 15-minute replay tick exists.

No SEC event, story label, detector output, market return, or future record creates/deletes a candidate tick.

Active tick:
- at least one included GDELT record in trailing 60 minutes.

Cheap detectors process all ticks.
LLM paths process active ticks only.

## Frozen universe

INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU.

No replacement.

## Frozen cheap feature schema

Use the already-tested six causal Protocol-v2 temporal primitives, now on the unconditional historical stream grid:

1. log_mentions_15m
2. log_mentions_60m
3. growth_15m
4. acceleration_15m
5. log_unique_sources_60m
6. source_growth_60m

Feature warm-up:
- 8 prior 15-minute bins = 120 minutes.

Scaling:
- fit median/MAD on development only;
- denominator max(1.482602218505602 * MAD, 0.25);
- clip [-8, 8].

Cheap models receive only pseudonymous entity id + numeric history.

## Blind reference

Reference selection is fixed before detector execution.

Review units:
- each issuer x replay window;
- 10 units per split;
- 30 total.

Reference editor sees only GDELT records for that issuer in:
- replay window;
- plus up to 60 minutes before the replay start for continuity.

Reference editor does not see:
- Code/Fly outputs or scores;
- SEC anchors;
- market prices/returns;
- future records after the replay window.

Output zero or more stories:
- INVESTIGATE or WRITE;
- earliest_investigable_tick_utc;
- last_support_tick_utc;
- supporting record ids;
- short rationale.

Primary positive = INVESTIGATE or WRITE.

Reference labels must be completed before tuning/holdout detector results are inspected.

Holdout reference labels remain hidden from training/tuning logic.

## Comparators

CODE-CUSUM:
- deterministic stateful change detector over 8-tick x 6-feature history.

CODE-HGB:
- HistGradientBoostingClassifier over flattened 8 x 6 history;
- trained development only.

CODE-STRONG:
- selected on tuning by highest reference-story recall;
- ties lower route fraction, then lower p95 latency.

FLY-BIO:
- same LPLC2/GF abstraction as prior protocols;
- activity: mentions 15m/60m;
- growth: growth_15m;
- acceleration: acceleration_15m;
- source spread: unique sources/source growth;
- topology not label-trained;
- only global gains/decay/normalization/WATCH/ROUTE thresholds tunable.

EDITOR-LLM:
- same semantic model/package for every semantic path;
- receives entity identity + causal GDELT titles/URLs/sources from trailing 60m;
- output IGNORE / INVESTIGATE / WRITE.

LLM-EVERYTHING:
- EDITOR-LLM on every active tick.

CODE->LLM:
- EDITOR-LLM on CODE-STRONG ROUTE ticks.

FLY->LLM:
- EDITOR-LLM on FLY-BIO ROUTE ticks.

## Route-story match

A route credits a story for the same issuer from:
- 30 minutes before earliest_investigable_tick
through
- 60 minutes after last_support_tick.

One route credits at most one story.

## Metrics

Quality:
- reference_story_recall;
- WRITE_story_recall;
- route_reference_yield;
- missed_story_count;
- route fraction;
- negative routes per 100 active ticks;
- first-route offset.

Time:
- p50/p95 local decision latency;
- ticks/sec;
- LLM latency.

Cost:
- process CPU;
- peak RSS;
- LLM calls/tokens/billed cost;
- LLM call reduction versus LLM-everything.

## POC gates

Fly local viability:
- holdout reference-story recall >= 0.70;
- recall loss versus CODE-STRONG <= 0.10.

Hybrid usefulness:
- LLM calls or billed cost reduced >= 30% versus LLM-everything;
- reference-story recall loss versus LLM-everything <= 0.10.

Fly-specific continuation additionally needs at least one versus CODE->LLM:
- >=10% fewer LLM calls/cost; or
- >=5 percentage points higher story recall; or
- >=20% lower prefilter p95 latency;
while recall is no more than 10 percentage points below CODE->LLM.

Kill:
- if CODE-STRONG dominates FLY-BIO on Quality/Time/Cost and CODE->LLM meets/beats FLY->LLM, stop harder FlyBrain expansion.

Inconclusive:
- fewer than 6 holdout reference stories across fewer than 3 issuers;
- irreparable missing GDELT bins in a replay window;
- reference leakage.

## State/evidence rules

No model tuning on holdout.
No post-hoc date replacement.
No SEC-conditioned windows.
No future data in features.
No social/HN requirement for this core POC.

The goal is to obtain a real first result quickly. Phase B social validation is considered only after this historical core POC produces evidence.
