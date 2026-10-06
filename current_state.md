---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: UNFROZEN_S10
state_id: S10
state: LAB_READY
status: d094_bluesky_candidate_protocol_v1_draft_not_frozen
last_updated: 2026-10-06
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

D-093 archives A5 after the locked D-092 result and opens the actual newsroom
social-signal use case. D-094 performs the first fresh-2026 LAB-002 source review,
runs bounded no-auth stream mechanics probes, and creates a non-frozen Protocol
V1 draft.

**A5 Habituation/Re-novelty is archived at S99.** Its frozen result is preserved:
Fly demonstrates the intended habituation/recovery dynamics but does not pass a
declared quality or cost advantage under A5 Protocol V1. A5 must not be retuned.

The sole active canonical experiment is:

**LAB-002 — Social News Radar / S10 — LAB_READY**

LAB-002 remains **unfrozen**. D-094 selects Bluesky Jetstream live only as the
provisional source for continued S10 development. Source, cluster thresholds,
contestant parameters, reference process, split and numeric gates are not Protocol
V1 until the remaining S10 evidence/checklist passes.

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

## D-094 S10 progress

Fresh 2026 review:
- **Bluesky Jetstream live**: provisional S10 development source;
- Hacker News: prospective first-observed fallback;
- Reddit: rejected for this POC under current commercial/access terms;
- Stocktwits: rejected because new API registrations remain closed;
- Mastodon: not selected because public/auth/federation coverage is
  instance-dependent.

A 20.008-second posts+reposts mechanics probe observed 1,353 messages: 743 post
commits and 601 repost commits. A deliberately simple lexical feasibility cluster
over 277 declared-English post creates produced 272 clusters and only three
multi-post clusters. This is mechanics/design evidence only, not a benchmark.

The design implication is to use native repost/quote target URI, exact normalized
text and canonical URL as strong anchors before bounded lexical similarity.

The current non-frozen signal draft has eight shared numeric fields:
- original post count;
- repost count;
- unique accounts;
- unique external domains;
- novel-anchor fraction;
- idle time;
- cluster age;
- coverage state.

Code and Fly should receive the same small causal sequence and maintain their own
temporal state. The current V1 draft recommends omitting Code+Fly unless a
deterministic hybrid rule is deliberately frozen before S20.

Proposed business gates remain **not frozen**:
- >=95% Story Recall within 30 minutes;
- >=50% workload reduction to justify continuation;
- >=70% workload reduction as pilot-worthy;
- Fly continues only for a declared non-dominated result versus Code.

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
3. Code+Fly only if deliberately included and frozen before S20.

Route-All → LLM is the workload/cost reference workflow, not a radar contestant.

The primary decision surface is **Story Recall vs LLM Workload**.

No locked-data or newsroom-performance claim exists in S10.

## Main evidence / plan

- [D-094 journal](journal/2026-10-06-d094-lab002-s10-source-cluster-protocol-draft.md)
- [D-094 checkpoint](experiments/LAB-002-social-news-radar/manifests/d094-s10-protocol-draft/checkpoint.json)
- [Fresh 2026 source review](experiments/LAB-002-social-news-radar/S10_SOURCE_FEASIBILITY_2026.md)
- [Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md)
- [Machine-readable Protocol V1 draft](experiments/LAB-002-social-news-radar/protocol-v1-draft.json)
- [D-093 journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)
- [LAB-002 S10-open checkpoint](experiments/LAB-002-social-news-radar/manifests/d093-s10-open/checkpoint.json)
- [LAB-002 S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md)

## Exact next action

Stay in **S10**.

1. Run a bounded development-only Bluesky Jetstream capture using posts + reposts
   and the provisional causal semantics.
2. Validate reconnect/coverage and idempotent event folding.
3. Materialize the strong-anchor + lexical-fallback clustering path.
4. Blind-audit same-topic pair precision and reference-story fragmentation.
5. Audit whether the >=2-distinct-account/30-minute eligibility rule hides
   material single-source stories.
6. Size reference workload and freeze one fixed warm-up/dev/locked duration.
7. Freeze exact lexical threshold/window, Code/Fly calibration budgets, hidden
   reference handling, downstream payload/tokenizer and numeric business gates.
8. Only after every S10 freeze item is explicit, write LAB-002 Protocol V1 and
   transition S10 -> S20.

Do not implement/tune contestants on a locked set and do not claim newsroom
performance before Protocol V1 is frozen and the later state sequence is run.
