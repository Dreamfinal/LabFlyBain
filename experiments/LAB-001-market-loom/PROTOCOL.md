# LAB-001 Protocol — Market Loom Detector

**Protocol version:** 1.0  
**Protocol status:** LOCKED  
**Lock date:** 2026-10-01  
**State after lock:** S20 — EXPERIMENT_LOCKED  
**Experiment ID:** LAB-001-market-loom

This document is the frozen experimental contract for LAB-001. Any material change to the target definition, data split, permitted inputs, competitor definitions, primary metrics, or continuation/kill criteria requires returning to S10/S20 and documenting the reason before further benchmark work.

## 1. Research question and hypothesis

### Research question

Can a Drosophila looming/reflex-style circuit detect rapidly emerging investment-news events from structured temporal signals at a useful Cost–Time–Quality tradeoff before semantic reasoning?

### Primary hypothesis

A connectome-constrained LPLC2 → Giant Fiber (GF) detector can achieve non-inferior target-event recall versus a strong classical-code detector under the same structured inputs while creating at least one material advantage in false-alert rate, alert latency, or compute/routing cost.

### Business hypothesis

A Fly → LLM routing path can reduce expensive LLM decisions versus LLM-only processing without losing more than 2 percentage points of target-event recall, and can compete with Code → LLM routing rather than merely beating LLM-only cost.

## 2. Scope

LAB-001 is deliberately narrow.

In scope:
- U.S.-listed operating-company news tied to a fixed issuer universe.
- Rapid temporal emergence around material corporate disclosures.
- Structured activity signals derived from timestamped financial-news metadata/headlines.
- Pre-reasoning attention/routing, not article writing or economic interpretation.

Out of scope:
- Predicting future stock prices or returns.
- Using future prices as labels or inputs.
- Full semantic understanding by the fly path.
- Macro events without a mapped target issuer.
- Production deployment.
- Claims that a full fly brain is being simulated.

The biological path is a connectome-constrained abstraction of an identified looming circuit, not a whole-brain Drosophila simulation.

## 3. Frozen data sources

### 3.1 News stream — FNSPID

Primary news corpus:
- Dataset: FNSPID — Financial News and Stock Price Integration Dataset.
- Repository: https://github.com/Zdong104/FNSPID_Financial_News_Dataset
- Dataset host: https://huggingface.co/datasets/Zihan1004/FNSPID
- Frozen source file: `Stock_news/nasdaq_exteral_data.csv`
- Hugging Face file commit: `fcd1056`
- Remote file SHA-256 published by Hugging Face: `1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da`

Expected source fields include timestamp, article title, stock symbol, URL, publisher, author, and article/summary fields. LAB-001 uses timestamp, title, stock symbol, URL, and publisher only. Full article bodies and sentiment fields are not permitted detector inputs.

Raw data must remain under ignored local storage such as `data/raw/`; it must not be committed.

### 3.2 Ground truth — SEC EDGAR Form 8-K

Ground-truth source:
- SEC EDGAR submissions history and filing pages.
- API documentation: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- Form 8-K: https://www.sec.gov/files/form8-k.pdf

The canonical event timestamp `t0` is the EDGAR `ACCEPTANCE-DATETIME` from the complete submission header, normalized to UTC. Filing date alone is insufficient.

Do not use market returns, future news, or post-event price movement to define whether the detector was correct.

### 3.3 Biological reference

Frozen biological references:
- LPLC2 looming selectivity and radial motion opponency: Klapoetke et al., Nature (2017), DOI https://doi.org/10.1038/nature24626
- Executable fly-inspired LPLC2/GF model precedent: Fu et al., iScience (2023), DOI https://doi.org/10.1016/j.isci.2023.106337
- Whole-brain connectome source: FlyWire, https://flywire.ai/
- FlyWire public FAFB snapshot for topology/edge lookup: v783.
- Recent executable LPLC2 → GF abstraction reference: NeuroGraphBench preprint (2026), DOI https://doi.org/10.64898/2026.08.22.746456

The v783 neuron/edge manifest used by LAB-001 must be exported and hashed before S50. A newer connectome release may be inspected but may not silently replace v783 in this protocol.

## 4. Issuer universe

The experiment uses exactly 100 issuers.

Selection is deterministic and uses development-period information only:

1. Start with FNSPID stock symbols that can be mapped unambiguously to an SEC CIK and a U.S. NYSE/Nasdaq-listed operating company.
2. Require at least 500 timestamped FNSPID articles during 2018-01-01 through 2020-12-31.
3. Require at least 12 qualifying target 8-K events during 2018-01-01 through 2021-12-31.
4. Rank remaining issuers by FNSPID article count in the development period only.
5. Select the top 100; break ties by ticker in ascending lexical order.
6. Freeze the ticker ↔ CIK table and SHA-256 manifest before model tuning.

No holdout-period article count, event count, price outcome, or model performance may influence universe selection.

## 5. Chronological splits

All times are UTC.

- **Development:** 2018-01-01 00:00:00 through 2020-12-31 23:59:59.
- **Tuning/freeze:** 2021-01-01 00:00:00 through 2021-12-31 23:59:59.
- **Final holdout:** 2022-01-01 00:00:00 through 2023-12-31 23:59:59.

Rules:
- Feature/scaler statistics are learned from development only.
- Hyperparameters, alert thresholds, prompt choice, and operating points are selected using development + tuning only as explicitly allowed below.
- Holdout labels/features may be built and integrity-checked at S30, but benchmark code must not expose holdout outcomes to tuning workflows.
- The final holdout is opened for performance measurement only in S70.

## 6. Target-event definition

### 6.1 Qualifying 8-K items

A filing is a target event when it is a non-amendment Form 8-K and contains at least one of these items:

- 1.01 — Entry into a Material Definitive Agreement
- 1.02 — Termination of a Material Definitive Agreement
- 1.03 — Bankruptcy or Receivership
- 2.01 — Completion of Acquisition or Disposition of Assets
- 2.02 — Results of Operations and Financial Condition
- 2.03 — Creation of a Direct Financial Obligation / Off-Balance-Sheet Obligation
- 2.04 — Triggering Events That Accelerate or Increase an Obligation
- 2.05 — Costs Associated with Exit or Disposal Activities
- 2.06 — Material Impairments
- 3.01 — Delisting / Listing-Rule Failure / Transfer of Listing
- 3.03 — Material Modifications to Rights of Security Holders
- 4.01 — Changes in Registrant's Certifying Accountant
- 4.02 — Non-Reliance on Previously Issued Financial Statements
- 5.01 — Changes in Control of Registrant
- 5.02 — Departure/Appointment of Directors or Certain Officers

Items 7.01 and 8.01 do not create a target by themselves but may accompany a target item. Item 9.01 alone is never a target.

Form 8-K/A amendments are excluded.

### 6.2 Event merging

For the same issuer, qualifying filings whose acceptance times fall within 6 hours are merged into one target event anchored at the earliest acceptance time. The merged event retains all accession numbers and item codes.

### 6.3 Alert timing windows

For a target event at `t0`:

- **On-time target window:** `[t0 - 30 min, t0 + 60 min]`
- **Association/gray window:** `[t0 - 120 min, t0 + 120 min]`

An alert inside the on-time window counts as a detected target event.
An alert in the gray window but outside the on-time window is reported as early/late associated activity but is neither an on-time hit nor a non-target alert.
Alerts outside every target event's gray window are eligible to count as non-target alerts.

If one alert overlaps multiple target windows, assign it to the nearest `t0`; ties go to the earlier event.

## 7. Stream construction

### 7.1 Decision cadence

- Fixed 5-minute bins.
- One ordered stream per issuer.
- At decision time `t`, only records with publication timestamp `<= t` are visible.
- A system may carry internal state forward but may not inspect future bins.

### 7.2 Headline normalization and clustering

Headline processing is deterministic and shared by all systems:
1. Unicode NFKC normalization.
2. Lowercase.
3. Replace URLs and ticker punctuation with spaces.
4. Strip non-alphanumeric punctuation except intra-token apostrophes.
5. Collapse whitespace.
6. Generate token 3-gram sets.
7. Within a 24-hour rolling window, headlines are in the same duplicate cluster when Jaccard similarity is >= 0.80. Ties are resolved by earliest headline ID.

No embeddings, LLMs, sentiment models, or future data may be used in feature construction.

### 7.3 Frozen feature vector

Each 5-minute issuer tick exposes these 12 values:

1. `mentions_5m` — article count in trailing 5 minutes.
2. `mentions_15m` — article count in trailing 15 minutes.
3. `mentions_60m` — article count in trailing 60 minutes.
4. `rate_z_5m` — robust z-score of `mentions_5m` against the prior 14 calendar days for that issuer using median and MAD only from past bins.
5. `growth_5_vs_prev15` — `log1p(mentions_5m) - log1p(previous_15m_count / 3)`.
6. `acceleration` — current growth value minus the growth value one 5-minute tick earlier.
7. `unique_publishers_15m` — distinct publisher count in trailing 15 minutes.
8. `publisher_entropy_60m` — normalized Shannon entropy of publisher shares in trailing 60 minutes, 0 when fewer than 2 publishers.
9. `unique_clusters_15m` — distinct normalized headline clusters in trailing 15 minutes.
10. `duplicate_ratio_15m` — `1 - unique_clusters_15m / max(mentions_15m, 1)`.
11. `novelty_ratio_15m` — fraction of 15-minute clusters not observed for that issuer in the preceding 24 hours.
12. `silence_fraction_24h` — minutes since previous article, clipped to 1,440 and divided by 1,440.

Before models see the data:
- ticker/CIK/name are replaced by a pseudonymous stable `entity_id`;
- model inputs contain no article body, headline text, company name, price, return, sector, or future information.

The exact machine-readable schema must be written at S20/S30 and tested against this list.

## 8. Outputs and alert episode rules

Systems may emit:
- `IGNORE`
- `WATCH`
- `ALERT`

Only `ALERT` is an externally counted alert.

After an `ALERT`, a 60-minute per-issuer cooldown suppresses additional externally counted alerts. Internal state may continue updating. Suppressed alerts are recorded for duplicate-alert analysis.

## 9. Competitor definitions

### 9.1 CODE-CUSUM

A deterministic adaptive change detector using:
- robust `rate_z_5m`;
- one-sided CUSUM on mention activity;
- source-spread gate from `unique_publishers_15m` / `publisher_entropy_60m`;
- novelty/duplicate veto.

Allowed tuning parameters are threshold values only. No learned text representation is permitted.

### 9.2 CODE-HGB

A supervised `sklearn.ensemble.HistGradientBoostingClassifier` on the frozen 12-feature vector.

Allowed tuning grid:
- `max_iter`: {100, 200}
- `learning_rate`: {0.03, 0.1}
- `max_leaf_nodes`: {7, 15, 31}
- `l2_regularization`: {0.0, 1.0, 5.0}

Class weighting/sampling must be based on development data only.

### 9.3 CODE-STRONG

The official classical comparator is whichever of CODE-CUSUM and CODE-HGB has higher tuning-split on-time recall at the frozen non-target-alert operating budget in Section 12. Ties are broken by:
1. lower non-target alert rate;
2. lower p95 decision latency;
3. lower compute cost.

This selection is completed and frozen in S40 before any holdout benchmark.

### 9.4 LLM-LUNA

Frozen LLM family/model:
- OpenAI model ID: `gpt-5.6-luna`
- Responses API
- reasoning effort: `low`
- no tools, no web, no external retrieval
- structured JSON output only
- maximum output budget: 64 tokens

Model reference: https://developers.openai.com/api/docs/models/gpt-5.6-luna

The LLM receives the current feature vector plus at most the six preceding 5-minute feature vectors for the same pseudonymous entity. It never receives future ticks, headlines, company identity, prices, or SEC labels.

Frozen instruction:

> You are a real-time event-emergence gate. Using only the numeric history supplied, classify the CURRENT tick as IGNORE, WATCH, or ALERT. ALERT only when activity is rapidly expanding across volume, independent publishers, and novel headline clusters rather than duplicate repetition. Do not infer company facts or market outcomes. Return only the required JSON state and confidence.

One schema-preserving prompt-format revision may be made during development only to fix parsing defects; semantic decision criteria may not be changed after S20 without protocol reset.

### 9.5 FLY-BIO — connectome-constrained LPLC2/GF path

FLY-BIO preserves the biological computation at the level relevant to LAB-001:

- four opponent dendritic subunits corresponding to the four directional arms/layers of LPLC2;
- excitatory outward/emergence drive and inhibitory inward/repetition/decay drive;
- half-wave rectification at the LPLC2 stage;
- population integration into Giant Fiber using relative LPLC2→GF connection weights from FlyWire v783 when available;
- divisive normalization followed by an integrate-and-fire style alert threshold.

Frozen market-to-circuit projection:

- **Arm A — activity expansion:** `rate_z_5m`, `growth_5_vs_prev15`
- **Arm B — acceleration:** `acceleration`, change in `mentions_15m`
- **Arm C — source expansion:** `unique_publishers_15m`, `publisher_entropy_60m`
- **Arm D — novelty expansion:** `unique_clusters_15m`, `novelty_ratio_15m`

