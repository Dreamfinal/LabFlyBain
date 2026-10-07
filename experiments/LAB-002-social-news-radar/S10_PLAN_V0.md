# LAB-002 — Social News Radar — S10 Plan V0

Date: 2026-10-06
Status: **S10 DRAFT / NOT FROZEN**

**D-107 supersession note:** this V0 file remains historical planning background.
For the active LAB-002 strategy, D-107 supersedes the archive/stream-first
architecture, source policy and exact-next-work sections with Fly-driven Browser
Scout semantics. Read S10_BROWSER_SCOUT_REPLAN_D107.md and the current Protocol V1
draft before acting on this file.

Owner intent: use a cheap Fly/Fly-inspired attention controller to decide where
expensive LLM/editorial reasoning should look while browsing social surfaces.

## 1. Business question

The newsroom may receive far more social posts/events than an LLM can
economically inspect one by one.

LAB-002 asks:

> Can a cheap stream-first radar reduce the amount of social activity sent to
> expensive LLM/editorial reasoning while still catching the stories that should
> become news, and can Fly add value beyond strong simple Code?

North Star:

> **Minimize LLM workload while preserving story recall.**

This is not a language-understanding contest. Fly is not asked to decide whether
a claim is true, explain why a market moved, or write an article.

## 2. Intended newsroom architecture

```text
Social/community stream
        ↓
shared cheap normalization + exact/repost dedup
        ↓
shared cheap topic/cluster construction
        ↓
shared cheap causal evidence encoding
(temporal + sparse observed text/source/URL structure; no semantic oracle)
        ↓
Code / Fly / Code+Fly radar
        ↓
small ROUTE shortlist
        ↓
LLM/editor investigates, verifies, decides, writes
```

The expensive semantic step happens **after** the radar.

## 3. What the radar is allowed to see — D-103 correction

The contestants must receive the same **evidence-only** causal representation.
The shared front end may encode what was actually observed, but it may not
compute the editorial answer for them.

Candidate V1 evidence families:
- temporal activity: original/repost counts, unique accounts, unique domains,
  anchor novelty, idle time, cluster age, and coverage state;
- raw source identity in deterministic bounded form, not an authority score;
- deterministic sparse hashes of normalized observed text tokens, preserving
  hashtags, cashtags, and numbers;
- deterministic sparse hashes of observed URL host/path tokens;
- native repost/quote/anchor relationships.

The fixed-dimensional encoding and resource bound must be frozen before S20.
It must be cheap, deterministic, label-independent, and causal.

Forbidden before the radar:
- LLM classification/summarization/relevance scoring;
- pretrained semantic embeddings/rerankers;
- precomputed News Value, importance, impact, authority, or market-relevance
  scores;
- hidden labels, future outcomes, or future hydration.

News Value theory is a hidden teacher/evaluation rubric. Development/reference
judges may use it to decide ROUTE/WATCH/IGNORE and record reasons, but those
answers are never contestant inputs.

## 4. Topic/cluster boundary

This is the most important S10 design problem.

LAB-002 must not assume that an LLM has already solved topic discovery.

Before S20, freeze one bounded cheap clustering method. The preferred design
order is:
1. exact/repost dedup;
2. normalized entities/terms/URLs/hashtags and deterministic lexical signatures;
3. bounded cheap similarity only if needed;
4. no paid embedding/API dependency in the radar path.

The experiment must measure clustering errors separately from radar errors.

## 5. Contestants

Primary radar contestants:
1. **Code Radar** — strong bounded statistical/rule baseline on the shared signal.
2. **Fly Radar** — temporal habituation/re-novelty controller on the same signal.
3. **Code+Fly Radar** — deterministic hybrid if its rule is frozen before locked evaluation.

The previously tested PN24/A5 Fly may be reused as a known mechanism or starting
reference, but LAB-002 is a new protocol. A5 thresholds, 4/64 scheduler, F01-F13
arena, and A5 advantage gates do not transfer automatically.

**Route-All → LLM** is the workload/cost reference workflow, not a radar
contestant.

No production LLM is allowed to pre-read every social item and secretly perform
the filtering that LAB-002 is supposed to test.

## 6. Source policy

The owner's existing experimental constraint is carried forward:

- required acquisition/reproduction access must cost **$0**;
- no paid API plan, historical add-on, temporary credit, free trial, sales
  evaluation access, or payment commitment may be required;
- source use must be legally/reproducibly suitable for the experiment;
- causal timestamps and immutable/first-observed semantics must be available.

Do not freeze a social provider in V0.

S10 should first check the smallest credible source surface. Reuse earlier
D-035/D-036 source research only as background. Do not assume 2026 availability
or terms are unchanged.

If no credible causal historical social archive exists under the $0 rule,
prefer a bounded prospective first-observed collection over pretending that a
mutable current API snapshot is historical replay.

**Historical note:** D-102 once made Jetstream sealed history the preferred
scientific path, but D-106 later found that exact strict-prefix history
incompatible with the reviewed public retention contract. D-107 supersedes this
source strategy. Read S10_BROWSER_SCOUT_REPLAN_D107.md for active source/evidence
semantics. D-102 remains evidence only.

## 7. Data design

Preferred evidence shape:

### Development
A causal stream used to build/freeze:
- clustering;
- signal features;
- Code parameters;
- Fly mapping/parameters;
- hybrid rule.

### Locked evaluation
A later time block hidden from all tuning.

Every radar processes the same chronological cluster signal.

The locked evaluation should retain every eligible cluster, not only clusters
that later became news. Otherwise the experiment would preselect the answer.

