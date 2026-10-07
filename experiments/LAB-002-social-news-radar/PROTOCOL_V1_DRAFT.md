# LAB-002 Browser Scout — Protocol V1 Draft

Date: 2026-10-07 (Asia/Bangkok)
Checkpoint: D-107 Fly-driven Browser Scout replan
State: **S10 — LAB_READY**
Status: **DRAFT / NOT FROZEN / NO S20 TRANSITION**

## 1. Business hypothesis

The newsroom cannot afford to have an expensive LLM continuously browse and read
every social item.

LAB-002 tests whether a cheap controller can operate **before** the LLM:

> browser/social surface → cheap observations → Code/Fly attention/navigation
> policy → small ROUTE shortlist → LLM/editor.

Primary candidate hypothesis:

> Under the same causal browser observations and the same explicit attention/
> action budget, a useful cheap scout should preserve newsworthy-story recall
> while materially reducing downstream LLM work.

Fly remains only if it creates a predeclared non-dominated result versus a strong
bounded Code policy. A negative Fly result is acceptable.

## 2. D-107 production boundary

The browser/HTTP layer is the **body**, not the intelligence.

Allowed executor responsibilities:
- authorized session/browser mechanics;
- navigation and scrolling;
- DOM or HTTP extraction;
- stable logical item IDs;
- deterministic normalization;
- retries/errors/gap recording;
- raw first-observed evidence capture.

Forbidden before ROUTE:
- LLM classification, summarization or relevance scoring;
- pretrained semantic embeddings/rerankers;
- answer-like News Value/impact/importance/authority scores;
- future outcomes or hidden labels;
- anti-bot/access-control bypass.

News Value theory remains hidden teacher/reference truth only.
## 3. Source strategy

D-107 is **source-adapter-first, not archive-first**.

The first POC uses one production-relevant social/community surface selected by:
- production relevance;
- permitted/authorized automation;
- stable observable feed/browser mechanics;
- first-observed causal capture;
- reproducibility;
- experimental cost.

The old D-102 requirement to find an exact historical 48-hour archive is no
longer a prerequisite. D-102 through D-106 remain preserved negative evidence.

The existing $0 acquisition rule remains binding for the initial POC until the
owner explicitly changes it. If the best production-relevant surface needs paid
access, return an owner decision instead of changing the scientific question or
evading controls.

Historical replay may still be used if a source genuinely provides valid
first-observed immutable history, but it is optional.

## 4. BrowserObservation candidate contract

At each decision step, both contestants receive the same bounded causal
BrowserObservation.

Candidate fields:
1. platform/source identifier;
2. page/view type;
3. stable logical visible-item IDs;
4. currently visible raw text or deterministic sparse token representation;
5. bounded author/source identity;
6. displayed timestamp and local first-observed receive clocks;
7. visible engagement/reply/repost/share counts when available;
8. URLs, hashtags, cashtags and numbers;
9. quote/reply/thread relationships;
10. navigation context/history depth;
11. loading/error/coverage state;
12. remaining controller budget.

The exact schema, sparse dimensions and normalization are **TBD in S10**.

No feature may encode hidden editorial truth.

## 5. BrowserAction candidate contract

V1 uses logical actions rather than arbitrary pixel/mouse motor learning.

Candidate actions:
- NEXT_FEED;
- OPEN_ITEM(item_id);
- EXPAND_THREAD(item_id);
- BACK;
- SKIP(item_id);
- ROUTE(item_id).

The executor translates these actions into Playwright/Selenium/HTTP mechanics.

Arbitrary coordinate clicking, unrestricted browser-agent actions and full
pixel-to-motor learning are outside V1.
## 6. Attention/action budget

Code and Fly must receive equivalent observations and identical declared budgets.

Candidate budget dimensions:
- number of visible items processed;
- OPEN_ITEM count;
- thread-expansion count;
- navigation depth;
- total browser actions;
- ROUTE calls;
- elapsed wall time;
- CPU/RAM/resource envelope.

A system cannot win by inspecting materially more of the web.

Budget values remain TBD until mechanics-only development evidence exists.

## 7. Contestants

### Strong Code Scout

A strong bounded cheap policy over BrowserObservation and BrowserAction.

