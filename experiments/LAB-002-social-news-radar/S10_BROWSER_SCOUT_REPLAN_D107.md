# D-107 — LAB-002 Fly-driven Browser Scout replan

Date: 2026-10-07, Asia/Bangkok.

Status: **S10 / LAB_READY / UNFROZEN**.

D-107 is an owner-directed strategy reframe after D-106. It preserves prior
evidence but removes exact historical replay from the critical path.

The product question is no longer merely:

> Can Fly classify a prepared stream?

It is:

> **Can a cheap Code/Fly attention controller use a real browser/social
> environment to decide where to look, what to open, what to skip, and what to
> route to an expensive LLM/editor?**

The browser/HTTP automation is the body. Code/Fly is the attention/navigation
policy. LLM reasoning begins only after ROUTE.

## 1. Why D-107 changes direction

D-102 through D-106 established useful negative evidence:
- perfect first-observed historical replay is difficult or unavailable on the
  reviewed social archives;
- hosted Jetstream v2 compaction breaks the exact D-102 strict-prefix contract;
- alternate historical candidates did not qualify;
- insisting on a perfect historical archive risks optimizing the experiment
  around source archaeology rather than the production newsroom task.

Production does not need to travel backward in time. It needs a cheap scout that
watches social surfaces now and spends expensive reasoning only where useful.

Historical replay remains useful when valid, but it is no longer a prerequisite
for LAB-002 progress.
## 2. Target production architecture

    social websites / feeds
            ↓
    deterministic browser / HTTP executor
    (Playwright / Selenium / HTTP adapter; no semantic intelligence)
            ↓
    bounded causal BrowserObservation
            ↓
    Code policy  OR  Fly/Fly-inspired policy
            ↓
    logical BrowserAction
    OPEN / NEXT / BACK / EXPAND / SKIP / ROUTE
            ↓
    executor performs the action
            ↓
    only ROUTE items go to LLM/editor

The executor is not allowed to decide news value. It may perform mechanics:
login/session handling where authorized, navigation, scrolling, DOM extraction,
HTTP fetches, retries, stable item IDs and raw evidence recording.

The expensive semantic step remains after the controller.

## 3. No-oracle contract remains binding

Before ROUTE, no LLM, pretrained semantic embedding, semantic reranker or
answer-like News Value/importance/impact score may decide what the controller
should inspect.

The browser adapter may expose only evidence actually available at that causal
step, plus deterministic cheap transforms.

News Value theory remains hidden teacher/reference truth for development and
evaluation. It never becomes a pre-radar score.

## 4. Browser observation contract

The browser environment presents a bounded observation rather than pixels alone.

Candidate observation fields:
- platform and page/view type;
- stable logical item IDs within the episode;
- currently visible post/item text or deterministic sparse token representation;
- author/source identity in bounded deterministic form;
- displayed timestamps and locally observed receive time;
- visible engagement/reply/repost/share counts when causally available;
- URLs, hashtags, cashtags, numbers and native quote/reply/thread structure;
- current navigation context and history depth;
- coverage/error/loading state;
- controller budget remaining.

Raw text may be retained in the experimental evidence ledger, but no LLM reads
it before the controller decision.

The exact schema, dimensional bounds and normalization remain S10 work.
## 5. Browser action contract

V1 must use **logical actions**, not arbitrary mouse coordinates or full visual
motor learning.

Candidate action vocabulary:

- NEXT_FEED — advance to the next bounded feed batch;
- OPEN_ITEM(item_id) — inspect one visible item;
- EXPAND_THREAD(item_id) — reveal bounded replies/thread context when supported;
- BACK — return to the prior browser state;
- SKIP(item_id) — explicitly ignore/decline attention;
- ROUTE(item_id) — send the current causal evidence packet downstream.

No arbitrary CLICK(x,y) or unconstrained free-form browser control in V1.
Those can be a later research arena only after the attention/navigation thesis
earns continuation.

