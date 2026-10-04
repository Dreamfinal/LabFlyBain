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

## 5. LAB-001 — Market Loom Detector

### Purpose

This is intentionally the easiest/highest-potential field for the fly approach.

Question:

> Can a fly looming/reflex-style circuit continuously scan a noisy investment-information stream, discover emerging signals worth editorial attention, and route them to expensive reasoning at a useful Cost–Time–Quality tradeoff?

The analogy is:
- a physical object rapidly expanding toward a fly = a market/news event rapidly growing across sources;
- biological reflex activation = alert/watch/escalate;
- expensive semantic reasoning occurs only after the cheap detector decides attention is warranted.

### Candidate inputs

LAB-001 should avoid requiring the fly path to understand raw language semantics.

Candidate structured temporal features include:
- mentions per time window;
- rate of growth;
- acceleration;
- number of independent sources;
- unique account/source growth;
- cross-platform/source spread;
- repetition/repost ratio;
- novelty;
- appearance of authoritative/official sources.

Protocol v1.0 and Protocol v2 are preserved for audit only. D-035 invalidates Protocol v2 for future benchmark execution because SEC-conditioned episode sampling preselects where the detector should look. Protocol v3 must freeze a stream-first candidate unit, causal feature schema, hidden editorial-worthiness/reference protocol, source mix, competitors, and Cost–Time–Quality criteria before S20.

### Planned outputs

A small operational state such as:
- IGNORE;
- WATCH;
- ALERT / SEND_TO_REASONER.

The v1.0/v2 operational outputs and alert rules remain audit reference only. Protocol v3 must freeze the stream-first IGNORE/WATCH/ROUTE semantics before S20.

### Planned competitors

Protocol v3 must compare equivalent permitted inputs across:
- strong classical temporal/change detector;
- fly biological/connectome or fly-inspired detector;
- LLM-everything semantic reference path;
- Code → LLM hybrid;
- Fly → LLM hybrid.

A reduced fly-inspired path may be added only if protocol rules make the comparison interpretable.

### Critical fairness rules

- Equivalent permitted information must be defined before benchmarking.
- No future price movement or post-event evidence may leak into detection inputs.
- Development/tuning data must be separate from the final holdout.
- Parameters and thresholds must be frozen before final benchmark.
- Costs for every system, including CPU/GPU overhead, must be measured rather than assumed.

### Stop / continue principle

If strong classical code dominates the fly system on **Cost, Time, and Quality** under equivalent inputs, stop expansion into harder FlyBrain labs.

If fly or hybrid produces a non-dominated operating point — for example similar recall at much lower LLM cost or faster useful detection — continue.

Protocol v1.0/v2 thresholds are audit context only. D-036 freezes the active Protocol v3 continuation, kill, and inconclusive thresholds before re-entering S20.

## 6. Conditional LAB-002 — Investment-angle triage

LAB-002 is **not authorized yet**. It occurs only if LAB-001 produces enough evidence to justify continuing.

Harder question:

> After candidate investment implications already exist, can a fly/fly-inspired attention mechanism cheaply shortlist which angles deserve expensive investigation?

Important boundary:

FlyBrain is not expected to independently understand a statement like "gold rose" and invent economic implications such as effects on households, currency, miners, inflation, or manufacturers. That requires semantic/world knowledge from an LLM or knowledge system.

Possible hybrid:

```text
source event
   ↓
cheap/LLM semantic system generates candidate angles
   ↓
code / fly attention-selection competition
   ↓
small shortlist
   ↓
high-reasoning LLM investigates and writes
```

LAB-002 would compare whether a biological/neural attention mechanism reduces reasoning work without losing valuable story angles.

## 7. Longer-term path if the research succeeds

### Phase A — Newsroom pre-filter pilot

Integrate the winning LAB-001 mechanism before the editor/reasoning layer:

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

## 8. Project success and failure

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

## 9. Roadmap by state

The canonical execution state machine is in `STATE_MACHINE.md`. This section explains the business meaning of each step.

### S00 — UNINITIALIZED
Create repository/lab shell.

**Status:** completed.

### S10 — LAB_READY
Design the experiment before implementation.

Must lock:
- LAB-001 hypothesis;
- input schema;
- dataset and provenance plan;
- event labels / ground truth;
- competitor definitions;
- Cost–Time–Quality metrics;
- fairness/leakage rules;
- dev/tuning/holdout split;
- numeric go/no-go criteria.

**Status:** active under D-063–D-069 for owner-authorized Raw EventGraph V4 development on the known 686-record feed. Matrix v11 is training/post-run regression only and cannot enter Code/Fly runtime. AtomicFact remains shadow under four qualification dimensions: field correctness, event identity, negative safety and explicit class/scope status, with no fact-count or corpus-coverage-percentage gate. Two isolated narrow scopes are qualified; complete manifests/configuration seals must verify before reuse. D-069 Product preserves all D-068 Workforce dependencies and evidence. Shared dependency changes require every supported scope requalify under a new bundle; never silently roll forward hashes. Owner requests evidence from 2–3 different scope natures before mechanism work; do not tune both together. Consumer/candidate integration remains OFF. Unsupported/partial scopes cannot enter a semantic consumer. Emitted/countable angles still require at least two distinct raw records and two distinct headlines. Shared semantic discovery remains a development scaffold; a formal attention-versus-ranking or independent-discovery question requires the owner's decision before competition. Luna/holdout remain paused. Protocol v3/v3.1, D-049 v4 and D-062 matrix-runtime development are preserved history.