It may use deterministic/statistical/sparse learned state calibrated on
development data, but no LLM/semantic oracle.

The baseline must be strong enough that a Fly advantage has business meaning.

### Fly Browser Scout

A Fly/Fly-inspired attention/navigation controller over the identical interface.

Candidate biological-fit behaviors:
- habituation to repetitive stimulation;
- re-novelty after quiet periods;
- temporal integration/state;
- fixed attention allocation;
- active exploration under bounded actions.

A5 may inform mechanism design only. Its thresholds, scheduler and results do not
transfer.

### References

ROUTE_ALL_VISIBLE is the primary downstream-workload reference.

An EXPLORE_ALL_WITHIN_BUDGET mechanics reference may be retained if useful.

Code+Fly is omitted from initial V1 unless development evidence later justifies a
simple deterministic rule that is frozen before locked evaluation.

## 8. Staged experiment

### Stage 0 — Environment feasibility

Prove one real production-relevant browser/social surface can produce:
- deterministic observations;
- stable logical item IDs;
- bounded logical actions;
- first-observed append-only evidence;
- deterministic replay;
- no LLM/embedding.

No editorial labels or contestant tuning.

### Stage 1 — Attention selection

Code and Fly consume the same recorded feed observations with equal budgets.

Primary controller decisions are SKIP/ROUTE and, if justified, a bounded OPEN.

If strong Code dominates Fly here, Fly does not earn a more complex browser
navigation stage.
### Stage 2 — Active navigation

Only after Stage 1 continuation, add bounded OPEN_ITEM / EXPAND_THREAD / BACK /
NEXT_FEED behavior.

Fairness requires both policies to face the same causal world. Before S20, the
protocol must define a reproducible branchable environment or equivalent
mechanism.

Do not compare policies on different live-news worlds.

### Stage 3 — Multi-source scout

Only after Stage 2 creates useful business value may multiple social source
adapters be added.

One-source POC is sufficient for V1.

## 9. Prospective evidence and replay

Primary evidence is prospectively captured BrowserObservation episodes.

Each episode should retain:
- append-only local observation sequence;
- UTC and monotonic local receive clocks;
- native source IDs/timestamps when supplied;
- observation payload or deterministic representation;
- state/action transitions;
- errors/gaps/retries;
- integrity hashes/manifests.

Development and locked episodes are disjoint.

Development episodes may be replayed repeatedly.

Locked episode boundaries must be declared before labels/outcomes and may not be
extended, replaced or cherry-picked after results are seen.

The D-102 48-hour historical duration is not binding under D-107. Locked duration
must later be frozen from development evidence and power/supply requirements.

## 10. Shared evidence preprocessing

Cheap deterministic preprocessing may include:
- whitespace/Unicode normalization;
- exact duplicate/repost identity;
- URL canonicalization;
- bounded lexical/token hashing;
- native thread/reply/quote relationships;
- deterministic item/session IDs.

No LLM or pretrained semantic embedding may perform topic discovery or
newsworthiness scoring.

Clustering is optional where the browser environment already exposes a stable
thread/topic unit. If clustering is used, it is shared and must be audited
separately from controller quality.
## 11. Hidden editorial / News Value reference

Reference judges never see contestant scores/actions.

Candidate labels:
- ROUTE — enough causal evidence exists now to justify expensive investigation;
- WATCH — interesting but not yet worth the expensive call;
- IGNORE — noise/repetition/low-value activity;
- UNCERTAIN — insufficient evidence for reliable judgment.

Hidden reason tags may include:
- concrete new fact/change/allegation;
- trader/market consequence/materiality;
- magnitude/scale;
- novelty;
- timeliness;
- prominence/relevance;
- evidence/source credibility.

For browser navigation, reference construction must also identify:
- reference_story_id;
- earliest causal state/time where ROUTE became justified;
- item/browser state containing the decisive evidence.

No reference label or reason tag becomes a controller input.

## 12. Primary metrics

### Newsworthy Story Recall

Fraction of hidden ROUTE stories surfaced within the frozen deadline.

Candidate reporting points remain 90%, 95% and 98% recall.

### LLM Workload Rate

Controller ROUTE calls / ROUTE_ALL_VISIBLE downstream calls.

### LLM Workload Reduction

1 - LLM Workload Rate.

