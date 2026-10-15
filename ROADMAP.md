# LabFlyBain Roadmap

## 1. Why this project exists

The company is building an AI-native investment-news newsroom for traders.

Business target:
- produce roughly **2,000 investment-news articles per day**;
- maintain editorial quality that is intended to exceed a normal human-only newsroom standard;
- keep latency and operating cost low enough for continuous high-volume production;
- preserve usefulness for traders: speed, relevance, source quality, context, and actionable market implications matter more than raw article count.

The working newsroom model is a multi-agent pipeline:

```text
Internet / social / official sources
        ↓
field/scout agents discover candidate events
        ↓
editor agent selects what has news potential
        ↓
writer agents investigate and write
        ↓
image/media agents produce supporting visuals
        ↓
editor / QA agents verify and approve
        ↓
website publish
```

At this scale, the risk is wasting expensive LLM reasoning on huge volumes of low-value, duplicate, or non-urgent input before the system reaches the stories that deserve deep work.

## 2. Core research thesis

FlyBrain is **not** an LLM and is not expected to understand language, facts, economics, or editorial ethics by itself.

A fly connectome is a biological wiring map: neurons and synaptic connections. A simulation executes signal dynamics over that network. It consumes CPU/GPU/RAM rather than LLM tokens.

The project is testing a narrower idea:

> Can a fly biological circuit, or a mechanism learned from it, act as a cheap fast pre-reasoning nervous system that decides **where expensive LLM attention should go**?

If successful, the value is not "a fly writes better news than Luna." The value is:

1. use cheap mechanisms for high-volume sensing/filtering;
2. reserve high-reasoning LLMs for investigation, causal analysis, writing, and verification;
3. reinvest saved Cost/Time into higher article Quality.

## 3. The Cost–Time–Quality triangle

Every experiment must measure all three dimensions.

### Cost
Examples:
- LLM input/output/reasoning tokens;
- number of LLM calls;
- CPU/GPU execution time;
- memory/infrastructure overhead;
- cost per useful detected event;
- projected daily cost at newsroom scale.

### Time
Examples:
- event-to-alert latency;
- processing throughput;
- wall-clock time per observation/event;
- time until a useful candidate reaches an editor/reasoning agent.

### Quality
Quality depends on experiment scope. For event discovery it includes:
- recall of trader-relevant events;
- false-alert rate / precision;
- duplicate suppression;
- missed important events;
- alert usefulness to editors/traders.

For later editorial experiments it may include:
- correctness;
- investment relevance;
- source support;
- originality of useful angles;
- editor acceptance.

The goal is to find a better **Pareto frontier**, not to force one technology to win every axis.

## 4. Systems we compare

Experiments should normally distinguish these paths:

1. **Classical Code** — strong rules/statistics/change-detection baseline.
2. **LLM** — Luna or another selected reasoning baseline.
3. **Fly / Connectome** — actual biological circuit when feasible.
4. **Fly-inspired** — reduced spiking/neural mechanism derived from useful biological behavior when justified.
5. **Hybrid** — cheap filter/controller → LLM reasoning.

A biological solution has no business value merely because it is interesting. If simpler code is cheaper, faster, and at least as good in quality, prefer the simpler system.

## 5. LAB-002 — Social News Radar / Browser Scout (ACTIVE)

### Purpose

LAB-002 is the active newsroom-facing experiment after D-093.

The business problem is simple: social/community streams can produce far more
activity than an expensive LLM/editor can inspect continuously.

D-107 establishes the desired PRODUCT: a cheap Code/Fly attention/navigation
controller for real social browsing, with LLM reasoning only after ROUTE.
**Current first experiment: D-181 S70 / RUNNING — V2 A/B controller execution + analysis-input SEALED; D182 review pending.**
Frozen Code9/Fly1 completed exactly one scientific controller execution on each
fresh V2 locked batch A/B. Public run seals bind evaluator-only raw action/resource
outputs: A `e1c0f73e...6b21b`, B `a60c70a2...ff94f`. The sealed analysis-input
manifest SHA is `de36a2cb...69c2`.

