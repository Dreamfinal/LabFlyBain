# LAB-001 Market Loom Detector — Protocol v2.0 POC

## Status

**Audit-only after D-035. Not authorized for future benchmark execution.**

This protocol was locked under D-030 and implemented through D-034, but D-035 materially corrected LAB-001 back to stream-first signal discovery. Its SEC-conditioned episode sampling is no longer the active experiment contract. Preserve this file as audit/reusable infrastructure evidence; Protocol v3 must be designed and frozen in S10 before LAB-001 re-enters S20.

This protocol implemented the D-029 POC-first redesign. It does not modify or overwrite protocol v1.0. The old `PROTOCOL.md` remains an audit artifact.

Machine-readable freeze:
- `experiments/LAB-001-market-loom/frozen_config_v2.json`

## 1. POC question

> On a small, free, investment-related temporal news stream, can a fly/connectome, fly-inspired, or hybrid prefilter add a useful Cost-Time-Quality operating point versus strong classical code and an LLM baseline?

This is a proof-of-concept question.

It is **not** a claim about:
- production-scale source readiness;
- 100-issuer coverage;
- global publisher independence;
- complete duplicate removal;
- production licensing architecture.

## 2. Hypotheses

### H1 — local detector

At a tuning operating point with matched-negative episode false-alert rate <= 0.10, FLY-BIO can retain useful observable-event recall while offering a material latency or compute advantage relative to CODE-STRONG.

### H2 — routing value

FLY-BIO → LLM-LUNA can reduce LLM calls or measured LLM cost relative to LLM-only while keeping observable-event recall and matched-negative false-alert rate within the frozen tolerances.

### H3 — simple-code control

If CODE-STRONG and CODE-STRONG → LLM-LUNA materially dominate the fly paths, stop expansion into harder FlyBrain labs.

A negative result is valid.

## 3. Source and investment-news rule

### 3.1 News stream

Provider:
- GDELT GKG 15-minute observation stream.

Canonical causal clock:
- provider GDELT observation timestamp;
- treated as `documented_first_observed_or_feed_availability_time`;
- decision cadence = 15 minutes.

No publication-time backfill is allowed.

### 3.2 POC universe

Freeze exactly these ten issuers:

- INTC
- GILD
- GOOG
- BABA
- BA
- DIS
- T
- WMT
- FDX
- MU

This is the original D-014/D-016 pilot set.

Do not:
- replace sparse issuers;
- shrink to the seven D-018 qualifiers;
- add a new issuer after seeing POC results.

### 3.3 Investment-news inclusion

A GDELT row belongs to an issuer's POC stream only when the existing hand-reviewed D-014 surface rule matches that issuer in:

- PAGE_TITLE; or
- decoded URL-path surface evidence.

Organization-only matches do not enter the primary POC stream.

No raw ticker substring matching and no post-hoc alias expansion are allowed.

## 4. Source-access rule

Mandatory source/API/license access for the news stream must cost $0.

GDELT satisfies this POC rule under D-029.

Source terms must still be obeyed. The POC does not imply production licensing readiness.

## 5. Chronological splits

All times are UTC.

- Development: 2018-01-01 inclusive to 2019-01-01 exclusive.
- Tuning: 2019-01-01 inclusive to 2020-01-01 exclusive.
- Final holdout: 2020-01-01 inclusive to 2021-01-01 exclusive.

Rules:

- development may be used for feature scaling, implementation, diagnostics, and supervised CODE-HGB fitting;
- tuning may be used for hyperparameter and threshold selection;
- holdout outcomes remain unopened for final performance until S70;
- no model, threshold, prompt, feature, issuer, or episode-selection change is allowed after holdout inspection.

## 6. External event anchors

### 6.1 SEC source

Ground truth uses free SEC EDGAR current-report filings.

Automated SEC access requires a real declared contact identity in `SEC_USER_AGENT`.

The project must not invent an email address or identity.

### 6.2 Domestic issuers

For all POC issuers except BABA:

Target candidates are non-amendment Form 8-K filings containing at least one of:

- 1.01
- 1.02
- 1.03
- 2.01
- 2.02
- 2.03
- 2.04
- 2.05
- 2.06
- 3.01
- 3.03
- 4.01
- 4.02
- 5.01
- 5.02

### 6.3 BABA

BABA is a foreign-private-issuer exception.