### S20 — EXPERIMENT_LOCKED
Protocol is frozen. Build data/harness exactly to the protocol.

**Status:** historical Phase-A S20 completed under D-040/D-041. Protocol v3.1 replaced the prospective HN-blocked path for the core POC with three frozen historical GDELT replay windows; all 120 source bins and 960 entity-ticks were materialized. The prospective HN/social path is deferred Phase B.

### S30 — DATA_READY
Dataset, labels, temporal ordering, and split integrity are validated.

### S40 — BASELINES_READY
Build/freeze strong Code and LLM baselines first. The fly system must beat a serious alternative, not a weak strawman.

### S50 — FLY_READY
Implement the selected fly/connectome path and freeze encoding/parameters without touching holdout outcomes.

### S60 — BENCHMARK_READY
Prove all systems receive fair inputs and all Cost/Time/Quality instrumentation is working.

### S70 — RUNNING
Execute the frozen final benchmark.

### S80 — ANALYZING
Analyze results; do not retune to make a preferred system look better.

### S90 — DECISION
Choose one:
- STOP fly research;
- REDESIGN LAB-001 with justified protocol changes;
- CONTINUE to LAB-002;
- begin a limited newsroom production/shadow pilot.

### S99 — ARCHIVED
Preserve final evidence and decisions.

## 10. Current position

The lab infrastructure exists and is checkpointed.

Canonical repository:
- GitHub: `Dreamfinal/LabFlyBain`
- Local: `C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain`

Current state:
- **S10 — LAB_READY / Raw EventGraph V4 development, target unmet** under D-063–D-069 (updated 2026-10-04);
- the owner's current goal is at least **687 usable, semantically distinct editorial angles per Code and Fly** from the known 686 raw records, linking 2..n genuinely related events with source evidence, a specific relationship, newsworthiness and writer questions;
- the longer-term expectation of 2–4 times more story angles is a hypothesis; no editor-accepted raw-story baseline exists yet;
- round 1 was rejected as a comparison of different tasks. Round 2 finished 40/686 for all three on one frozen angle contract; AI review found Code 5, Fly 2 and Luna 14 nonduplicate follow-up angles. These are development results, not human gold or an unseen benchmark;
- D-063 supersedes matrix-runtime use. The earlier D-062 matrix v11 (668 classified records and 40 seeded WATCH cards per player) is preserved as training evidence, with reviewed PASS/DUP/REJECT applied only after raw replay;
- D-064 source9d1f7fd full 40/686 cap24 emits 1,554/1,555 IDs; sample quality remains unstable and full usable counts are unknown. D-065 adds shadow field-binding/negative guards and fixed real-news review; D-066 records the four-dimensional gate/class ledger; D-067 freezes two-sided casebooks before quantity provenance edits (latest66 closed checks/89 targeted tests pass, identity still fails/unresolved). D-068 qualifies/freezes isolated WORKFORCE_DIRECT_REDUCTION_V1 with120closed/10identityPASS. D-069 qualifies PRODUCT_CHANGE_DIRECT_RELEASE_V1 separately with329closed/19identityPASS and134targetedtests, literal typed qualifiers, fail-closed allowlist and immutable bundle; Workforce ten dependencies/evidence and seven result files remain exact. Each scope has only one real positive witness; identity positives synthetic. GeneralAtomicFact remains unqualified shadow, mainconsumerOFF; no coverage/precision/angle claim. Owner requests 2–3 different scope natures/architecture evidence before structured mechanism/verification, then structural drop-one novelty. No D-065–D-069 contestant full replay; full replay only at coherent semantic checkpoints;
- **687 is unmet. Luna tuning/testing and the old heartbeat are paused. No round 3 has started.** The next development step is meaningful new relationships/questions, not arbitrary pairs or renamed duplicates;
- preparation/root/reviewer costs must be separated from runtime costs. Code/Fly runtime inference is zero, but the whole pipeline is not measured as zero LLM cost. Fresh Luna chats do not guarantee provider cache misses;
- holdout/future data remains closed. Do not rerun or modify frozen round-2 results, return to native/API/login work, or promote development outputs to formal benchmark scores;
- future news/holdout evaluation needs a separately frozen protocol and appropriate state gates. The repeatedly inspected 686 records are development data; they cannot establish unseen/generalization results.

Read [current_state.md](current_state.md), [D-069 Product journal](journal/2026-10-04-d069-product-supported-scope.md), [Product scope](experiments/LAB-001-market-loom/PRODUCT_SCOPE_V4.md), [D-068 Workforce journal](journal/2026-10-04-d068-workforce-supported-scope.md), [Workforce scope](experiments/LAB-001-market-loom/WORKFORCE_SCOPE_V4.md), [casebook registry](experiments/LAB-001-market-loom/ATOMIC_CASEBOOK_V4.md), [qualification gate](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_V4.md) and [class ledger](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_GATE_V4.json) for the active route/next action. D-065/D-066/D-067 journals retain general shadow/gate history; [D-064 journal](journal/2026-10-04-d064-raw-v4-quality-checkpoint.md) records prior full replays. [PROJECT_PROGRESS_TH.md](PROJECT_PROGRESS_TH.md) and [MATRIX_EXPANSION_REPORT_V2.md](experiments/LAB-001-market-loom/MATRIX_EXPANSION_REPORT_V2.md) retain the earlier D-062 matrix-route history.

The exact next action is always authoritative in `current_state.md`.

## 11. Rules for future sessions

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