Independent D181 verification checks all 448 contestant-visible tape hashes per
batch, raw action bytes/hashes, alternating lane assignment, input/consumed parity,
AppContainer/one-core isolation, 600s CPU / 64 MiB RSS gates, run-seal summaries
and analysis-input sealing with `errors=[]`, without reading evaluator truth or
computing any locked quality metric.

A pre-controller B CLI import failure caused by a PYTHONPATH override is preserved
separately; it occurred before verify_plan/controller startup and did not consume
scientific B authority. The subsequent one and only B controller execution passed.

Secrets remain unrevealed; S80 remains closed. Exact next is commit/push D181 and
fresh independent D182 review before V2 seed/salt reveal.

North Star:

> **Minimize downstream LLM workload and browser-attention cost while preserving
> newsworthy-story recall.**

Target architecture:

```text
social website / feed
        ↓
deterministic browser / HTTP executor
(Playwright / Selenium / HTTP; mechanics only)
        ↓
bounded causal BrowserObservation
        ↓
Code / Fly attention-navigation policy
        ↓
logical BrowserAction
OPEN / NEXT / BACK / EXPAND / SKIP / ROUTE
        ↓
executor performs action
        ↓
ROUTE shortlist
        ↓
LLM/editor investigates, verifies, decides and writes
```

Fly is not expected to understand prose or write news. Its candidate role is a
cheap attention/navigation controller: habituate to repetitive stimulation,
react to novelty/re-emergence, decide what deserves an OPEN, and decide when
evidence deserves ROUTE to expensive reasoning.

Browser automation is the body, not the intelligence. V1 gives the controller
logical actions rather than forcing it to learn raw mouse coordinates/pixel
motor control.

D-103 makes the production boundary explicit: **no LLM, pretrained semantic
embedding, or answer-like News Value/editorial score may pre-read evidence
before the radar decision.** Code and Fly must decide from the same permitted,
provenance-graded evidence. News Value theory constructs hidden reference
truth/diagnostics, not a runtime shortcut. For retrospective snapshots without
first-observed history, no real-time detection latency may be claimed. Popularity and
newsworthiness are intentionally separable: the radar should suppress socially
loud low-value activity while still surfacing quieter high-value stories.

### Primary business result

The primary result is a **Story Recall vs LLM Workload** tradeoff.

LAB-002 should answer questions such as:
- at 95% / 98% story recall, what fraction of clusters still need LLM review?
- how many downstream tokens/calls are avoided versus Route-All?
- how quickly is a real story surfaced after social signal begins?
- how much useless escalation/bursting reaches the LLM?
- does Fly or Code+Fly create a better point than strong Code alone?

A solution that is biologically interesting but does not improve newsroom Cost,
Time or Quality is not a win.

### Scope rules

- initial POC acquisition/reproduction access must cost **$0** unless the owner
  explicitly amends that rule;
- D-112 first screens existing/published retrospective social evidence
  before any substantial prospective capture, with honest A/B/C provenance
  grades and source rights; no perfect historical archive is required for
  static screening, but unverifiable historical timing is never fabricated;
- for the later product/browser arena, select live sources by production
  relevance plus permitted automation, stable mechanics and reproducibility;
- no hidden labels/future outcomes may create contestant observations/actions;
- do not hide expensive embeddings/LLMs inside the supposedly cheap front end;
- LLM is downstream/reference, not the mechanism that performs browsing decisions;
- no anti-bot/access-control evasion;
- start with one source and bounded logical actions before multi-source expansion.

Prior D-035/D-036 stream-first research is reusable background, not an active
protocol or automatically valid 2026 provider selection.

### Current state

**S10 — LAB_READY / protocol unfrozen.**

