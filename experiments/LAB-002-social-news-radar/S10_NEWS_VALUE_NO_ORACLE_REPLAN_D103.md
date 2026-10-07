# D-103 — LAB-002 no-oracle News Value replan

Date: 2026-10-07, Asia/Bangkok.
Status: **S10 / LAB_READY / UNFROZEN**.

D-103 amends D-102; it does not discard historical replay, causality,
anti-cherry-pick, clustering, reference-supply, or development/locked rules.

The owner correction is operational:

> The radar itself must decide what deserves expensive attention. An LLM may
> investigate after ROUTE, but may not pre-read the stream and tell Code/Fly
> what is newsworthy.

## 1. Production question

LAB-002 is not a test of whether Code/Fly can threshold an editorial score that
another model already computed.

The production question is:

> Can strong cheap Code or Fly/Fly-inspired dynamics identify which social
> stories deserve expensive LLM/editor investigation directly from cheap causal
> observations, while suppressing socially loud but low-value activity?

Target deployment path:

    social/community evidence
            ↓
    cheap deterministic folding / dedup / clustering
            ↓
    cheap deterministic evidence encoding
            ↓
    Code or Fly radar
            ↓
    small ROUTE shortlist
            ↓
    LLM/editor investigates, verifies, decides and writes

There is no LLM, embedding model, semantic API, or editorial oracle before the
radar output in the production path.

## 2. Hard no-oracle contract

Before Code/Fly emits a route decision, the shared path may use only information
causally observable from the source stream and deterministic cheap transforms.

Forbidden pre-radar shortcuts include:
- LLM classification, summarization, or relevance scoring;
- pretrained semantic embeddings or rerankers;
- externally produced News Value, impact, importance, authority, or
  market-relevance scores;
- hidden reference labels, adjudication, later outcomes, or future hydration;
- answer-derived keyword/issuer rules disguised as neutral sensory input.

Offline blind judging is allowed only to create development/reference truth and
evaluate contestants. Those judgments never enter the runtime input stream.

## 3. Role of News Value theory

News Value theory belongs on the **teacher/evaluator side**, not as a runtime
answer channel.

The hidden reference rubric should ask whether the observed causal evidence
merits expensive investigation now. Judges may record reasons such as:
- concrete new fact/change/allegation;
- trader/market consequence or materiality;
- magnitude/scale;
- novelty;
- timeliness;
- prominence/relevance;
- evidence/source credibility.

These reasons are hidden evaluation metadata. They are not collapsed into a
score and injected into Code/Fly.

Popularity is not newsworthiness. High social attention may still be WATCH or
IGNORE; low initial attention may still be ROUTE.

## 4. Shared evidence-only sensory contract

Code and Fly must receive the same bounded causal evidence representation.

Candidate observable families for V1:
1. temporal activity already proposed: original/repost counts, unique accounts,
   unique external domains, novelty fraction, idle time, cluster age, coverage;
2. raw source identity represented deterministically, not an authority score;
3. deterministic sparse hashes of normalized observed text tokens, preserving
   hashtags, cashtags, and numbers;
4. deterministic sparse hashes of observed URL host/path tokens;
5. native repost/quote/anchor structure and exact/repost relationships.

The encoding must be deterministic, reproducible, fixed-dimensional/bounded,
label-independent, cheap enough for continuous use, and causal at every decision
point.

No pretrained language model or semantic embedding is part of this encoder.

## 5. Contestant fairness

### Strong Code

The old EWMA/CUSUM-only candidate may be too narrow once contestants must infer
newsworthiness from evidence rather than an answer-like scalar. S10 must freeze
a strong bounded cheap Code family that can learn from the same sparse evidence
and temporal state without an LLM or embedding model.

A candidate family is a regularized sparse linear/statistical classifier with a
bounded temporal/change state. Exact family/search budget remains S10 work.

### Fly

Fly/Fly-inspired receives the identical encoded evidence sequence. Its candidate
advantage remains temporal adaptation: habituation, novelty/re-emergence, and
stateful attention under repeated stimulation.

A5 can inform mechanism design but does not transfer thresholds, scheduler, or
advantage claims.

### Route-All

Route-All sends every eligible decision unit downstream and remains the workload
reference.

No Code/Fly tuning is authorized by D-103.

## 6. One production-like experiment

D-103 removes any proposed contestant that receives a precomputed News Value or
value cue. That path would not represent the intended product.

The main locked comparison remains:
- Route-All workload reference;
- strong cheap Code on evidence-only input;
- Fly/Fly-inspired on the same evidence-only input;
- optional hybrid only if separately justified and frozen before S20.

The same locked run may be sliced diagnostically; do not create an
answer-assisted contestant to make the result look better.

## 7. News-value diagnostics on the same run

Keep Story Recall vs LLM Workload as the primary result.

Add diagnostic slices:
- **high-attention / low-news-value suppression** — socially loud reference
  WATCH/IGNORE units should not dominate escalations;
- **low-attention / high-news-value capture** — quieter reference ROUTE stories
  should still be surfaced promptly;
- missed-story taxonomy by hidden News Value reason;
- repeat/burst burden remains explicit.

Exact attention strata/quantiles must be declared before locked outcomes.

## 8. D-102 historical work remains necessary

Still:
1. prove public $0 Jetstream v2 sealed-archive access on a small bounded slice;
2. prove deterministic sequence-bounded causal replay;
3. pin one recent fully sealed 48-hour development-only window before labels;
4. materialize the fixed window;
5. size business/reference surfaces from label-free metadata;
6. predeclare structural clustering repairs.

Before opening semantic reference labels, additionally pin the candidate
evidence-only encoder and News Value judging rubric.

Then build the blind scoped reference and measure clustering precision,
reference-story fragmentation/coverage, story supply, and review workload.

## 9. Reference discipline

Reference judges may see causal evidence needed to judge the story but never
contestant outputs.

For each story/decision point retain:
- ROUTE / WATCH / IGNORE / UNCERTAIN;
- independent reference_story_id;
- causal reference_route_time;
- hidden news_value_reasons tags for diagnosis.

news_value_reasons are never contestant features.

Later authoritative information may validate truth according to the frozen
rubric but may not move the causal earliest-route decision backward or alter
what a contestant was allowed to see.

## 10. S10 freeze consequences

Before S10 -> S20, Protocol V1 must freeze:
- the no-oracle pre-radar contract;
- deterministic evidence-only encoder and dimensional/resource bounds;
- strong Code family/search budget suitable for that evidence;
- Fly mapping/search budget on identical evidence;
- News Value judging rubric/reason tags;
- existing source, replay, clustering, split, metrics, and numeric gates.

A freeze is invalid if the supposedly cheap front end contains an LLM,
pretrained semantic embedding, or answer-like editorial score.

## 11. Exact next action

Stay **S10 / UNFROZEN**.

The next Codex block is infrastructure/reference preparation, not contestant
tuning:
1. validate bounded public zero-dollar Jetstream v2 archive access;
2. prove deterministic causal archive replay on a small slice;
3. declare/pin the recent fully sealed 48h development-only window before labels;
4. materialize that exact window;
5. run label-free business-surface supply sizing;
6. predeclare structural cluster repair plus the evidence-only encoder candidate
   and News Value reference rubric;
7. build a blind scoped reference with hidden News Value reason tags;
8. measure pair precision + fragmentation/coverage + ROUTE supply + review cost;
9. return for independent freeze-readiness review.

Do not implement/tune Code or Fly yet. Do not run a benchmark, open locked data,
freeze V1, enter S20, lower existing gates, cherry-pick a historical interval,
use a paid source, add an LLM/embedding before the radar, or retune A5.