## 8. Hidden reference / ground truth

After the stream is fixed, create an independent hidden editorial reference for
whether a cluster deserved expensive investigation.

Proposed labels:
- **ROUTE** — enough signal that an editor/LLM should investigate now;
- **WATCH** — interesting but not yet worth expensive investigation;
- **IGNORE** — noise/repetition/low-value activity;
- **UNCERTAIN** — reference cannot confidently decide.

The exact taxonomy and adjudication method are S10 work and must freeze before
locked evaluation.

Reference judges must not see contestant scores/routes.

D-103 uses News Value theory here, on the hidden teacher/evaluator side. Judges
may record hidden reasons such as material change, trader consequence,
magnitude, novelty, timeliness, prominence/relevance, and evidence credibility.
These reasons support training/evaluation and failure analysis; they are not
collapsed into a runtime score for Code/Fly.

Later information may be used by the evaluator only if the frozen protocol
explicitly permits it for retrospective ground truth; contestants never receive it.

## 9. Primary business metrics

The main result should be a **Story Recall vs LLM Workload** curve.

Definitions to freeze in S10:
- Story Recall = fraction of reference ROUTE stories surfaced in time;
- LLM Workload Rate = fraction of eligible clusters escalated to downstream LLM;
- LLM Workload Reduction = 1 - workload rate versus Route-All;
- LLM Token Reduction = estimated or measured downstream input-token reduction
  under one frozen payload contract;
- Time-to-Route = first eligible social signal → first radar escalation;
- Waste = escalations that the hidden reference says did not require LLM work.

Report multiple recall operating points rather than hiding the tradeoff behind
one threshold.

## 10. Secondary metrics

Also retain:
- precision / false escalation rate;
- duplicate/repost leakage into the shortlist;
- source/account diversity at escalation;
- alert bursts per topic;
- re-novelty after quiet periods;
- missed-story taxonomy;
- CPU time, full wall time and memory for the radar;
- throughput per 1,000 social observations/clusters;
- clustering coverage and clustering error;
- Code/Fly overlap and unique useful catches.

Cost must include the cheap preprocessing/radar layer plus projected downstream
LLM workload. Do not count only the Fly core while hiding an expensive front end.

## 11. What counts as a useful Fly result

LAB-002 is not required to make Fly win.

Useful outcomes include:
- Fly reduces LLM workload at the same story recall versus Code;
- Fly detects valuable re-emergent signals earlier than Code;
- Code+Fly creates a non-dominated recall/workload/latency point;
- Fly is dominated and should not be used in this role.

A biological curiosity without newsroom value is not a win.

## 12. Lessons carried from A5

Keep:
- frozen dev/locked discipline;
- equivalent causal input;
- reproducible replay;
- strong Code baseline;
- habituation/recovery as a plausible Fly mechanism;
- explicit negative-result policy.

Do not carry:
- A5 synthetic F01-F13 families as the business task;
- the 4/64 scheduler;
- A5 quality/cost gates;
- A5 thresholds;
- the assumption that stable false requests are the only waste;
- any attempt to retune A5 after its locked result.

Important A5 lesson for LAB-002:
Fly can produce many transient requests even when stable false-request rate is
zero. LAB-002 must therefore measure **total escalation burden and burstiness**
directly.

## 13. State path

### S10 — LAB_READY
Current state.

Freeze before exit:
- exact business hypothesis;
- selected free social/community source(s);
- causal collection/replay semantics;
- topic/cluster unit;
- shared evidence-only sensory schema;
- contestants;
- hidden reference taxonomy/process;
- dev/locked split;
- Story Recall vs LLM Workload metrics;
- numeric continue/stop criteria.

No benchmark claim in S10.

### S20 — EXPERIMENT_LOCKED
Implement/seal acquisition, clustering, signal materialization and hidden-label
pipeline only.

### S30 — DATA_READY
Validate chronology, coverage, cluster quality, labels and leakage.

### S40 — BASELINES_READY
Implement/calibrate/freeze Code Radar on development only.

### S50 — FLY_READY
Implement/map/calibrate/freeze Fly Radar on development only.

### S60 — BENCHMARK_READY
Freeze/verify Code+Fly hybrid if retained and prove common replay/instrumentation.

### S70 — RUNNING
Run the locked chronological replay exactly once under the frozen protocol.

### S80 — ANALYZING
Calculate predeclared Story Recall / LLM Workload / Time / Cost results.

### S90 — DECISION
Ship/pilot, redesign as a new protocol, or stop.

## 14. S10 anti-overengineering rule

Do not turn LAB-002 into a production social-search platform before answering the
radar question.

The smallest credible POC wins:
- one bounded social/community surface is enough to start;
- one cheap frozen clustering method;
- one small bounded evidence-only sensory schema;
- Code, Fly, and optional frozen hybrid;
- one hidden reference process;
- one locked replay.

Do not add more sources, embeddings, graph layers, semantic agents, or dashboards
merely because they could be useful later.

## 15. Exact next work

1. Perform bounded 2026 source feasibility review under the $0/reproducible rule.
2. Choose the smallest credible causal social/community stream.
3. Design the cheap topic/cluster unit and evidence-only sensory schema using
   a small development-only sample.
4. Draft exact reference labels and blind adjudication process.
5. Propose numeric Story Recall / LLM Workload continuation and kill criteria.
6. Only then freeze LAB-002 Protocol V1 and transition S10 → S20.

Until that freeze, do not implement/tune Code/Fly against a hidden final set and
do not claim newsroom performance.