The executor translates logical actions into Playwright/Selenium/HTTP mechanics.

## 6. Equal attention/action budget

Code and Fly must receive equivalent observations and the same explicit budget.

Candidate budget dimensions:
- visible items processed;
- number of OPEN_ITEM actions;
- thread expansions;
- navigation depth;
- total browser actions;
- ROUTE calls;
- wall-clock/CPU/resource envelope.

A controller cannot win by inspecting materially more of the web than its
opponent.

The exact budget values are not frozen in D-107.
## 7. Contestants

### Strong Code Scout

A strong bounded cheap policy over the same BrowserObservation and BrowserAction
interface. It may use deterministic/statistical/learned sparse state on
development data, but no LLM/semantic oracle.

The Code baseline must be credible enough that a Fly win has business meaning.

### Fly Browser Scout

A Fly/Fly-inspired controller over the identical observation/action interface.
Its candidate strengths are:
- habituation to repetitive stimulation;
- re-novelty after quiet periods;
- temporal state;
- bounded attention allocation;
- active exploration under a fixed action budget.

A5 may inform mechanism design only. A5 thresholds, scheduler and claims remain
archived and do not transfer.

### References

- ROUTE_ALL_VISIBLE — every visible candidate is sent to downstream LLM;
- optional EXPLORE_ALL_WITHIN_BUDGET mechanics reference;
- Code+Fly hybrid is deferred unless development evidence later justifies a
  deterministic frozen rule.

## 8. Staged research path

### Stage 0 — Browser mechanics / environment feasibility

Prove one production-relevant social surface can be observed through an
authorized/permitted browser or HTTP path with:
- stable logical item identity;
- deterministic observation extraction;
- raw first-observed evidence recording;
- bounded logical actions;
- no LLM/embedding;
- deterministic replay of the recorded observation tape.

No contestant tuning or news judging yet.

### Stage 1 — Attention selection

Both Code and Fly receive the same recorded feed observations and equal attention
budget. They decide SKIP/ROUTE and, if retained, a bounded OPEN action.

Question:

> Can Fly create a non-dominated Story Recall / downstream workload / attention
> cost point versus strong Code?

If Fly is clearly dominated here, stop before building a complex autonomous
browser agent.
### Stage 2 — Active navigation

Only after Stage 1 continuation, add bounded navigation:
- OPEN_ITEM;
- EXPAND_THREAD;
- BACK;
- NEXT_FEED;
- ROUTE.

The benchmark environment must make policy divergence fair and reproducible.
Before S20 the protocol must define either:
- a prospectively captured branchable browser episode; or
- another deterministic environment that exposes the same causal world to both
  policies without future leakage.

Do not compare two controllers on different live news worlds and call it fair.

### Stage 3 — Multi-source autonomous scout

Only after Stage 2 shows useful value, add source adapters such as additional
social/community sites. Multi-source browsing is not required for the first POC.

## 9. Source strategy

D-107 is source-adapter-first, not archive-first.

Choose the first POC source from production relevance plus:
- permitted/authorized automation access;
- stable feed/browser surface;
- causal first-observed capture;
- practical mechanics;
- reproducibility;
- experimental cost.

Do not choose a weak platform solely because its historical archive is easier.

The existing project $0 acquisition rule remains in force for the initial POC.
If the most production-relevant source requires paid access, return that as an
explicit owner decision instead of silently evading access controls or switching
the scientific question.

No anti-bot bypass, credential circumvention or access-control evasion is part
of LAB-002.
## 10. Prospective evidence instead of perfect historical replay

The primary evidence path is now prospective first-observed BrowserObservation
recording.

For every captured episode retain:
- append-only local observation sequence;
- UTC and monotonic receive clocks;
- platform-native timestamps/IDs where available;
- raw observation bytes or normalized deterministic representation;
- browser state/action transitions;
- errors/gaps/retries;
- hashes/manifests outside raw social content where repository policy requires.