Current planning artifacts:
- [D-112 Backtest-first screening replan](experiments/LAB-002-social-news-radar/S10_BACKTEST_FIRST_REPLAN_D112.md)
- [D-112 machine-readable plan](experiments/LAB-002-social-news-radar/backtest-first-plan-d112.json)
- [D-111 independent D110 review](experiments/LAB-002-social-news-radar/S10_REVIEW_D111.md)
- [D-107 Browser Scout replan](experiments/LAB-002-social-news-radar/S10_BROWSER_SCOUT_REPLAN_D107.md)
- [D-107 machine-readable plan](experiments/LAB-002-social-news-radar/browser-scout-plan-d107.json)
- [D-107 journal](journal/2026-10-07-d107-browser-scout-replan.md)
- [D-107 checkpoint](experiments/LAB-002-social-news-radar/manifests/d107-browser-scout-replan/checkpoint.json)
- [D-106 contract/source resolution](experiments/LAB-002-social-news-radar/S10_CONTRACT_SOURCE_RESOLUTION_D106.md)
- [D-103 no-oracle News Value replan](experiments/LAB-002-social-news-radar/S10_NEWS_VALUE_NO_ORACLE_REPLAN_D103.md)
- [D-103 machine-readable plan](experiments/LAB-002-social-news-radar/news-value-no-oracle-plan-d103.json)
- [D-102 historical-replay-first plan](experiments/LAB-002-social-news-radar/S10_HISTORICAL_REPLAY_PLAN_D102.md)
- [D-102 machine-readable plan](experiments/LAB-002-social-news-radar/historical-replay-plan-d102.json)
- [Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)
- [S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md) — historical background; active strategy superseded by D-107
- [D-093 decision journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)

For the D-112 exploratory screening POC, S10 must first qualify a fixed
retrospective social evidence source/frame and its A/B/C history grade, leak-safe
feature masks, disjoint development/blind split, SKIP/ROUTE action semantics,
strong Code and named Fly, independent reference, equal budgets and honest
exploratory stop rules. Freeze a separate small pilot protocol before S20.
The earlier 24-author/42-day D110 proposal remains unfrozen historical
confirmatory design; its sample/power/latency gates are NOT pilot achievements.

## 6. LAB-001 — Fly Characterization Program (HISTORICAL / A5 ARCHIVED)

### Purpose

D-070 returns LAB-001 to the first research question before more angle-pipeline
engineering:

> Under equal structured sensory input and equal resource budgets, where does a
> Fly/connectome controller outperform, degrade more gracefully than, or add
> useful non-overlapping detections to bounded deterministic Code?

The previous looming/market-stream idea remains biological background, not the
main A5 contestant or another active test at D-073.

### Arena A — Characterization

A5 Habituation/Re-novelty completed its frozen lifecycle through D-092 and is
archived by D-093. The locked result found no declared Fly quality or cost
advantage under A5 Protocol V1. Fly did demonstrate the intended habituation and
long-gap recovery dynamics, but its higher transient request burden reduced
deadline delivery under the A5 4/64 scheduler. Formal CPU cost remained
INCONCLUSIVE. A5 must not be retuned after this result.

D-091 is the accepted complete locked benchmark and D-092 is the accepted
analysis. See current_state.md and the D-092/D-093 journals for the final
disposition.

Program backlog hypotheses include:
- weak temporal signal accumulation;
- fixed attention-budget selection;
- robustness to noise, duplicates, missing and out-of-order stimuli;
- unseen combinations without combination-specific rules;
- habituation and re-novelty;
- bounded-memory long-stream behavior;
- Code/Fly complementarity;
- latency and throughput.

Both contestants receive the same online structured sensory stream. Raw-language
understanding is not the test, and EventGraph-generated candidate relations cannot
be passed in as answers.

### Arena B — Dedup / Novelty

**Planned/deferred + unfrozen under D-073; no active canonical state.** Reopening
requires an owner decision and new protocol work from S10. A5's S20 does not
authorize Dedup work or freeze its semantic taxonomy.

The newsroom has a direct business problem: independent scouts/writers can create
the same story more than once.

