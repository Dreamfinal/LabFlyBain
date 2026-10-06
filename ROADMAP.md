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

## 5. LAB-001 — Fly Characterization Program

### Purpose

D-070 returns LAB-001 to the first research question before more angle-pipeline
engineering:

> Under equal structured sensory input and equal resource budgets, where does a
> Fly/connectome controller outperform, degrade more gracefully than, or add
> useful non-overlapping detections to bounded deterministic Code?

The previous looming/market-stream idea remains biological background, not the
main A5 contestant or another active test at D-073.

### Arena A — Characterization

D-083 current scope: **A5 Habituation/Re-novelty is the sole active experiment**,
canonical **S60 — BENCHMARK_READY**, under frozen A5_PROTOCOL_V1. D-077/D-078
Code remains immutable; D-079 qualified/froze reproducible PN24 Fly on dev only.
D-080 independently accepted the D-079 Fly freeze; D-082 validated D-081's
15.625ms local process-CPU timing diagnosis and applied frozen Section 9's
INCONCLUSIVE handling. D-083 records the owner's business-priority replan:
**timer resolution is not a stop-work gate**. Seconds-class full wall time remains
operationally interesting, while unresolved fine CPU timing cannot support a
speed/cost advantage. D-084 completes the dev-only shared fair-input, conformance and measurement harness. The final acceptance shape is 336 dev streams, 5 fresh repetitions and 2 frozen controllers = 3,360 fresh controller processes; 688,128 quality rows counted once; 3,440,640 warm-up-discarded rows; 3,440,640 quality-verification rows; 240 F11 regular/jitter checks; and 169,370 UNKNOWN no-update rows. No locked benchmark or comparative result exists.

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

## 6. Paused angle-generation development route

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

The paused route can be reopened only by an owner decision after characterization
clarifies where Fly should sit in the newsroom architecture.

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

**Status:** A5 S10 exit completed at **D-073** by owner-approved exact protocol
freeze. D-073 advanced A5 to S20; after D-075 the canonical state is S30.
Dedup is planned/deferred and
unfrozen, not simultaneously active S10; reopening requires fresh S10 protocol
work. Angle work and Luna remain paused; historical qualified bundles and Supply
archive remain preserved. Freeze alone is not a benchmark or reproducibility result.

### S20 — EXPERIMENT_LOCKED
Protocol is frozen. Build data/harness exactly to the protocol.

**Status:** **completed for frozen A5 Protocol V1 at D-075**. D-074 built the
deterministic generator/schema/materialization and two identical sealed builds:
312 dev/832 locked primary runs plus 24/64 F11 jitter twins. D-075 independently
revalidated the sealed data, exact regeneration, protocol/runtime/source pins,
payload boundary and allowed-prefix target consistency, satisfying the S20 exit
gate. No contestant/calibration/benchmark has run.
Historical Phase-A S20 under D-040/D-041 and its v3.1 GDELT materialization remain
history, not the A5 dataset or main contestant. Prospective HN/social work is deferred.

### S30 — DATA_READY
Dataset, labels, temporal ordering, and split integrity are validated.

**Status:** **completed for A5 Protocol V1 at D-076**. Independent final labels,
128-known-OBS stable-context eligibility, materiality/raw-loss accounting, UNKNOWN
history, family/gap/twin weighting, minimum evidence and dev/locked split integrity
all pass on both sealed D-074 builds with byte-identical S30 outputs.

### S40 — BASELINES_READY
Build/freeze strong Code and LLM baselines first. The fly system must beat a serious alternative, not a weak strawman.

**Status:** **completed for A5 Protocol V1 at D-077**. One isolated dev-only
32-config Code cycle selected/froze CALIBRATION_QUALIFIED config 21; two selected
replays and numeric/resource checks pass. S40 exit is reproducible/frozen Code;
Luna remains paused. See D-077 checkpoint and journal.

### S50 — FLY_READY
Implement the selected fly/connectome path and freeze encoding/parameters without touching holdout outcomes.

**Status:** completed D-079: exact PN24, .05/.01,KC OFF,one isolated dev threshold
cycle,CALIBRATION_QUALIFIED and two semantically verified frozen replays.

### S60 — BENCHMARK_READY
Prove all systems receive fair inputs and all Cost/Time/Quality instrumentation is working.

**Status:** completed at D-088. Independent Rex/GPT review accepts D-087 as
the certifying S60 replacement: the D-085 clean-start chronology is independently
reconstructed, the unchanged D-084 full verifier passes again, fresh conformance
passes 54/54, and frozen/locked boundaries remain unchanged. Canonical state
transitions **S60 -> S70**. D-084 Final3 remains rejected historical mechanics
evidence; D-087 is the accepted certifying run. Fine CPU timing/cost remains
INCONCLUSIVE and no winner exists.

### S70 — RUNNING
Execute the frozen final benchmark.

**Status:** D-091 completed D-090's one authorized fresh whole-stage restart
under unchanged A5 Protocol V1. The sealed run contains 896 locked
streams and 8960 fresh processes; `complete.json` exists,
structural verification passed, and conformance passed 54/54. D-092 has now
completed the frozen S80 analysis and advanced canonical state to **S90 — DECISION**.
See the [D-091 journal](journal/2026-10-06-d091-authorized-s70-fresh-execution.md) and
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json).