Its target candidates are non-amendment Form 6-K filings.

The event class must be reported separately in results so 6-K evidence is not silently presented as identical to item-filtered 8-K evidence.

### 6.4 Event time and merging

Canonical `t0`:
- SEC `acceptanceDateTime`;
- cross-check against complete-submission `ACCEPTANCE-DATETIME` when the filing text is retrieved.

For the same issuer, target candidates within 6 hours are merged around the earliest anchor.

## 7. Observable-target rule

The POC measures detection of **news-visible official events**, not the ability to infer an event when the selected source contains no signal.

A target candidate is observable when at least one included investment-news GDELT row occurs in:

- `[t0 - 60 min, t0 + 120 min]`.

This observability filter is frozen before benchmark execution.

It may use only the presence of included source rows. It may not use:
- detector scores;
- model outputs;
- future price movement;
- market returns;
- semantic LLM judgments.

Official events with no selected-source signal are reported as `source_unobservable`, not detector misses.

## 8. Deterministic episode construction

### 8.1 Positive episodes

For each issuer and split:

1. Build observable target candidates.
2. Sort by SHA-256 of `split|CIK|accession`.
3. Select at most 5 positive episodes per issuer per split.
4. Keep all candidates if fewer than 5 exist.

### 8.2 Positive episode window

Each episode contains globally aligned 15-minute GDELT decision ticks spanning:

- 120 minutes before `t0`;
- through 90 minutes after `t0`.

Only records whose observation timestamp is visible by the current tick may affect features.

### 8.3 On-time alert window

A target counts as detected when at least one externally counted alert falls within:

- `[t0 - 30 min, t0 + 60 min]`.

First alert offset is alert time minus exact `t0`.

### 8.4 Negative episodes

Create one matched negative per selected positive.

Required:
- same issuer;
- same split;
- anchor aligned to a 15-minute UTC boundary;
- at least 24 hours from every official target candidate for that issuer;
- at least one included investment-news row within the negative episode window.

Preferred match:
- same weekday;
- same 4-hour UTC bucket as the paired positive.

If multiple candidates qualify:
- choose lowest SHA-256 of `issuer_CIK|negative_anchor_utc`.

The negative episode uses the same `[-120, +90]` minute window.

## 9. Minimum holdout sufficiency

The final holdout is scientifically interpretable only if it contains:

- at least 20 observable positive episodes in total; and
- at least 5 distinct target issuers.

If this gate fails:
- record LAB-001 as **inconclusive due to POC sample insufficiency**;
- return to S10;
- do not declare FlyBrain success or failure.

## 10. Frozen feature schema

Decision cadence is 15 minutes.

Each tick has exactly six features.

### F1 — `log_mentions_15m`

`log1p(number of included rows in the current 15-minute bin)`.

### F2 — `log_mentions_60m`

`log1p(number of included rows in the current plus previous three 15-minute bins)`.

### F3 — `growth_15m`

`log1p(current_15m_count) - log1p(previous_45m_count / 3)`.

`previous_45m_count` is the sum of the three preceding bins and excludes the current bin.

### F4 — `acceleration_15m`

`growth_15m(t) - growth_15m(t-1)`.

### F5 — `log_unique_sources_60m`

`log1p(distinct nonblank V2SOURCECOMMONNAME values in the current plus previous three bins)`.

For this POC, GDELT source common name is a temporal diversity signal, not a production-grade independent-publisher claim.

### F6 — `source_growth_60m`

`log1p(unique_sources_current_60m) - log1p(unique_sources_previous_nonoverlapping_60m)`.

The previous non-overlapping window is the four bins immediately preceding the current 60-minute window.

## 11. Scaling and permitted model input

Fit scaling on development only.

For each feature:

`z = (x - median_dev) / max(1.482602218505602 * MAD_dev, 0.25)`

Clip to:
- `[-8, +8]`.

Every model may see:
- current scaled six-feature vector;
- up to seven immediately preceding vectors for the same episode/entity.

Thus the maximum numeric history is:
- 8 ticks × 6 features = 48 numbers.

Models receive a pseudonymous stable `entity_id`.

Models do not receive:
- ticker;
- company name;
- headline text;
- article body;
- price;
- return;
- SEC label;
- future tick.

## 12. Exact duplicate handling