The contest asks whether a new item should be:
- SUPPRESS;
- UPDATE;
- NEW_STORY;
- UNCERTAIN.

Trivial exact duplicates may be removed by a shared deterministic Layer 0. The
actual contest focuses on gray-zone cases such as paraphrase same-event,
same-event new number/catalyst/phase, same-topic different event, and
related-but-new-angle.

False Suppress and duplicate leakage are separate business losses.

### Competitors

D-070 compares:
- bounded strong Classical Code;
- Fly / Connectome;
- deterministic Code+Fly combination for complementarity.

**Luna is paused and is not a D-070 contestant.**

A Code baseline gets one declared development/calibration cycle and is then frozen.
Do not endlessly improve it after seeing Fly evaluation outcomes. A stronger later
Code is a new baseline version and requires a fresh paired run.

### Fairness rules

- Equivalent permitted information and temporal order.
- No future leakage or hidden answer fields.
- Equal explicit attention/memory budgets when the arena uses them.
- Separate development/calibration and locked evaluation.
- Freeze Code and Fly parameters before the paired run.
- Material schema/rule changes create a new protocol version.
- Measure Cost, Time, Quality and complementarity rather than forcing a single
  technology to win every axis.

### Stop / continue principle

Continue a Fly role only if it creates a non-dominated point or useful
complementarity versus strong Code in a regime that plausibly fits Fly.

If Code matches or dominates Fly on quality, latency and resource use in those
best-fit regimes, record the negative result and do not force Fly into that job.

Current frozen protocol and background/deferred plans:
- A5 Protocol V1 exact freeze: experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json
- Characterization Plan v1: experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md
- Dedup / Novelty Plan v1: experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md

## 7. Paused angle-generation development route

D-063–D-069 Raw EventGraph/AtomicFact angle work is preserved as historical
development, not the active next action.

What it established:
- the deterministic angle pipeline can generate many emissions, but emission count
  is not usable-angle quality;
- D-068/D-069 produced two immutable narrow qualified scopes
  (Workforce and Product);
- the last full D-064 angle sample still showed weak editorial quality;
- the >=687 usable-angle target remains unproven.

D-070 pauses:
- third scope / Supply expansion;
- general extractor expansion;
- relation mechanism tuning;
- structural drop-one work;
- full 686 angle replay.

The paused route can be reopened only by an owner decision after the active
Social News Radar work clarifies where structured extraction belongs in the newsroom architecture.

## 8. Longer-term path if the research succeeds

### Phase A — Newsroom pre-filter pilot

Integrate the winning LAB-002 radar mechanism before the editor/reasoning layer:

```text
stream collectors
  → normalization / clustering
  → cheap detector
  → selected candidates
  → Luna / editor agents
```

Measure savings and missed-news rate in shadow mode before production decisions.

### Phase B — Resource dispatcher

Test whether the detector can decide when to spawn:
- official-source verifier;
- social/local scout;
- fact checker;
- market-context agent;
- writer;
- image/media worker.

Goal: avoid keeping expensive agents active for low-value events.

### Phase C — 2,000-news/day economics

Use measured traffic and acceptance rates to project:
- candidate observations/day;
- LLM calls avoided;
- cost/article;
- useful events captured;
- compute budget available for deeper verification and writing;
- throughput headroom toward 2,000 articles/day.

### Phase D — Quality reinvestment

If filtering saves material budget, test spending that budget on:
- more source verification;
- deeper investment-impact reasoning;
- better contextual history;
- hallucination/factual consistency checks;
- stronger final editorial QA.

The intended business win is not only cheaper production. It may be **equal or lower cost while moving Quality upward**.

## 9. Project success and failure

### Research success can mean

- Fly/hybrid adds a measurable non-dominated Cost–Time–Quality point.
- A biological mechanism reveals a useful reduced algorithm even if full connectome simulation is not production-worthy.
- The lab proves that classical code is sufficient, preventing unnecessary future investment.

### Research failure for the fly direction