Inhibitory/opponent signals are:
- negative growth / contraction;
- `duplicate_ratio_15m`;
- increasing `silence_fraction_24h`;
- loss of source breadth relative to the prior tick.

Internal topology and FlyWire-relative edge weights are not learned from market labels.

Allowed development/tuning parameters:
- one global excitatory gain;
- one global inhibitory gain;
- one membrane/state decay constant;
- one divisive-normalization constant;
- WATCH threshold;
- ALERT threshold.

No per-issuer parameters are allowed.

### 9.6 FLY-INSPIRED — secondary mechanism path

A reduced fly-inspired path may learn the projection from the 12 features into the four opponent arms while preserving the same opponent/rectification/integrate-and-fire architecture.

It is reported separately and may not be mislabeled as FLY-BIO or used to hide failure of FLY-BIO.

### 9.7 Hybrid routing systems

Two hybrids are mandatory:
- `CODE-STRONG → LLM-LUNA`
- `FLY-BIO → LLM-LUNA`

The prefilter forwards ticks in WATCH or ALERT state. LLM-LUNA then makes the final ALERT/NO-ALERT routing decision from the same current/past numeric sequence.

An LLM-only comparator runs LLM-LUNA on every **active tick**, defined as a tick with `mentions_5m > 0`.

The active-tick gate is deterministic and is not counted as a learned prefilter.

## 10. Tuning discipline

Development split:
- implement features;
- fit scalers/statistics;
- develop code;
- inspect diagnostics;
- fix label/acquisition defects.

Tuning split:
- choose CODE hyperparameters and operating threshold;
- choose FLY global gains/decay/thresholds;
- choose any predeclared FLY-INSPIRED parameters;
- validate the fixed LLM prompt/schema;
- freeze all systems.

Holdout:
- no fitting;
- no prompt edits;
- no threshold changes;
- no feature/schema changes;
- no exclusion of inconvenient issuers/events after seeing outcomes.

Any material change after S20 must be recorded and returns the project to S10/S20 before a new final benchmark.

## 11. Benchmark sets

### 11.1 Primary continuous detector benchmark

Applies to:
- CODE-CUSUM
- CODE-HGB / CODE-STRONG
- FLY-BIO
- FLY-INSPIRED if implemented

Evaluation covers the complete chronological 2022-2023 holdout stream for all 100 issuers.

This is the primary scientific comparison because it avoids sampled-negative prevalence distortion.

### 11.2 LLM routing benchmark

To control LLM cost while preserving a frozen comparison:

- select up to 200 holdout target events by ascending SHA-256 of `accession_numbers + issuer_CIK`;
- for each selected target event, create one matched negative episode for the same issuer;
- negative anchor must be at least 24 hours from any qualifying target event, contain at least one active tick, and match weekday plus 4-hour UTC time-of-day bucket where possible;
- if multiple negatives qualify, select the lowest SHA-256 of `issuer_CIK + anchor_timestamp`;
- each episode spans 120 minutes before through 60 minutes after its anchor.

The same fixed episode manifest is used for LLM-only, CODE→LLM, and FLY→LLM.

## 12. Primary metrics

### Quality

1. **On-time event recall** — fraction of target events with >=1 alert in the on-time target window.
2. **Non-target alert rate (NTAR)** — externally counted alerts outside all target gray windows per issuer-day.
3. **Recall@NTAR<=0.05/issuer-day** — primary detector operating metric.
4. **Median event alert offset** — first alert timestamp minus `t0`; negative is earlier.
5. **Duplicate alert rate** — suppressed alerts within 60-minute cooldown per detected event.
6. **Routing episode false-alert rate** — fraction of matched negative episodes with >=1 final alert.

Because SEC 8-K targets do not cover all potentially useful investment news, alerts outside target windows are called **non-target alerts**, not universally false news alerts.

### Time

Measure:
- p50/p95 decision latency per tick;
- throughput in ticks/second;
- event alert offset;
- shared feature-preprocessing latency separately from model decision latency;
- end-to-end routing latency for LLM paths.

### Cost

For local systems:
- wall-clock compute time;
- process CPU time;
- peak RSS;
- GPU time/memory if any GPU is used;
- compute resource per 100,000 ticks.

For LLM paths:
- request count;
- input/output/reasoning tokens as reported by API;
- cached versus uncached input tokens;
- billed USD using a price snapshot saved with the run manifest;
- LLM calls per detected target event.