### Downstream Token Reduction

Projected/serialized downstream payload tokens versus ROUTE_ALL_VISIBLE under one
frozen payload/tokenizer contract.

### Time-to-Route

Report first observed relevant evidence → first ROUTE, with median, p90 and
deadline fractions.

### Waste / false escalation

WATCH/IGNORE escalations at the causal decision point.

UNCERTAIN remains separate.
## 13. Browser-attention metrics

Add:
- Attention Inspection Rate;
- Useful Attention Yield;
- Actions per ROUTE story;
- opens/thread expansions per ROUTE story;
- navigation depth;
- repeated inspection burden;
- action-budget violations;
- browser actions/minute;
- high-attention/low-news-value false excitement;
- low-attention/high-news-value capture.

Resource cost includes:
- browser executor;
- preprocessing/evidence encoder;
- controller;
- downstream LLM workload.

Do not count Fly core cost while hiding browser automation overhead.

## 14. Continue / stop candidate gates

These remain **proposals, not frozen**.

Primary useful-radar references:
- >=95% Story Recall at the selected operating point;
- >=50% LLM workload reduction = continue-worthy;
- >=70% = pilot-worthy.

Fly continuation versus Code retains the D-103 spirit:
- workload advantage at matched recall; or
- recall advantage at matched workload; or
- meaningful latency/attention-efficiency advantage without material recall/
  workload regression.

Exact browser-action thresholds must be proposed from Stage-0/Stage-1 development
evidence before S20.

If Code dominates Fly at Stage 1 on quality, latency, action use and resource cost,
retire Fly from this role.

## 15. Dev / locked discipline

Any observation episode used to choose:
- source adapter mechanics;
- observation schema;
- action vocabulary;
- preprocessing;
- Code family/parameters;
- Fly mapping/parameters;
- budgets;
- reference rubric

is development-only forever.

Locked episodes must be prospectively declared, disjoint and unseen for tuning.

If locked story supply is underpowered, report INCONCLUSIVE. Do not extend or
replace after outcomes are known.
## 16. D-107 supersession record

For the active LAB-002 path, D-107 supersedes:
- D-102 historical-replay-first as mandatory strategy;
- the perfect historical 48h archive prerequisite;
- the prepared-stream-only radar framing.

D-102 through D-106 remain historical evidence explaining why that route was
abandoned.

D-103 no-oracle News Value policy remains fully binding.

## 17. Remaining S10 freeze checklist

Before S10 -> S20:
- [ ] select one production-relevant permitted browser/social POC surface;
- [ ] prove Stage-0 browser mechanics and deterministic observation replay;
- [ ] freeze BrowserObservation schema and dimensional/resource bounds;
- [ ] freeze BrowserAction vocabulary;
- [ ] freeze equal Code/Fly attention/action budgets;
- [ ] freeze prospective development/locked episode rule and duration;
- [ ] freeze shared cheap preprocessing/thread/topic semantics;
- [ ] freeze strong Code policy family/search budget;
- [ ] freeze Fly mapping/search budget;
- [ ] freeze hidden News Value rubric/adjudication;
- [ ] freeze downstream payload/tokenizer;
- [ ] owner accepts numeric continue/pilot/kill gates;
- [ ] write Protocol V1 freeze manifest.

Until all required items are resolved, remain **S10 — LAB_READY**.

## 18. Exact next block — D-108

Do not implement/tune Code or Fly.

D-108 is Browser Environment Feasibility:

1. Review at most three production-relevant social/browser surfaces for
   permitted automation, feed observability, cost and stable item extraction.
2. Select one smallest credible POC source.
3. Define versioned BrowserObservation and BrowserAction schemas.
4. Define preliminary equal attention/action budgets and mechanics invariants.
5. Build a tiny mechanics-only adapter proof:
   - read one bounded feed view;
   - emit stable logical IDs and causal observations;
   - execute a minimal logical action set;
   - record append-only first-observed observations;
   - replay the tape deterministically.
6. Measure mechanics cost, wall time, data volume, gaps/errors and reproducibility.
7. Return for independent review before controller calibration.

No labels, benchmark, Code/Fly tuning, multi-source expansion, arbitrary pixel/
mouse learning, Protocol freeze, S20 or A5 retuning in D-108.