Stop or archive the fly path if:
- strong code dominates it in its best-fit task;
- simulation overhead eliminates any practical cost/latency advantage;
- quality loss requires so much downstream LLM recovery that total system economics worsen;
- reproducibility or stable tuning cannot be achieved.

Negative evidence is valuable: this project is an R&D decision tool, not a demonstration that must prove FlyBrain wins.

## 10. Roadmap by state

The canonical execution state machine is in `STATE_MACHINE.md`. This section explains the business meaning of each step.

### S00 — UNINITIALIZED
Create repository/lab shell.

**Status:** completed.

### S10 — LAB_READY
Design the experiment before implementation.

**LAB-002 status: ACTIVE.** Protocol is unfrozen.

Before S10 exit, freeze:
- selected $0 reproducible social/community source surface;
- historical sealed-archive replay semantics and a separate live source-health contract;
- causal ordering/clock semantics for both historical replay and live transport;
- cheap topic/cluster unit;
- shared numeric topic-signal schema;
- Code/Fly/(optional hybrid) contestant definitions;
- blind hidden reference labels/adjudication;
- development and locked time split;
- Story Recall vs LLM Workload metrics;
- numeric continuation and kill criteria.

Planning source:
[LAB-002 S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md).

### S20 — EXPERIMENT_LOCKED
After Protocol V1 freezes, implement and seal acquisition, clustering, signal
materialization and hidden-label infrastructure exactly to that contract.

**LAB-002 status: COMPLETE — corrected S20 exit accepted at D136.**

### S30 — DATA_READY
Validate chronology, source coverage, cluster quality, reference labels,
dev/locked separation and leakage boundaries.

**LAB-002 status: COMPLETE — D141 independently accepted S30 exit.**

### S40 — BASELINES_READY
Implement/calibrate/freeze strong Code Radar on development data only.

**LAB-002 status: COMPLETE — D151 independently accepted frozen Code-32 baseline exit.**

### S50 — FLY_READY
Implement/map/calibrate/freeze Fly Radar on development data only.

**LAB-002 status: COMPLETE — D156 independently accepted frozen Fly path exit; D157 owner transition fulfilled.**

### S60 — BENCHMARK_READY
If Code+Fly is retained, freeze its deterministic hybrid rule. Prove every radar
receives equivalent causal topic signals and that workload/time/cost measurement
is ready.

**LAB-002 status: COMPLETE — D161 independently accepted S60 readiness exit; D162 owner transition fulfilled.**

### S70 — RUNNING
Run the frozen locked chronological social replay/collection evaluation exactly
under the frozen protocol.

**LAB-002 status: ACTIVE / V2-EXECUTION-SEALED — D181 Code9/Fly1 A/B executions and analysis-input hash sealed; independent D182 review required before secret reveal.**

### S80 — ANALYZING
Calculate the predeclared Story Recall, LLM Workload/Token Reduction,
Time-to-Route, waste, clustering and resource results. No retuning.

**LAB-002 status: NOT STARTED.**

### S90 — DECISION
Choose newsroom pilot, new-version redesign, or stop from the frozen evidence.

A Fly path continues only if it produces a useful non-dominated point or
complementarity versus strong Code. If Code is sufficient, prefer Code.

**LAB-002 status: NOT STARTED.**

### S99 — ARCHIVED
Preserve final evidence and decisions.

**Historical A5 status:** archived by D-093 after D-092 found no declared Fly
quality/cost advantage under A5 Protocol V1. A5 is immutable history, not active
LAB-002 evidence.

## 11. Current position

Canonical repository:
- GitHub: Dreamfinal/LabFlyBain
- Local: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain

Current state:
- **LAB-002 Social News Radar / S10 — LAB_READY / protocol unfrozen**;
- North Star: **minimize downstream LLM workload while preserving story recall**;
- experimental source access/reproduction must cost **$0**;
- primary decision surface: **Story Recall vs LLM Workload**;
- planned radar contestants: strong Code, Fly, and an optional deterministic
  Code+Fly hybrid frozen before locked evaluation;
