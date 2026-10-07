# D-107 — LAB-002 Fly-driven Browser Scout replan

Date: 2026-10-07, Asia/Bangkok.
Base: 27787f123ed2e191ce80e5f96c3820439a1c38fa (D-106).
State before/after: **S10 / LAB_READY / UNFROZEN**.
A5 remains S99 archived.

## Owner direction

The owner reframed the production problem after D-106:

The desired system should not spend expensive LLM reasoning to browse/read the
web before Fly gets involved. The cheap layer itself should control attention.

Selected architecture:

> **Browser automation is the body. Fly/Code is the attention/navigation
> controller. LLM reasoning starts only after ROUTE.**

The owner approved replanning LAB-002 around this architecture.

## Decision

D-107 supersedes historical-replay-first as the active LAB-002 strategy.

D-102 through D-106 are retained as valid negative/development evidence. They
show why exact historical source archaeology should no longer block progress.

D-103 no-oracle News Value discipline remains binding.

The active experiment becomes a staged Browser Scout:
- Stage 0 browser mechanics/environment feasibility;
- Stage 1 attention selection;
- Stage 2 bounded active navigation if Stage 1 earns continuation;
- Stage 3 multi-source only after Stage 2 business value.

V1 does not attempt raw pixel/mouse motor learning. Browser mechanics translate
logical actions such as OPEN_ITEM, NEXT_FEED, BACK, EXPAND_THREAD, SKIP and ROUTE.
## Scientific fairness

Code and Fly must receive equivalent causal BrowserObservation inputs and the
same explicit attention/action budgets.

The strong Code baseline remains mandatory.

A controller cannot win by inspecting more items, opening more threads or using
more navigation/resource budget.

If strong Code dominates Fly during Stage 1 attention selection, the Fly path
should stop before building a more complex autonomous browser controller.

News Value remains hidden reference truth only. No LLM, embedding, semantic
reranker or answer-like News Value score is allowed before ROUTE.

## Evidence strategy

Primary evidence becomes prospective first-observed browser episodes.

Historical replay is optional when genuinely valid but is no longer a
prerequisite. The old exact historical 48h requirement is no longer binding.

Development and locked episodes remain disjoint and locked boundaries must be
predeclared.

The initial $0 acquisition rule remains unchanged by D-107. If the best
production source requires paid access, that becomes an explicit owner decision.
No access-control or anti-bot evasion is authorized.

## Scope of this checkpoint

Planning/documentation only:
- no browser adapter implementation;
- no live social browsing/capture;
- no labels;
- no Code tuning;
- no Fly tuning;
- no benchmark;
- no Protocol freeze;
- no S20 transition.

## Exact next action

D-108 Browser Environment Feasibility:

- research at most three production-relevant browser/social surfaces;
- choose one smallest credible POC source;
- define BrowserObservation and BrowserAction schemas;
- define preliminary equal attention/action budgets;
- build a tiny mechanics-only adapter proof;
- record/replay a bounded first-observed observation tape deterministically;
- measure mechanics/resource/reproducibility evidence;
- return for independent review before controller calibration.

## Files changed

Created:
- experiments/LAB-002-social-news-radar/S10_BROWSER_SCOUT_REPLAN_D107.md
- experiments/LAB-002-social-news-radar/browser-scout-plan-d107.json
- journal/2026-10-07-d107-browser-scout-replan.md
- experiments/LAB-002-social-news-radar/manifests/d107-browser-scout-replan/checkpoint.json

Amended:
- ROADMAP.md
- current_state.md
- DECISIONS.md
- experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md
- experiments/LAB-002-social-news-radar/protocol-v1-draft.json
- experiments/LAB-002-social-news-radar/S10_PLAN_V0.md
- .gitattributes

## Verification

- browser-scout-plan-d107.json: JSON parse PASS
- protocol-v1-draft.json: JSON parse PASS
- git diff --check: PASS
- existing social-radar regression suite: **89 passed, 11 subtests passed**
- runtime/social-radar implementation code: unchanged
- no labels, browser capture, Code/Fly tuning or benchmark executed
- unrelated original-checkout untracked docs/, third_party/, translations/ and
  VR smoke journal remain excluded
