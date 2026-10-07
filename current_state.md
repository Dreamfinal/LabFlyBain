---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d103_no_oracle_news_value_replan_unfrozen
last_updated: 2026-10-07
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 remains S10 / LAB_READY / UNFROZEN. A5 remains archived at S99.**

D-101 remains accepted independent evidence: the 1,200-second live source-health
run passes the local >=0.99 connected-coverage proposal, deterministic replay is
reproducible, but clustering quality remains below proposal and the sealed
two-issuer primary reference is empty.

D-102 changes the LAB-002 execution strategy without resetting prior evidence:

> **Live tests the pipe. Historical sealed replay tests the brain.**

D-103 adds the owner-corrected product boundary without undoing D-102:

> **Code/Fly must decide what deserves LLM attention from cheap causal evidence
> themselves. No LLM, pretrained semantic embedding, or answer-like News Value
> score may pre-read the stream before the radar decision.**

News Value theory is hidden teacher/evaluation truth. It guides
ROUTE/WATCH/IGNORE judging and failure diagnosis, but it is not a runtime
contestant input. Code and Fly must receive the same evidence-only encoding.

## D-102 strategy

Primary scientific source candidate:
**Bluesky Jetstream v2 sealed archive**.

Historical scientific semantics:
- replay one bounded sealed sequence range;
- event order/resume identity = Jetstream monotonic sequence;
- first-observed causal story time = archived witnessedAt;
- time / legacy time_us = provider/display metadata only;
- local replay/download time = compute-cost measurement only;
- no mutable current AppView response or future hydration;
- strict prefix causality: state at sequence N can use only events at or before N.

Live Jetstream remains a separate health/mechanics lane for availability,
reconnect/resume and storage behavior. D-101 already provides one bounded
99.8222% local health PASS. Live windows no longer need to contain reference
stories for LAB-002 to progress.

## First historical feasibility window

D-102 proposes one deterministic recent **fully sealed 48-hour** development
window.

Before semantic labels are opened:
1. pin the archive sealed tip and source/version;
2. set the end to the latest fully sealed witness boundary available at declaration;
3. set the start to end minus 48 hours;
4. resolve and pin the historical sequence bounds;
5. pin planner responses/filters/hashes.

Do not inspect several windows and choose a news-rich one.

Once opened, the D-102 48-hour window is permanently development-only and can
never be reused as locked evaluation.

Historical replay may run faster than real time. All temporal logic must use the
historical causal clock, not CPU wall time.

## Why the replan is necessary

D-101's live experiment is valid but has:
- 28,757 scored English cards;
- **0 primary cards** from the two sealed issuer DIDs;
- **0 primary ROUTE stories**;
- global conservative pair precision **0.8413685602720745 < 0.90**.

Waiting for another live interval can therefore spend wall-clock time without
creating a scientific denominator. Historical replay removes that dependency
while preserving causality.

D-101 clustering/reference failures are not erased. They become development
inputs for the new historical design.

## Reference-supply rule

Before labels on the fixed historical window, compare predeclared business
surfaces using metadata/workload only, for example:
- official issuer DIDs;
- predeclared financial/news source DIDs;
- vetted issuer-owned disclosure endpoints;
- separately reported third-party residual.

Allowed selection evidence:
event/card volume, distinct DIDs, link/no-link/revision counts, storage/replay
volume and other deterministic metadata.

Forbidden for surface/window selection:
ROUTE labels, story quality, clustering score, Code/Fly output or future outcomes.

The goal is the smallest business-relevant reproducible surface with practical
review workload and plausible >=30 unique ROUTE stories in a fixed duration.

## Quality discipline

Do not run another pair-precision-only tuning loop on previously labeled data.

On the new historical development window measure jointly:
- within-cluster pair precision, proposal >=0.90;
- reference-story fragmentation, proposal <=0.20;
- scoped story coverage;
- actual reference/adjudication workload;
- unique ROUTE-story supply.

High precision obtained by making nearly every item a singleton is not sufficient.

## Exact next action

Stay in **S10 / UNFROZEN**.

1. Validate public zero-dollar Jetstream v2 sealed-archive snapshot access on a
   small bounded historical slice.
2. Implement/prove deterministic sequence-bounded snapshot replay and hash
   reproducibility separately from the existing live collector.
3. Declare and pin the deterministic recent-48h witness/sequence window before
   semantic labels.
4. Materialize that fixed 48h development-only historical window.
5. Run label-free business-surface supply sizing.
6. Predeclare structural clustering repairs **plus** the evidence-only sensory
   encoder candidate and hidden News Value judging rubric.
7. Build a blind scoped reference story set with independent story IDs, causal
   route times, and hidden News Value reason tags.
8. Measure pair precision + story fragmentation/coverage + ROUTE supply +
   reference workload.
9. Request independent freeze-readiness review.

Do not implement/tune Code or Fly, run a benchmark, open locked evaluation,
lower gates, choose a news-rich historical window, use paid historical APIs,
expand sources, freeze Protocol V1, enter S20, retune A5, or introduce any
LLM/pretrained semantic embedding/answer-like editorial score before radar output.

## Authoritative evidence for next startup

- [D-103 no-oracle News Value replan](experiments/LAB-002-social-news-radar/S10_NEWS_VALUE_NO_ORACLE_REPLAN_D103.md)
- [D-103 machine-readable plan](experiments/LAB-002-social-news-radar/news-value-no-oracle-plan-d103.json)
- [D-103 journal](journal/2026-10-07-d103-news-value-no-oracle-replan.md)
- [D-103 checkpoint](experiments/LAB-002-social-news-radar/manifests/d103-news-value-no-oracle-replan/checkpoint.json)
- [D-102 historical replay plan](experiments/LAB-002-social-news-radar/S10_HISTORICAL_REPLAY_PLAN_D102.md)
- [D-102 machine-readable plan](experiments/LAB-002-social-news-radar/historical-replay-plan-d102.json)
- [D-102 journal](journal/2026-10-07-d102-historical-replay-first-replan.md)
- [D-102 checkpoint](experiments/LAB-002-social-news-radar/manifests/d102-historical-replay-replan/checkpoint.json)
- [Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)
- [D-101 review](experiments/LAB-002-social-news-radar/S10_REVIEW_D101.md)

Unrelated untracked docs/, translations/, third_party/ and
journal/2026-10-06-s40-b5-technical-vr-smoke.md remain outside LAB-002 D-102 and
must not be staged or modified.