### S80 — ANALYZING
Analyze results; do not retune to make a preferred system look better.

**Status:** completed at D-092 using only accepted D-091 locked evidence and frozen D-076 labels. Both controllers pass safety, but Fly fails the declared quality-advantage gate: recall and stable false-request rate tie, while deadline delivery is lower (Fly 0.9330 vs Code 0.9955; Fly-minus-Code 95% CI [-0.0729,-0.0506]). CPU cost remains INCONCLUSIVE. No subgroup advantage passes. Canonical state advances to **S90 — DECISION**.

### S90 — DECISION
Apply the frozen evidence rather than extending A5 after seeing results:
- if Code matches/dominates Fly on usable quality, time and resources, **park A5** and record the negative result; Protocol V1 may motivate A2 fixed attention-budget only as a new fair protocol;
- if Fly passes a declared non-dominated advantage gate, record the bounded regime and decide whether a next lab is justified;
- redesign, Code+Fly complementarity, semantic dedup, KC routing or other new hypotheses require a new versioned protocol;
- consider a limited newsroom shadow pilot only when the preceding evidence justifies it.

### S99 — ARCHIVED
Preserve final evidence and decisions.

## 10. Current position

The lab infrastructure and D-063–D-069 angle-development evidence are preserved.

Canonical repository:
- GitHub: Dreamfinal/LabFlyBain
- Local: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain

Current state:
- **S90 — DECISION / D-092 S80 analysis complete; no declared Fly quality or cost advantage; recommendation is park A5 without retuning**;
- **D-092 analysis:** [journal](journal/2026-10-06-d092-s80-locked-analysis.md), [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json);
- **D-091 complete-run journal and checkpoint:** [journal](journal/2026-10-06-d091-authorized-s70-fresh-execution.md), [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json);
- **D-089 aborted-run journal and checkpoint:** [journal](journal/2026-10-06-d089-s70-locked-execution.md), [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/checkpoint.json);
- **A5 Habituation/Re-novelty is the sole active protocol/experiment**;
- its approved pair is A5-Fly-AL2020-PN24-V1 vs A5-Code-Adaptive24-V1;
  A5-Engineered is not a contestant; LPLC2 v3.1 is not main A5-Fly;
- Arena B Dedup/Novelty is planned/deferred + unfrozen, with no active state;
  reopening requires new protocol work from canonical S10;
- other characterization hypotheses remain backlog;
- **Luna is paused and not a contestant**;
- D-063–D-069 angle generation is paused. The >=687 usable-angle target remains
  unresolved business history and is not a D-070 success metric;
- D-068 Workforce and D-069 Product bundles remain immutable historical assets;
- no third scope, mechanism layer, structural drop-one or 686 angle replay is
  active;
- Supply WIP discovered during replan is preserved on branch
  archive/d069-supply-scope-wip-pre-d070, commit d65216c;
- D-084 Final3 remains rejected historical mechanics evidence under D-085;
  D-087 is the accepted S60 certifying replacement; D-091 is the accepted
  complete locked benchmark; D-092 finds no declared Fly quality/cost advantage.

Read current_state.md,
journal/2026-10-06-d092-s80-locked-analysis.md,
experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json,
journal/2026-10-06-d091-authorized-s70-fresh-execution.md,
experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json,
journal/2026-10-06-d088-independent-d087-s60-exit-pass.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d087-review-d088/checkpoint.json,
journal/2026-10-06-d087-lean-corrective-s60-replacement.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/checkpoint.json,
journal/2026-10-06-d086-owner-lean-s60-to-s90-replan.md,
journal/2026-10-05-d085-independent-d084-s60-exit-review.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d084-review-d085/checkpoint.json,
journal/2026-10-05-d083-owner-s60-business-priority-replan.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d083/checkpoint.json,
journal/2026-10-05-d082-independent-d081-s60-review.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d081-review-d082/checkpoint.json,
journal/2026-10-05-d081-a5-s60-timing-blocker.md,
experiments/LAB-001-fly-characterization/manifests/a5-s60-d081/checkpoint.json,
journal/2026-10-05-d080-independent-d079-fly-review.md,
experiments/LAB-001-fly-characterization/manifests/a5-s50-d079-review-d080/checkpoint.json,
journal/2026-10-05-d079-a5-s50-fly-baseline-freeze.md,
experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json,
journal/2026-10-05-d078-independent-d077-code-review.md,
experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json,
journal/2026-10-05-d077-a5-s40-code-baseline-freeze.md,
experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json,
journal/2026-10-05-d076-a5-s30-data-validation-s40-transition.md,
journal/2026-10-05-d075-a5-s20-independent-audit-s30-transition.md,
journal/2026-10-05-d074-a5-s20-data-materialization.md,
journal/2026-10-05-d073-a5-protocol-v1-freeze.md and
experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json,
then the exact pinned D-072 content. D-070 plans are background/deferred history.

Historical D-063–D-069 journals, Atomic qualification artifacts, matrix artifacts
and qualified scope bundles remain available for audit but are not the active
handoff path.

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