This POC does not require production-grade semantic deduplication.

Within the acquired source stream, exact duplicate ingestion must be removed using deterministic provider-record identity when available, otherwise an exact hash over frozen provenance fields.

Near-duplicate or translation perfection is not a POC hard gate.

No duplicate rule may depend on model outcomes.

## 13. Detector outputs

Base detectors emit:

- `IGNORE`
- `ALERT`

After an externally counted ALERT:
- 60-minute per-issuer cooldown suppresses additional externally counted alerts;
- internal state may continue updating;
- suppressed alerts remain logged.

Hybrid prefilters emit:

- `SKIP`
- `ROUTE`

The downstream LLM produces final:
- `IGNORE`
- `ALERT`.

## 14. Classical-code comparators

### 14.1 CODE-CUSUM

A deterministic stateful detector using the frozen feature stream.

Allowed tuning parameters:
- CUSUM threshold;
- growth weight;
- source-growth weight;
- final alert threshold.

No text embedding or semantic model is allowed.

### 14.2 CODE-HGB

Use `sklearn.ensemble.HistGradientBoostingClassifier`.

Input:
- flattened 8-tick × 6-feature history.

Frozen grid:

- `max_iter`: {100, 200}
- `learning_rate`: {0.03, 0.1}
- `max_leaf_nodes`: {7, 15}
- `l2_regularization`: {0.0, 1.0}

Training labels are episode/tick labels derived from the frozen event windows.

### 14.3 CODE-STRONG

Select between CODE-CUSUM and CODE-HGB on tuning.

Primary selection:
- higher observable-event recall at matched negative-episode false-alert rate <= 0.10.

Ties:
1. lower negative-episode false-alert rate;
2. lower p95 decision latency;
3. lower measured compute.

Freeze CODE-STRONG before S70.

## 15. LLM comparator

Use:
- model ID `gpt-5.6-luna`;
- low reasoning;
- no tools;
- no web;
- strict JSON output;
- numeric feature history only.

LLM instruction:

> You are a real-time investment-news emergence gate. Using only the supplied numeric temporal history, classify the CURRENT tick as ALERT or IGNORE. ALERT only when the numeric stream suggests a rapidly emerging event. Do not infer company facts, prices, or hidden context. Return only the required JSON.

The prompt semantics may not change after S20.

LLM-only runs on every episode tick with `mentions_60m > 0`.

## 16. FLY-BIO comparator

FLY-BIO is a connectome-constrained LPLC2 → Giant Fiber abstraction, not a whole fly-brain simulation.

Four functional arms:

- Activity arm: `log_mentions_15m`, `log_mentions_60m`
- Growth arm: `growth_15m`
- Acceleration arm: `acceleration_15m`
- Source-expansion arm: `log_unique_sources_60m`, `source_growth_60m`

Architecture:
- half-wave rectification;
- opponent/inhibitory handling for contraction;
- divisive normalization;
- state decay;
- integrate-and-fire style output;
- relative LPLC2 → GF topology/weights from the preserved FlyWire v783 path when frozen at S50.

Allowed tuning parameters:
- one global excitatory gain;
- one global inhibitory gain;
- one state-decay value;
- one normalization constant;
- one ALERT threshold;
- one ROUTE threshold.

No per-issuer parameters.

Topology is not learned from market labels.

## 17. Hybrid comparators

Mandatory:

- CODE-STRONG → LLM-LUNA
- FLY-BIO → LLM-LUNA

A prefilter routes only ticks crossing its frozen route threshold.

The downstream LLM receives the same numeric history as LLM-only.

No headline/company semantic advantage is given to any hybrid.

## 18. Tuning discipline

### Development

Allowed:
- implement pipeline;
- fit feature scalers;
- fit CODE-HGB;
- inspect instrumentation;
- debug labels;
- build FLY implementation.

### Tuning

Allowed:
- choose CODE grid winner;
- choose CODE alert threshold;
- choose FLY global parameters;
- choose route thresholds;
- validate fixed LLM JSON schema;
- freeze all operating points.

### Holdout

Forbidden:
- fitting;
- prompt editing;
- feature editing;
- threshold editing;
- issuer removal/replacement;
- episode reselection;
- target-definition changes.

## 19. Quality metrics

Primary:

1. **Observable-event recall**
   - fraction of selected observable positives with >=1 alert in the on-time alert window.

