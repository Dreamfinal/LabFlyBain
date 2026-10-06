# D-093 — Archive A5; open LAB-002 Social News Radar at S10

Date: 2026-10-06, Asia/Bangkok.
Base commit:
`5236271211474a55d67fdce07fed9e76dbf54b12` (D-092 S80 analysis).

## Owner decision

The owner accepts the D-092 recommendation to stop forcing A5 after the locked
negative superiority result and redirects the lab to the actual newsroom use case:
cheap continuous monitoring of social/community signal before expensive LLM
reasoning.

Two lifecycle actions are recorded:

1. **A5 Habituation/Re-novelty closes S90 -> S99 — ARCHIVED.**
2. **LAB-002 Social News Radar opens at S10 — LAB_READY.**

There is one active canonical experiment after this checkpoint: LAB-002.

## Why A5 closes

A5 produced valid useful evidence:
- Fly PN24 demonstrated the intended habituation and long-gap recovery dynamics;
- both frozen controllers detected scored material onsets;
- Fly did not pass a declared quality advantage;
- formal CPU cost advantage remained INCONCLUSIVE;
- the common 4/64 attention budget exposed a transient-request burden that hurt
  Fly delivery, especially F10.

The correct scientific response is to preserve the result, not tune A5 after
seeing locked outcomes.

A5 source, raw evidence, manifests, analysis and decisions remain immutable audit
history. D-093 changes no A5 metric, threshold, contestant or interpretation.

## New business question

The production problem is not "can Fly beat Code on A5?"

The newsroom may observe a very large social stream. Sending every post/topic to
an LLM wastes tokens, time and money.

LAB-002 asks:

> Can a cheap stream-first radar watch social/community activity, notice which
> topics are becoming interesting now, and route only a small shortlist to
> expensive LLM/editorial reasoning without missing stories worth investigating?

North Star:

> **Minimize downstream LLM workload while preserving story recall.**

## Role separation

Fly is not a language model and is not asked to:
- understand raw prose deeply;
- verify a claim;
- decide market causality;
- write the article;
- make the final editorial decision.

The intended stack is:

```text
social stream
→ cheap shared normalization/clustering
→ cheap numeric topic signals
→ Code / Fly / Code+Fly radar
→ shortlist
→ LLM/editor verifies and writes
```

This keeps the expensive semantic work downstream.

## LAB-002 S10 boundaries

LAB-002 begins **unfrozen**. D-093 does not choose a social provider, cluster
algorithm, signal schema, Fly mapping, Code parameters, threshold, label process,
split, or numeric win criterion.

Those choices must be frozen in S10 before S20 implementation/collection.

The existing owner constraint that experimental acquisition/reproduction access
must cost **$0** is carried forward. Paid plans, trials, credits, sales evaluation
access and historical-data add-ons do not qualify.

Prior D-035/D-036 stream-first/social research is useful background, but its
provider availability, terms and protocol are not silently reactivated in 2026.
LAB-002 requires a bounded fresh source-feasibility check.

## Planned contestants

Primary radar contestants:
- strong bounded **Code Radar**;
- **Fly Radar**;
- deterministic **Code+Fly Radar** only if its rule is frozen before locked
  evaluation.

Route-All→LLM is the downstream workload/cost reference, not a radar contestant.

An LLM may be used later for blind offline editorial reference/adjudication or
downstream newsroom simulation, but may not pre-read every social item and
perform the filtering being attributed to the radar.

## Primary decision surface

The primary result will be a **Story Recall vs LLM Workload** tradeoff, not an
A5 scheduler score.

S10 must freeze exact definitions for:
- Story Recall;
- LLM Workload Rate / Reduction;
- downstream token reduction under one fixed payload;
- Time-to-Route;
- false/waste escalations;
- clustering coverage/error;
- radar compute/resource cost.

A5 taught that stable false-request rate can hide harmful transient request
bursts. LAB-002 therefore measures total escalation burden and burstiness
directly.

## Data principle

Candidate creation must remain stream-first:
- observe every eligible social/topic unit in chronological order;
- do not preselect only items that later became news;
- no hidden label/future outcome is contestant input;
- use a dev period for design/calibration and a later locked period for final
  replay/evaluation.

If causal historical social data cannot be obtained under the $0/reproducible
rule, use a bounded prospective first-observed collection. Do not fabricate
historical causality from mutable current snapshots.

## Anti-overengineering rule

LAB-002 should answer the radar question before becoming a production social
platform.

The smallest credible POC is preferred:
- one bounded social/community surface;
- one cheap deterministic clustering path;
- one small numeric signal schema;
- Code, Fly, optional frozen hybrid;
- one blind hidden reference process;
- one locked replay.

Do not add paid embeddings, large semantic agents, graph layers, many sources or
production dashboards before they are needed to answer the experiment.

## New source-of-truth artifacts

- `experiments/LAB-001-fly-characterization/manifests/a5-s99-d093/checkpoint.json`
- `experiments/LAB-002-social-news-radar/S10_PLAN_V0.md`
- `experiments/LAB-002-social-news-radar/s10-plan-v0.json`
- `experiments/LAB-002-social-news-radar/manifests/d093-s10-open/checkpoint.json`

The LAB-002 V0 plan files are planning artifacts, **not Protocol V1 freeze**. The two checkpoint files record the A5 closure and LAB-002 S10 opening only.

## Exact next action

Remain at **LAB-002 S10 — LAB_READY**.

Next session should:
1. verify current 2026 $0/reproducible social/community source options;
2. choose the smallest credible causal source surface;
3. design/test the cheap topic/cluster unit on development-only data;
4. specify the shared numeric signal schema;
5. define blind hidden editorial reference labels;
6. propose numeric Story Recall / LLM Workload continuation and kill gates;
7. freeze LAB-002 Protocol V1 only after those choices are explicit.

Do not enter S20 until the generic S10 exit gate is satisfied.
