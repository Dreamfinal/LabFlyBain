# LAB-002 Social News Radar — Protocol V1 Draft

Date: 2026-10-07 (Asia/Bangkok)
Checkpoint: D-102 historical-replay-first amendment
State: **S10 — LAB_READY**
Status: **DRAFT / NOT FROZEN / NO S20 TRANSITION**

## 1. Business hypothesis

On a bounded **causal social replay**, a cheap deterministic
normalization/clustering layer plus a cheap radar should substantially reduce the
number of downstream LLM/editorial calls while preserving stories that deserve
investigation. D-102 makes sealed historical replay the primary scientific arena;
live collection is retained for transport/availability validation.

Primary hypothesis candidate for V1:

> At >=95% 30-minute Story Recall, a useful radar should reduce downstream
> Route-All LLM workload by at least 50%. >=70% reduction is the pilot-worthy
> target.

Fly is retained only if it creates a predeclared non-dominated result versus a
strong bounded Code Radar. A negative Fly result is acceptable.

## 2. Provisional source contract

**D-102 strategy amendment (not frozen): historical-replay-first.**

Primary scientific source candidate: **Bluesky Jetstream v2 sealed archive**.
Live Jetstream remains a source-health/mechanics lane, not the default story-quality dataset.

Proposed scientific source scope:
- sealed archive snapshot replay over `app.bsky.feed.post` and `app.bsky.feed.repost`;
- sequence-bounded historical snapshots; no live tail required for a fixed backtest;
- historical ordering/resume identity = monotonic Jetstream `seq`;
- historical first-observed causal time = archived `witnessedAt`;
- `time` / legacy `time_us` is display/provider metadata, not the sole causal clock;
- local download/replay time is compute-cost evidence only;
- exact create/update/delete and required account/sync markers are folded causally;
- no mutable current AppView response is treated as historical evidence;
- raw historical content stays outside Git; manifests, hashes and deterministic code are committed.

Live source-health evidence remains useful for connection coverage, reconnect/resume,
and archive-to-live mechanics. D-101 supplies a bounded 1,200-second local health PASS,
but live intervals are no longer required to contain reference stories.

The first D-102 feasibility dataset is one deterministic recent **fully sealed 48-hour**
historical window. Its witness-time and sequence bounds must be pinned before semantic
labels are opened. That window is permanently development-only and can never become locked data.

See `S10_HISTORICAL_REPLAY_PLAN_D102.md` for anti-cherry-pick and causal replay rules.

## 3. Shared cheap topic/cluster construction

The clustering path is shared by every contestant and is not allowed to use an
LLM, paid embedding, hidden reference label or future information.

### Layer 0 — event folding and exact dedup

Maintain current record state by causal commit operation.

Cheap exact keys:
- native AT URI / repost `subject.uri`;
- exact normalized-text hash;
- canonical external URL;
- quote target URI when present.

Normalization is deterministic Unicode normalization, case folding where
appropriate, whitespace collapse, URL canonicalization, and fixed tracking-query
removal. No semantic model is used.

### Layer 1 — strong-anchor merge

Merge into an existing topic when there is an unambiguous strong anchor:
1. same native repost/quote target already observed in causal state, with
   matching locally observed target CID/version; an unobserved or mismatched
   version provides no decisive target anchor or blind quote context;
2. same specific-content canonical external URL after a deterministic broad-URL guard;
3. same informative exact normalized-text hash across accounts after a deterministic minimum-information guard.

D-097 guard values remain development candidates. Root/section/profile/channel/
tag/index links and generic short text are not decisive anchors. Quote audit
packets may expose only the target version actually observed before the quoting
assignment, with pinned event-index/clock provenance.

Strong anchors take precedence over fuzzy text similarity.

### Layer 2 — bounded lexical fallback

For posts with no decisive strong anchor:
- tokenize normalized text;
- remove a frozen stopword/generic-token list;
- retain hashtags, cashtags, numbers and informative lexical tokens;
- retrieve candidates only from recent clusters sharing at least two informative
  tokens or one hashtag/cashtag;
- choose the best candidate with deterministic weighted Jaccard/token overlap;
- otherwise create a new cluster.

The exact lexical window, candidate limit and merge threshold remain **TBD from
development-only audit**. No threshold is frozen at D-094.

Cluster merges are causal: a merge can affect state from the merge time onward
but may not retroactively rewrite what a contestant saw earlier.

## 4. Shared eligibility and reference boundary

D-096 rejects the safety of the proposed hard `>=2 accounts / 30 minutes`
reference filter. D-097 preserves single-source material inside the hidden
reference universe. `unique_account_count` remains a causal numeric signal;
it does not define editorial truth or remove potential stories.

Any bounded business surface must be declared independently of contestant
output and applied to all paths. Within that surface, single-account activity
is available to Route-All and radar evaluation. The scoped reference and
residual discovery audit must be reviewed before freeze. Broad all-stream
Story Recall cannot be inferred from an enriched screen.

## 5. Shared numeric signal schema

Proposed per-topic 5-minute activity bucket:

1. `original_post_count`
2. `repost_count`
3. `unique_account_count`
4. `unique_external_domain_count`
5. `novel_anchor_fraction` — fraction of URL/hashtag/cashtag/informative-token
   anchors first seen for this topic in the current bucket
6. `idle_seconds_before_bucket`
7. `cluster_age_seconds`
8. `coverage_ok` — binary collector/provider coverage state

The shared layer deliberately does **not** precompute a large set of velocity,
z-score or acceleration features. Code and Fly receive the same small causal
numeric sequence and may maintain their own temporal state. This keeps the test
focused on the radar mechanism instead of hiding a detector in feature
engineering.

## 6. Contestants

### Code Radar

A strong bounded deterministic temporal baseline over the shared signal.
Candidate family: EWMA/CUSUM/change detector with a finite declared parameter
search on development only.

One declared development calibration cycle, then freeze.

### Fly Radar

A Fly/Fly-inspired habituation/re-novelty temporal controller over exactly the
same numeric signal.

A5 may inform mechanism design, but A5 thresholds, scheduler, arena and gates do
not transfer.

One declared development calibration cycle, then freeze.

### Code+Fly

**Current V1 recommendation: omit it.**

Reason: the smallest POC can answer whether Fly itself adds a useful point beyond
Code without introducing a two-threshold hybrid search. If development evidence
creates a compelling deterministic hybrid rule, it must be explicitly added and
frozen before S20; otherwise it belongs to a later protocol.

Route-All -> LLM is a workload/cost reference, not a contestant.

## 7. Hidden editorial reference

Reference judges never see contestant scores, routes or thresholds.

D-097 supersedes the D-094 all-active-cluster reference proposal with
the bounded all-member social surface in `S10_REFERENCE_DESIGN_D097.md`.
Every original causal card in a predeclared issuer DID/domain surface is
reviewed, including single-account and no-link issuer posts. Predicted clusters
never select reference positives. A fixed wider-stream residual sample is a
card-level discovery diagnostic; it does not estimate a unique-story denominator.
The actual issuer roster, volumes and durations remain unresolved development
choices and must be pinned before labels or locked acquisition. Proposed labels:

- **ROUTE** — a specific new observable trader-relevant event/claim with a concrete subject and new fact/change/allegation now merits immediate investigation; general opinion/commentary/analysis of an already-known topic alone does not qualify;
- **WATCH** — plausible/interesting but not yet worth an LLM/editor call;
- **IGNORE** — chatter, spam, generic opinion, repetition, or non-event;
- **UNCERTAIN** — the evidence is insufficient for a reliable editorial label.

Judging procedure proposal:
1. two independent blind passes on the same causal snapshot sequence;
2. disagreements are adjudicated without contestant output;
3. causal cards describing the same specific underlying event receive a hidden
   `reference_story_id`;
4. the earliest local monotonic snapshot labelled ROUTE becomes
   `reference_route_time`;
5. later authoritative information may validate whether the event was real, but
   may not move the causal earliest-route decision backward using future evidence.

UNCERTAIN is reported separately and excluded from the primary ROUTE/non-ROUTE
denominator unless the final frozen protocol says otherwise.

## 8. Decision cadence and Route-All reference

A decision unit is a cluster with new activity in a local monotonic 5-minute
bucket inside the declared shared business surface. Account count alone cannot
exclude a unit. All shared causal units form the pre-output waste sampling
frame; samples have known inclusion probabilities and later join escalation
multiplicity. The D-097 implementation's two-account counts are historical
diagnostics, not the reference or future shared eligibility contract.

Route-All creates one downstream call for every such decision unit.

A radar creates one downstream call for every escalation it emits. Repeated
escalations count as repeated workload; there is no post-hoc cooldown that hides
burstiness.

This preserves the A5 lesson that transient request bursts are real cost even if
stable false-alert rate is low.

## 9. Downstream payload for workload/token accounting

Both Route-All and radar escalations use the same deterministic payload contract:

- cluster id and current numeric signal;
- up to the 10 most recent distinct original-post texts in causal order;
- each text truncated deterministically to 400 Unicode characters;
- canonical external URLs associated with those posts;
- deterministic JSON serialization.

No LLM needs to be called to measure payload cost.

Proposed token metric: count the serialized payload with one pinned free/open
local tokenizer (candidate: `o200k_base`) and sum tokens across calls.
The tokenizer package/version must be pinned before Protocol V1 freeze.

## 10. Primary metrics

### Story Recall 30m

Let `reference_route_time(s)` be the earliest ROUTE time for hidden story
`s`.

A story is recalled if any matching cluster is escalated no later than
`reference_route_time(s) + 30 minutes`.

`Story Recall 30m = recalled ROUTE stories / all reference ROUTE stories`.

Also report the recall/workload curve at target recall levels 90%, 95% and 98%.

### LLM Workload Rate

`radar downstream calls / Route-All downstream calls`
over the same eligible decision units.

### LLM Workload Reduction

`1 - LLM Workload Rate`.

### Downstream Token Reduction

`1 - radar payload tokens / Route-All payload tokens`
under the identical frozen payload/tokenizer contract.