Newsroom-scale projections must be derived from measured rates and clearly labeled projections rather than measured production facts.

## 13. Measurement environment

At S60, freeze and record:
- host hardware;
- OS;
- Python version;
- package lock;
- thread count;
- CPU/GPU affinity if set;
- API model ID and model snapshot information if exposed;
- API price snapshot.

Local latency benchmark:
- one warm-up pass;
- five measured passes;
- identical feature vectors and ordering;
- report median of per-pass p50/p95 and total throughput.

Do not compare an optimized batch code path against an intentionally unbatched fly path without reporting both equivalent operating modes.

## 14. Statistics

Primary comparisons are paired on the same issuer/event stream.

Report:
- point estimates;
- 95% confidence intervals;
- paired bootstrap difference for event recall;
- issuer-cluster bootstrap for stream-level NTAR/cost summaries.

Use 10,000 bootstrap resamples with a fixed recorded seed.

Primary non-inferiority margin for event recall:
- **3 percentage points** for FLY-BIO versus CODE-STRONG.

No claim of non-inferiority is allowed unless the lower bound of the 95% confidence interval for `Recall_FLY - Recall_CODE` is >= -0.03.

## 15. Frozen success / continuation / kill criteria

### 15.1 Minimum quality floor

A fly path is not eligible to continue if, on final holdout at the declared operating point:
- on-time event recall < 0.90; or
- NTAR > 0.05 per issuer-day.

### 15.2 Scientific continuation gate for FLY-BIO

Continue the biological fly direction only if **all** are true:

1. Minimum quality floor is met.
2. Recall is non-inferior to CODE-STRONG within the 3-point margin.
3. FLY-BIO has at least one material advantage over CODE-STRONG:
   - >=20% lower NTAR at matched recall; **or**
   - median event alert is >=5 minutes earlier; **or**
   - >=20% lower p95 model-decision latency; **or**
   - >=20% lower measured model compute cost per 100,000 ticks.
4. No claimed advantage is obtained by worsening another primary axis by more than:
   - 3 percentage points recall;
   - 20% NTAR;
   - 20% p95 decision latency;
   - 20% compute cost.

### 15.3 Hybrid business gate

For `FLY-BIO → LLM-LUNA` versus `CODE-STRONG → LLM-LUNA`:

- recall loss must be <=2 percentage points; and
- at least one must hold:
  - >=20% fewer LLM calls;
  - >=15% lower total measured routing cost;
  - median final alert >=5 minutes earlier.

For any cheap-filter hybrid versus LLM-only to be called operationally useful:
- LLM call count or LLM dollar cost must fall by >=50%; and
- on-time recall loss must be <=2 percentage points.

### 15.4 Kill rule

Stop expansion into harder FlyBrain labs if CODE-STRONG Pareto-dominates FLY-BIO and CODE→LLM Pareto-dominates FLY→LLM on the measured Cost–Time–Quality axes, and the continuation gates above are not met.

A negative result is a valid LAB-001 result.

### 15.5 Redesign rule

Return to S10/S20 rather than continuing if:
- the FNSPID timestamps/provenance cannot support the frozen 5-minute causal stream;
- SEC event linkage quality is materially defective;
- the FlyWire v783 LPLC2/GF manifest cannot be reconstructed reproducibly;
- a protocol bug invalidates comparability.

Protocol redesign must be justified from data/instrumentation defects, not because holdout results are unfavorable.

## 16. Reproducibility artifacts required before S70

At minimum:
- source download manifest with URLs, commit IDs, byte sizes, SHA-256 hashes;
- issuer/CIK universe manifest;
- SEC accession/event manifest;
- machine-readable feature schema;
- exact chronological split manifest;
- holdout isolation test;
- CODE configuration files;
- FLY-BIO topology/weight manifest;
- fixed LLM prompt + response schema;
- package lock/environment manifest;
- run manifest with random seeds;
- raw system outputs before aggregate analysis.

## 17. State transition

This protocol satisfies the S10 exit gate by freezing:
- hypothesis;
- data/provenance plan;
- target labels;
- competitor definitions;
- permitted input schema;
- Cost/Time/Quality metrics;
- leakage rules;
- chronological splits;
- numeric continuation/kill criteria.

After this document is committed, the project state is **S20 — EXPERIMENT_LOCKED**.

The next action is acquisition/harness implementation only: build reproducible FNSPID + SEC acquisition, normalize the frozen schema, create manifests/hashes, and validate that the dataset can be constructed without running a benchmark.