- Route-All → LLM is the workload/cost reference, not a radar contestant;
- no source, clustering method, signal schema, reference taxonomy, threshold or
  numeric win gate is frozen yet;
- A5 is archived at S99 by D-093 and must not be retuned;
- A5's useful carry-forward evidence is that PN24 shows habituation/recovery,
  while transient request burden can matter even when stable false requests are 0;
- D-063–D-069 angle-generation work and older market-loom protocols remain
  historical/reusable background, not active execution paths.

Read in this order:
1. `current_state.md`
2. `experiments/LAB-002-social-news-radar/S10_PLAN_V0.md`
3. `journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md`
4. `experiments/LAB-002-social-news-radar/manifests/d093-s10-open/checkpoint.json`
5. `ROADMAP.md`, `STATE_MACHINE.md`, `LAB_CHARTER.md`, `DECISIONS.md`
6. D-092 A5 result only when historical mechanism evidence is needed.

Exact next work is bounded fresh-2026 social-source feasibility plus cheap
topic/cluster and signal-schema design in S10. Do not start S20 or benchmark work
before LAB-002 Protocol V1 is explicitly frozen.

## 12. Rules for future sessions

A new agent should not rely on remembered chat history.

Read in this order:
1. `current_state.md` — where work is now;
2. `ROADMAP.md` — why the project exists and where it is going;
3. `STATE_MACHINE.md` — what the current state permits;
4. `LAB_CHARTER.md` — research guardrails;
5. `DECISIONS.md` — durable decisions already made;
6. journal/result files referenced by `current_state.md`;
7. inspect git status/history before continuing.

Never report an unrun experiment as evidence.


## LAB-001 D-084 — S60 shared harness completion

D-084 records completion of the dev-only shared Code/Fly harness under the
unchanged A5 Protocol V1. The run covers 336 dev streams, five fresh
repetitions, and two frozen controllers: 3,360 fresh controller processes. It
counts 688,128 quality rows once, separately records 3,440,640 warm-up rows
discarded before quality scoring and 3,440,640 quality-verification rows, and
includes 240 F11 regular/jitter checks and 169,370 UNKNOWN-suffix rows across five repetitions with no
numeric update. Cached verification reports 688,128 frozen-replay rows with
zero mismatches and 3,440,640 quality rows with exact bytes. The accepted six
Code/Fly score, state, and quality hashes are unchanged.

Strict current-host attestation preceded launch. Isolation evidence is actual
AppContainer `ACCESS_DENIED`; original protected files received no ACL changes.
The first partial stage stopped after 193 processes. Final2 stopped after 802
when PowerShell interrupted the outer runtime. Its completed child directories
had been revoked; a separate audited cleanup then removed the remaining
final2-owned SID grants and exact temporary profile. The audit covers 16,761
paths, reports remaining owned-SID grants 0, `profile_deleted=true`,
`original_paths_modified=false`, and `icacls` return 0. Smoke3 passed ten
processes. These partial and smoke runs are mechanics evidence and are excluded
from final counts.

The frozen `process_time_ns` method remains in force. Raw timing is retained;
qualified values are null, timing/cost is INCONCLUSIVE, and no speed or cost
advantage is claimed. Structural numeric memory is separate from aggregate RSS,
which includes common runtime, parser, guard, and logger memory. Protocol V1,
Code/Fly source and parameters, calibration history, and search pool remain
frozen. No tuning, recalibration, locked run, S70 work, or Code/Fly winner claim
is opened. Canonical state remains S60 — BENCHMARK_READY pending the next
independent Rex/GPT S60 exit review.

Evidence: [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/checkpoint.json),
[independent verification](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/independent-verification.json),
[source-risk review](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/source-risk-review.json),
[conformance](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/conformance.json),
[external artifact pins](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/external-artifact-pins.json),
and [execution source freeze](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/execution-source-freeze.json).

The exact next action is the independent Rex/GPT S60 exit review. S70 remains
closed until that review accepts the evidence.