2. **Matched-negative episode false-alert rate**
   - fraction of selected negative episodes with >=1 externally counted alert.

3. **Recall @ negative FAR <= 0.10**
   - primary local-detector operating metric.

4. **Median first-alert offset**
   - first on-time/associated alert timestamp minus `t0`.

Report source-unobservable official events separately.

Do not call every non-target news alert “false news.”

## 20. Time metrics

Measure:

- p50 decision latency per tick;
- p95 decision latency per tick;
- ticks/second;
- preprocessing latency separately;
- end-to-end LLM routing latency.

Use the same hardware and timing harness for comparable local systems.

## 21. Cost metrics

Local systems:

- wall-clock time;
- process CPU time;
- peak RSS;
- GPU time/memory if used;
- compute per 1,000 ticks.

LLM paths:

- request count;
- input tokens;
- output tokens;
- reasoning tokens when reported;
- billed USD from a frozen run-time price snapshot.

POC cost projections must be labeled projections.

## 22. Operating point

On tuning, freeze each detector at:

- matched-negative episode FAR <= 0.10.

If no threshold satisfies the FAR constraint:
- use the lowest-FAR threshold;
- mark the quality gate failed.

## 23. POC continuation criteria

### 23.1 FLY-BIO local quality floor

FLY-BIO is eligible for continuation only if:

- observable-event recall >= 0.70; and
- recall loss versus CODE-STRONG <= 0.10 at the frozen operating points.

### 23.2 FLY-BIO material advantage

In addition to the quality floor, FLY-BIO needs at least one material local advantage versus CODE-STRONG:

- >=20% lower p95 model-decision latency; or
- >=20% lower measured model compute.

### 23.3 Hybrid versus LLM-only

A cheap-filter hybrid is operationally useful only if:

- LLM request count or LLM billed cost falls by >=40%; and
- observable-event recall loss versus LLM-only is <=5 percentage points; and
- matched-negative episode FAR increases by <=5 percentage points.

### 23.4 Fly hybrid versus code hybrid

For continued **fly-specific** investment, FLY-BIO → LLM-LUNA must have at least one material advantage versus CODE-STRONG → LLM-LUNA:

- >=10% fewer LLM calls or lower LLM cost; or
- >=5 percentage points higher observable-event recall; or
- >=20% lower prefilter p95 latency;

while:
- recall loss versus CODE hybrid is no worse than 5 percentage points.

### 23.5 Kill rule

Stop expansion into harder FlyBrain labs if:

- CODE-STRONG materially dominates FLY-BIO on quality/time/cost; and
- CODE-STRONG → LLM-LUNA meets or beats FLY-BIO → LLM-LUNA under the frozen tolerances.

A negative result is a successful research outcome.

## 24. Statistics

Because this is a small POC:

- report point estimates;
- report exact episode counts;
- report 95% bootstrap confidence intervals where defined;
- use paired bootstrap differences on paired positive/negative episodes;
- use a fixed recorded random seed.

Do not make production-scale statistical claims from the POC.

## 25. Reproducibility artifacts required

Before final holdout benchmark:

- GDELT acquisition/source manifest with URLs/status/hash where available;
- ten-issuer ticker/CIK mapping manifest;
- SEC source/accession manifest;
- deterministic episode manifest;
- six-feature schema manifest;
- feature-scaling manifest;
- chronological split manifest;
- CODE configs;
- FLY topology/config;
- fixed LLM prompt/schema;
- environment/package manifest;
- run manifest with seeds;
- raw per-system outputs.

Raw source content remains outside git unless explicitly approved.

## 26. State transition

This protocol freezes:

- POC hypothesis;
- news source and investment-news rule;
- ten-issuer universe;
- SEC target/observability rule;
- episode construction;
- six-feature causal schema;
- chronological splits;
- competitor definitions;
- Cost-Time-Quality metrics;
- fairness/leakage rules;
- numeric continuation/kill criteria.

Therefore the S10 exit gate is satisfied.

After D-030 is committed:
- state becomes **S20 — EXPERIMENT_LOCKED**.

The next work is implementation/acquisition only.

Important operational blocker:
- automated SEC acquisition requires the owner to provide a real contact email through `SEC_USER_AGENT`;
- do not invent one;
- this blocker does not reopen source design and does not authorize benchmark work.