Development and locked episodes must remain disjoint.

A development episode may be replayed repeatedly for controller development.
A locked episode must be declared before outcomes and cannot be extended,
replaced or selected because it contains favorable news.

Exact episode duration is not frozen by D-107; the old 48h historical requirement
is no longer binding.

## 11. Hidden News Value reference

Judges remain blind to contestant outputs.

Reference labels remain:
- ROUTE;
- WATCH;
- IGNORE;
- UNCERTAIN.

Reference work may record hidden News Value reasons such as material consequence,
magnitude, novelty, timeliness, prominence/relevance and evidence credibility.

For active browsing, reference truth must distinguish:
- whether a story deserved LLM attention;
- earliest causal point where enough evidence was visible;
- which browser states/items contained that evidence.

Reference labels and News Value reasons never enter controller observations.
## 12. Primary metrics

Retain:
- Story Recall / Newsworthy Story Recall;
- LLM Workload Rate and Reduction;
- Downstream Token Reduction;
- Time-to-Route;
- Waste / false escalation.

Add browser-attention metrics:
- Attention Inspection Rate — inspected/opened candidates / visible candidates;
- Useful Attention Yield — reference ROUTE stories found per bounded inspect/open action;
- Actions per ROUTE story;
- browser actions and opens per minute;
- action-budget violations;
- navigation depth;
- repeated inspection burden;
- high-attention/low-news-value false excitement;
- low-attention/high-news-value capture.

Resource accounting includes browser executor + evidence encoder + controller,
not just Fly core cost.

## 13. Continue/stop philosophy

LAB-002 is not required to make Fly win.

Continue Fly only if it creates a non-dominated point against strong Code under
equal observation/action budgets.

Candidate legacy gates remain useful references:
- >=95% Story Recall at the chosen operating point;
- >=50% downstream workload reduction continue-worthy;
- >=70% pilot-worthy;
- Fly must show a predeclared workload, recall or latency advantage to remain.

D-107 does not freeze new numeric browser-action gates. Those must be proposed
from mechanics-only development evidence before S20.

If Code dominates Fly at Stage 1, stop Fly for this role. Do not justify a more
complex browser-control stage merely because it is interesting.
## 14. What D-107 supersedes

For the active LAB-002 path, D-107 supersedes:
- D-102 historical-replay-first as the required scientific strategy;
- the requirement to find a perfect historical 48h archive before progress;
- the assumption that the controller only classifies a prepared topic stream.

D-102 through D-106 remain preserved negative/development evidence. Their source,
causality and compaction findings are not erased.

D-103's no-oracle News Value boundary remains fully binding.

LAB-002 stays S10 / LAB_READY / UNFROZEN.

## 15. Exact next block — D-108

Do **not** implement/tune Code or Fly yet.

The next Codex block is Browser Environment Feasibility:

1. Review at most three production-relevant social/browser surfaces for
   authorized/permitted automation, feed observability, cost and stable item
   extraction. Historical replay quality is secondary.
2. Select one smallest credible POC surface. If the best production-relevant
   surface conflicts with the existing $0 rule, report the owner decision
   explicitly rather than bypassing controls.
3. Define versioned BrowserObservation and BrowserAction schemas.
4. Define equal preliminary attention/action budgets and mechanics invariants.
5. Build a tiny **mechanics-only** adapter proof on that one source:
   - open/read a bounded feed view;
   - emit stable logical item IDs and causal observations;
   - execute a minimal logical action set;
   - record an append-only first-observed observation tape;
   - replay the tape deterministically;
   - no semantic labels, no LLM, no embeddings, no Code/Fly policy.
6. Measure mechanics cost, wall time, data volume, failure/gap behavior and
   reproducibility.
7. Return for independent review before any controller calibration.

No benchmark, labels, Code/Fly tuning, multi-source expansion, Protocol freeze,
S20, arbitrary pixel/mouse learning or A5 retuning in D-108.