### Time-to-Route

Report both:
- first observed story signal -> first radar escalation;
- `reference_route_time` -> first radar escalation.

Report median, p90 and the fraction routed within 5/15/30 minutes.

### Waste / false escalation

Count an escalation as waste when its causal reference state at that decision
time is WATCH or IGNORE.

Report UNCERTAIN separately.

Repeated escalations for the same story are also reported separately as repeat
burden.

## 11. Secondary metrics

- precision / false escalation rate;
- p95 downstream calls/minute and max calls/5 minutes;
- repeated calls per story;
- clustering coverage;
- blinded cluster pair precision;
- reference-story fragmentation across clusters;
- exact/repost leakage;
- missed-story taxonomy;
- preprocessing + radar CPU time;
- preprocessing + radar wall time;
- peak RSS / structural state size;
- observations processed per second;
- Code/Fly overlap and unique useful catches.

Cost accounting includes shared preprocessing plus radar cost plus projected
downstream workload. Fly core cost alone is not sufficient.

## 12. Proposed numeric S10/S80 gates

These are **proposals, not frozen at D-094**.

### Source/cluster gate before S20

Stay in S10 unless development-only evidence shows:
- public historical archive access and separate live health access both satisfy the $0/no-paid-trial rule;
- collector connected-time coverage >=99% in the bounded shakedown;
- reconnect/folding is reproducible and does not create unresolved gaps;
- blinded same-topic pair precision >=0.90;
- reference-story fragmentation rate <=0.20;
- the reference-eligible volume is small enough to blind-adjudicate completely.

If clustering fails these gates, repair the cheap clustering design in S10 rather
than interpreting radar results.

### Radar continuation gate

At the locked 95% recall operating point:
- **continue-worthy:** Workload Reduction >=50%;
- **pilot-worthy:** Workload Reduction >=70%;
- **kill/redesign radar path:** no contestant reaches 50% workload reduction at
  >=95% Story Recall 30m.

A decisive locked result should contain at least 30 reference ROUTE story IDs.
If fewer exist, the result is underpowered/inconclusive rather than silently
extending or selecting the holdout after labels are seen.

### Fly continuation gate versus Code

Retain a Fly role only if at least one predeclared condition holds on locked data:
- at 95% recall, Fly reduces workload by >=5 percentage points versus Code; or
- at matched workload, Fly improves Story Recall by >=2 percentage points; or
- Fly improves median Time-to-Route by >=20% while recall is no worse by more
  than 1 percentage point and workload no worse by more than 5 percentage points.

If Code weakly dominates Fly at all 90/95/98 recall operating points and is no
worse in latency/resource cost, retire Fly from this role.

## 13. Historical development / locked window discipline

D-102 removes the assumption that the scientific split must be prospective.

S10 first opens one deterministic recent fully sealed 48-hour historical window for
**development feasibility only**. It is used for archive mechanics, reference-supply sizing,
clustering/reference quality and workload measurement, and is permanently contaminated for
future locked use once opened.

Before S20, Protocol V1 must freeze a deterministic rule for **disjoint sealed historical
development and locked windows**. Sequence/time bounds for locked data are pinned before
locked labels or contestant outcomes are opened. No interval used to tune clustering,
reference rules, Code or Fly may later become locked evaluation data.

Durations remain **not frozen**. If a frozen locked interval later contains too few ROUTE
stories, the result is underpowered/inconclusive; do not extend or replace it after outcomes.

## 14. What the 2026 short probe established

The live source mechanics work and native repost activity is substantial.

A 20.008-second posts+reposts probe observed 1,353 messages, including 743 post
commits and 601 repost commits. A deliberately basic lexical-only feasibility
cluster on 277 English creates produced 272 clusters and only three multi-post
clusters.

Therefore:
- Bluesky is credible enough for continued S10 work;
- repost target URI must be a first-class strong anchor/signal;
- lexical-only clustering is not ready to freeze;
- no Code/Fly benchmark should start yet.

## 15. Remaining freeze checklist

Before S10 -> S20:
- [x] bounded live source-health/continuity mechanics demonstrated through D-101;
- [ ] validate/pin Jetstream v2 sealed-archive snapshot access and historical causal clock;
- [ ] pin one deterministic recent-48h development-only historical feasibility window before labels;
- [ ] freeze exact canonical URL rules;
- [ ] freeze lexical candidate window/threshold;
- [ ] blind dev cluster-quality audit passes;
- [ ] verify two-account eligibility does not hide material single-source stories;
- [ ] freeze deterministic disjoint historical development/locked window rule and durations;
- [ ] freeze Code contestant family/search budget;
- [ ] freeze Fly mapping/search budget;
- [ ] decide whether hybrid is omitted or explicitly frozen;
- [ ] freeze judge rubric/adjudication and UNCERTAIN handling;
- [ ] pin downstream tokenizer/package version;
- [ ] owner accepts numeric continue/pilot/kill gates;
- [ ] write Protocol V1 freeze manifest.

Until every box is resolved, state remains **S10 — LAB_READY**.
