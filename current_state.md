---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d107_browser_scout_replan_unfrozen
last_updated: 2026-10-07
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 remains S10 / LAB_READY / UNFROZEN. A5 remains archived at S99.**

D-107 is the current owner-directed strategy.

> **Browser automation is the body. Code/Fly is the attention/navigation
> controller. LLM reasoning begins only after ROUTE.**

LAB-002 is reframed from a prepared-stream Social Radar into a
**Fly-driven Browser Scout** experiment.

The production question is whether a cheap controller can decide where to look,
what to open, what to skip and what to route while browsing real social surfaces,
under an explicit attention/action budget.

## Binding D-107 architecture

    social website/feed
            ↓
    deterministic browser/HTTP executor
            ↓
    bounded causal BrowserObservation
            ↓
    Code or Fly attention/navigation policy
            ↓
    logical BrowserAction
            ↓
    executor performs action
            ↓
    ROUTE only → LLM/editor

Playwright/Selenium/HTTP mechanics do not count as semantic intelligence.
They may navigate, scroll, extract DOM/HTTP evidence and execute logical actions.

Before ROUTE, no LLM, pretrained semantic embedding, semantic reranker or
answer-like News Value score may decide what deserves attention.

D-103's no-oracle News Value rule remains binding.
## What D-107 supersedes

For the active LAB-002 path, D-107 supersedes:
- D-102 historical-replay-first as the mandatory strategy;
- the perfect historical 48h archive prerequisite;
- the prepared-stream-only radar framing.

D-102 through D-106 remain preserved development/negative evidence.

D-106 established that:
- hosted Jetstream exact strict-prefix historical replay is incompatible with the
  reviewed public retention contract;
- GH Archive and HN did not qualify for the old historical contract;
- prospective first-observed capture is the practical direction.

Those findings no longer block LAB-002 because exact historical replay is no
longer the critical path.

## Browser-scout V1 direction

V1 uses logical actions, not arbitrary coordinate/pixel motor learning.

Candidate actions:
- NEXT_FEED;
- OPEN_ITEM(item_id);
- EXPAND_THREAD(item_id);
- BACK;
- SKIP(item_id);
- ROUTE(item_id).

Code and Fly must receive equivalent BrowserObservation inputs and identical
attention/action budgets.

The strong Code baseline remains mandatory. If Code dominates Fly at the first
attention-selection stage, stop Fly before building a more complex autonomous
browser agent.

Multi-source browsing is deferred until one-source Stage 1/2 earns continuation.

## Source/cost policy

Choose the first POC source from production relevance, permitted automation,
stable feed mechanics, first-observed capture, reproducibility and experimental
cost.

The existing $0 acquisition rule remains binding until the owner explicitly
changes it.

Do not bypass anti-bot systems, login/access controls or platform restrictions.
If the best production source requires paid/otherwise restricted access, return
an owner decision instead of changing the scientific question silently.
## Exact next action

Stay in **S10 / UNFROZEN**.

Run **D-108 Browser Environment Feasibility** only.

1. Review at most three production-relevant social/browser surfaces for
   permitted automation, feed observability, cost and stable item extraction.
   Historical archive quality is secondary.
2. Select one smallest credible POC source.
3. Define versioned BrowserObservation and BrowserAction schemas.
4. Define preliminary equal attention/action budgets and mechanics invariants.
5. Build a tiny mechanics-only browser/HTTP adapter proof on that source:
   - read one bounded feed view;
   - emit stable logical item IDs and causal observations;
   - execute a minimal logical action set;
   - record append-only first-observed observation tape;
   - replay the tape deterministically.
6. Measure mechanics cost, wall time, data volume, errors/gaps and reproducibility.
7. Return for independent review.

D-108 must not:
- tune Code;
- tune Fly;
- open semantic News Value labels;
- run a benchmark;
- expand to multiple sources;
- implement arbitrary pixel/mouse learning;
- freeze Protocol V1;
- enter S20;
- retune A5.

## Authoritative evidence for next startup

- experiments/LAB-002-social-news-radar/S10_BROWSER_SCOUT_REPLAN_D107.md
- experiments/LAB-002-social-news-radar/browser-scout-plan-d107.json
- experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md
- experiments/LAB-002-social-news-radar/protocol-v1-draft.json
- journal/2026-10-07-d107-browser-scout-replan.md
- experiments/LAB-002-social-news-radar/manifests/d107-browser-scout-replan/checkpoint.json
- experiments/LAB-002-social-news-radar/S10_CONTRACT_SOURCE_RESOLUTION_D106.md

Earlier D-102 through D-106 artifacts remain historical evidence and must not be
rewritten to pretend they reached different conclusions.

If working in the original checkout, preserve unrelated untracked docs/,
translations/, third_party/ and
journal/2026-10-06-s40-b5-technical-vr-smoke.md.
