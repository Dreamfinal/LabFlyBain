---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d093_a5_archived_lab002_social_news_radar_open
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-093 records the owner decision to stop forcing A5 after the locked D-092 result
and redirect the lab to the actual newsroom social-signal use case.

**A5 Habituation/Re-novelty is archived at S99.** Its frozen result is preserved:
Fly demonstrates the intended habituation/recovery dynamics but does not pass a
declared quality or cost advantage under A5 Protocol V1. A5 must not be retuned.

The sole active canonical experiment is now:

**LAB-002 — Social News Radar / S10 — LAB_READY**

LAB-002 is currently **unfrozen**. No source, topic/cluster method, signal schema,
contestant parameters, labels, threshold, split or numeric win gate has been
frozen yet.

## Business question

Can a cheap stream-first radar continuously watch social/community activity,
notice which topics are becoming interesting now, and route only a small
shortlist to expensive LLM/editorial reasoning without missing stories worth
investigating?

North Star:

> **Minimize downstream LLM workload while preserving story recall.**

Intended architecture:

```text
social/community stream
→ cheap shared normalization + exact/repost dedup
→ cheap shared topic/cluster construction
→ shared numeric topic signal
→ Code / Fly / optional frozen Code+Fly radar
→ ROUTE shortlist
→ LLM/editor investigates, verifies and writes
```

Fly is an attention/signal controller, not a language-understanding or article-
writing system.

## Binding S10 boundaries

- required experimental acquisition/reproduction access must cost **$0**;
- do not use a paid API, trial, temporary credit, historical add-on or sales
  evaluation access;
- contestant input must be causal; mutable current snapshots are not valid
  historical replay unless the frozen protocol can reconstruct causal state;
- no hidden label/future outcome may create/select contestant candidates;
- do not use an LLM to pre-read every social item and secretly perform the radar;
- prior D-035/D-036 social/stream-first work is background/reusable research only,
  not an automatically reactivated protocol or provider choice;
- LAB-002 must remain small enough to answer the radar question before becoming a
  production social platform.

## Planned comparison

Primary radar contestants:
1. strong bounded Code Radar;
2. Fly Radar;
3. deterministic Code+Fly Radar only if frozen before locked evaluation.

Route-All → LLM is the workload/cost reference workflow, not a radar contestant.

The primary decision surface will be **Story Recall vs LLM Workload**.

S10 must freeze exact definitions for Story Recall, workload/token reduction,
Time-to-Route, waste/false escalation, clustering quality, resource cost and
numeric continuation/kill criteria before S20.

## Main evidence / plan

- [D-093 journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)
- [A5 S99 archive checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s99-d093/checkpoint.json)
- [LAB-002 S10-open checkpoint](experiments/LAB-002-social-news-radar/manifests/d093-s10-open/checkpoint.json)
- [LAB-002 S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md)
- [LAB-002 machine-readable S10 plan](experiments/LAB-002-social-news-radar/s10-plan-v0.json)
- [D-092 A5 result](experiments/LAB-001-fly-characterization/manifests/a5-s80-d092/checkpoint.json)

## Exact next action

Stay in **S10**.

1. Perform a bounded fresh-2026 review of $0, reproducible social/community
   source options.
2. Select the smallest credible causal source surface.
3. Design/test one cheap topic/cluster method using development-only data.
4. Define the small shared numeric topic-signal schema.
5. Define blind hidden editorial reference labels/adjudication.
6. Propose exact numeric Story Recall / LLM Workload continue and kill criteria.
7. Freeze LAB-002 Protocol V1 only after all S10 exit-gate choices are explicit.

Do not implement/tune contestants on a locked set and do not claim newsroom
performance before Protocol V1 is frozen and the later state sequence is run.
