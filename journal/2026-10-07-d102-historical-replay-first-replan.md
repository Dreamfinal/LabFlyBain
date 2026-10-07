# D-102 — LAB-002 historical-replay-first replan

Date: 2026-10-07, Asia/Bangkok.
Base: df79f0d7b588dea4c88cbb5e4e73b310267abea4 (D-101).
State before/after: **S10 / LAB_READY / UNFROZEN**.
A5 remains S99 archived.

## Intent

Owner challenged the prospective-first strategy after D-101 produced a valid
20-minute source-health run but zero primary cards and zero primary ROUTE stories.
The scientific question does not require waiting for future social activity if
historical first-observed order can be reconstructed causally.

D-102 therefore replans LAB-002 around historical sealed replay while preserving
all D-094 through D-101 evidence.

## Repository startup

Repository source of truth was read before edits:
- current_state.md;
- ROADMAP.md;
- STATE_MACHINE.md;
- LAB_CHARTER.md;
- HANDOFF_PROTOCOL.md;
- D-101 review.

At start:
- HEAD = origin/main =
  df79f0d7b588dea4c88cbb5e4e73b310267abea4;
- divergence = 0/0;
- unrelated untracked docs/, translations/, third_party/ and VR smoke journal
  were present and excluded.

## Fresh 2026 source verification

Official current Jetstream documentation was checked before changing strategy.

Jetstream v2 provides:
- a full-network sealed archive;
- monotonic per-event sequence/cursor values;
- witness timestamps;
- network.bsky.jetstream.planSnapshot for bounded sealed-history planning;
- sequence-bounded snapshot replay;
- client options equivalent to afterSeq / beforeSeq / snapshotOnly;
- archive replay that can be filtered and folded causally.

The websocket live lookback remains bounded (documented default 36h), so a
48-hour scientific backtest must use the sealed archive path rather than
pretending the live websocket is a complete 48-hour history.

Official references:
- https://github.com/bluesky-social/jetstream/blob/main/docs/README.md
- https://github.com/bluesky-social/jetstream/blob/main/options.go

Public zero-dollar usability is still an S10 verification item before freeze;
documentation capability alone is not treated as an access/cost proof.

## Durable strategy change

Old default:
prospective live capture -> wait for useful activity -> reference -> quality test.

D-102 default:
sealed historical archive -> causal replay -> reference -> quality test.

Live capture remains valuable, but only as a source-health/mechanics lane unless
a later protocol explicitly needs prospective first-observed evidence.

The new shorthand is:

> Live tests the pipe. Historical replay tests the brain.

## Causal semantics

Historical replay cannot use local download time as story time.

D-102 candidate semantics:
- seq = order/resume identity;
- witnessedAt = historical first-observed causal time;
- time/time_us = display/provider metadata;
- local wall/monotonic replay time = compute-cost measurement only.

At historical sequence N, all shared preprocessing, references and eventual
contestants must use only evidence at or before N. Future edits/deletes/quotes,
current AppView hydration, later labels and later outcomes are forbidden.

Replay can run faster than real time because temporal features use historical
causal timestamps, not CPU wall time.

## Window discipline

The first S10 historical feasibility run is one deterministic recent fully
sealed 48-hour window.

Before semantic labels:
- pin sealed tip/source/version;
- set end from latest fully sealed witness boundary;
- set start = end - 48h;
- resolve/pin sequence bounds;
- pin planner/filter/hash evidence.

No searching several windows for one with favorable news supply or quality.

Once opened, this 48-hour window is permanently development-only.

Protocol V1 later needs a disjoint locked historical window rule whose bounds are
sealed before locked labels or contestant outcomes. Underpowered locked data is
reported inconclusive; it is never extended after seeing results.

## Reference and clustering implication

D-101 remains binding evidence:
- source health PASS for its interval;
- clustering precision 0.8413685602720745 < 0.90;
- primary cards = 0;
- primary ROUTE stories = 0.

Historical replay solves waiting/supply opportunity, not those quality failures.

Before labels, D-102 will size candidate business surfaces using deterministic
metadata/workload only. It may consider official issuer DIDs, financial/news
source DIDs, vetted issuer-owned endpoints and a separate third-party residual.
ROUTE labels, semantic quality, clustering scores and Code/Fly outcomes cannot
select the surface.

A new historical development interval must measure pair precision and independent
reference-story fragmentation/coverage together. Pair precision alone is no
longer sufficient.

## Files changed

Created:
- experiments/LAB-002-social-news-radar/S10_HISTORICAL_REPLAY_PLAN_D102.md
- experiments/LAB-002-social-news-radar/historical-replay-plan-d102.json
- journal/2026-10-07-d102-historical-replay-first-replan.md
- experiments/LAB-002-social-news-radar/manifests/d102-historical-replay-replan/checkpoint.json

Amended:
- ROADMAP.md
- current_state.md
- DECISIONS.md
- experiments/LAB-002-social-news-radar/S10_PLAN_V0.md
- experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md
- experiments/LAB-002-social-news-radar/protocol-v1-draft.json

No runtime/clustering code, D-101 evidence, labels, A5 files or unrelated
untracked files are changed.

## Exact next action

Stay S10.

First prove small bounded Jetstream v2 sealed-archive snapshot access and
deterministic historical replay. Then declare/pin one recent fully sealed 48-hour
development-only window before labels, materialize it, run label-free
business-surface sizing, predeclare cluster repairs, build the scoped reference
and measure precision + fragmentation/coverage + workload.

No Code/Fly, locked evaluation, Protocol freeze or S20 yet.
