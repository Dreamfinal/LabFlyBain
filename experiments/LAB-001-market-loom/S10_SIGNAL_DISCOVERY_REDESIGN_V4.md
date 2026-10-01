# LAB-001 — S10 Stream-First Signal Discovery Redesign

## Status

Owner intent frozen under D-035 before Protocol v3 design.

Machine-readable plan:

- `experiments/LAB-001-market-loom/signal_discovery_redesign_plan_v4.json`

## Why LAB-001 returns to S10

The owner clarified the actual FlyBrain role:

> Cheap fly-like circuitry should watch broad investment-information streams, notice where activity starts to look important, and route only those candidates to expensive semantic/editorial AI.

Protocol v2 drifted away from that goal by starting from known SEC events and constructing positive/negative episodes around those anchors.

That creates the wrong question:

> Given a known official event, can the detector see activity around it?

The corrected question is:

> While continuously watching the information stream without knowing future events, which emerging signals should be escalated for semantic investigation and possible article writing?

This changes candidate construction, ground truth, evaluation, and comparator semantics. It is a material protocol change, so LAB-001 must return from S20 to S10 before any benchmark work.

## Business pipeline

The intended newsroom path is:

```text
free investment-information streams
(news / social-community / official-primary)
        ↓
normalization + causal clustering / aggregation
        ↓
cheap detector
(Code or Fly)
        ↓
IGNORE / WATCH / ROUTE
        ↓
expensive LLM/editor only for routed candidates
        ↓
investigate significance / verify / decide whether to write
        ↓
article workflow
```

The cheap detector is not expected to write the story or understand all world knowledge.

Its job is attention allocation.

## Owner source gates remain simple

For this POC:

1. the information stream must be investment-relevant;
2. mandatory source/API/license access must cost $0.

Do not reintroduce the old production-like gates merely to start the experiment.

The POC does not need:

- exactly 100 issuers;
- 24 independent sources per issuer;
- production-scale publisher qualification;
- paid historical feeds;
- perfect global dedup before the first experiment.

Source terms still must be obeyed.

## What the detector may see

The detector may receive causal temporal features derived from information available up to the current decision time, for example:

- mention/activity volume;
- growth;
- acceleration;
- source/account diversity;
- cross-source or cross-platform spread;
- novelty;
- persistence;
- authoritative-source appearance if causally available.

The exact Protocol v3 feature schema is not frozen yet.

The detector must not receive:

- SEC labels;
- future market movement;
- future article outcomes;
- editorial-worthiness labels;
- future source records;
- labels derived from its own later routing decisions.

## What is wrong with Protocol v2

Protocol v2 is preserved for audit but is no longer executable as the future LAB-001 benchmark contract.

Do not continue using these v2 mechanisms as the scientific sampling frame:

- choosing SEC events first;
- selecting at most five positive SEC episodes per issuer/split;
- selecting matched negative episodes as the main evaluation universe;
- requiring the event to be source-observable before it is considered;
- judging the cheap detector only inside event-conditioned windows.

Those rules can make the detector look like an event recognizer rather than an independent signal-discovery/routing system.

## SEC 302 events are still useful

The live SEC acquisition was valid work.

The 302 current-report candidates already acquired are preserved.

Their role changes:

- **not input;**
- **not candidate selection;**
- **not the detector sampling frame;**
- **not permission to look only near known events.**

They may be used as a hidden auxiliary reference set after routing decisions are frozen.

Examples of legitimate questions:

- Did a detector route useful activity before or around an official event?
- How many official events had no routed signal?
- How early did the first routed candidate appear?

SEC is one evaluation lens, not the definition of all newsworthy stories.

## GDELT work is also preserved

The existing GDELT cache, D-014 surface matcher, acquisition code, and sidecar indexes remain reusable infrastructure.

Do not continue downloading GDELT files merely to finish the invalidated v2 SEC-episode plan.

Protocol v3 may reuse GDELT as the initial free news leg of the stream.

## Social/community and official source direction

The business target includes more than conventional news.

Protocol v3 must explicitly decide a bounded initial stream mix covering:

- news;
- social/community;
- official/primary information.

This does **not** authorize another endless source-search phase.

Default direction:

- reuse GDELT for the news leg;
- perform bounded discovery for one credible $0 social/community leg;
- use a free official/primary leg if it improves the stream or hidden evaluation without future leakage.

If a clean historical social stream is unavailable under the $0 rule, record that constraint explicitly and define the smallest staged POC that still tests stream-first routing. Do not silently substitute SEC-conditioned sampling.

## Candidate generation must be stream-first

Protocol v3 must freeze a candidate unit before outcomes are inspected.

Possible unit:

- entity × topic/cluster × causal time window.

Candidate construction may use deterministic clustering/aggregation of the incoming stream.

It must not use hidden evaluation labels to decide which parts of the stream become candidates.

This is where Code and Fly compete.

## Systems to compare

Protocol v3 should freeze serious versions of:

### Code-only

Strong classical temporal/statistical detector.

### Fly-only

Fly/connectome or fly-inspired temporal salience detector.

### LLM-everything

Expensive reference path that semantically reviews every eligible candidate unit.

This is not expected to be cheapest. It estimates the semantic upper-reference path.

### Code → LLM

Classical cheap prefilter routes a subset to the same semantic reasoner.

### Fly → LLM

Fly cheap prefilter routes a subset to the same semantic reasoner.

The downstream semantic model and editorial rubric must be equivalent between hybrids.

## What “good” should mean

The benchmark must answer business questions such as:

- How much expensive reasoning can be avoided?
- What fraction of routed candidates are actually worth investigating/writing?
- What important stories are missed?
- How early is the first useful route?
- Is Fly better than strong code at the same quality/cost constraint?
- Does Fly → LLM create a useful Cost–Time–Quality operating point?

## The hardest remaining design problem

The important open question is no longer source qualification or SEC acquisition.

It is:

> How do we define a hidden, reproducible reference for “this stream region contained an investment story worth editorial investigation/writing” without letting detector outputs decide what gets labeled?

Protocol v3 must solve this before S20.

Possible ingredients may include:

- blind editorial labeling of independently sampled stream regions;
- independently frozen important-story/event references;
- official events as one auxiliary anchor;
- stratified sampling that includes quiet and active stream periods independent of detector output.

No final labeling method is authorized by this redesign note alone.

## Metrics to freeze in Protocol v3

At minimum the design should cover:

### Quality

- routed-candidate editorial yield / precision;
- recall against independently defined important-story references;
- missed-story count/rate;
- false or low-value route burden.

### Time

- first useful route lead/lag;
- local decision latency;
- end-to-end route-to-editor latency.

### Cost

- cheap-detector compute;
- number/fraction of candidates sent to LLM;
- LLM requests/tokens/billed cost;
- projected cost per 1,000 stream units and at newsroom scale.

## Anti-loop rules

Do not resume:

- production-perfect source architecture research;
- 100-issuer qualification;
- SEC-conditioned episode construction;
- mass GDELT downloads solely to finish Protocol v2;
- repeated redesign driven by observed model performance.

Protocol v3 should be the next bounded design checkpoint.

## State transition

Transition now:

- from: **S20 — EXPERIMENT_LOCKED**
- to: **S10 — LAB_READY / redesign_required_signal_discovery**

Protocol v2, its configs, SEC acquisition, and implementation remain preserved for audit/reuse.

No benchmark has been run, so there is no benchmark evidence to invalidate or discard.

## Exact next action for the next session

1. Start from this redesign and D-035.
2. Define the stream-first candidate unit without hidden labels.
3. Define the bounded free source mix: reuse GDELT news and evaluate the minimum viable social/community + official legs.
4. Define independent blind editorial-worthiness/reference labeling.
5. Freeze Code, Fly, LLM-everything, Code→LLM, and Fly→LLM competitors.
6. Freeze causal input schema, chronological splits, Cost–Time–Quality metrics, leakage rules, and numeric go/no-go thresholds.
7. Write and lock Protocol v3.
8. Only then return to S20.
