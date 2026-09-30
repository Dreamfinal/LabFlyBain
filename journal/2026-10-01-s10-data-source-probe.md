# 2026-10-01 — S10 candidate news-source probe

## Intent

Begin the LAB-001 data-instrumentation redesign required by D-012. Probe small candidate samples before pinning any replacement source. This work does not change the protocol, run a benchmark, inspect holdout performance, or tune any model.

## Candidate A — Yahoo Finance / CommonCrawl financial-news-dataset

Source:
- GitHub: `FelixDrinkall/financial-news-dataset`
- Coverage advertised: 2017-2023
- Structured fields include `date_publish` and `source_domain`.
- License in the source repository: CC BY-NC-SA 4.0.

Local ignored probe files:
- `data/cache/candidate_yahoo/2018_processed.json.xz`
- `data/cache/candidate_yahoo/2021_processed.json.xz`
- `data/cache/candidate_yahoo/2023_processed.json.xz`

Measured sample audit:

| Year | Rows | parseable date_publish | nonblank source_domain | exact-midnight fraction | distinct timestamps |
|---|---:|---:|---:|---:|---:|
| 2018 | 407 | 407 (100%) | 407 (100%) | 14.25% | 390 |
| 2021 | 20,706 | 20,706 (100%) | 20,706 (100%) | 0.57% | 16,116 |
| 2023 | 24,811 | 24,811 (100%) | 24,811 (100%) | 0.33% | 22,789 |

However every sampled `source_domain` is `finance.yahoo.com`. The dataset therefore preserves useful intraday publication times but not independent publisher identity as a structured field. Some article bodies embed syndicated publisher names, but deriving publisher identity from article text would be a different and much less defensible instrumentation path.

Business constraint: the source repository license is NonCommercial, so this dataset is not a good production-facing foundation for the company's commercial newsroom even aside from source-diversity limitations.

## Candidate B — GDELT 2.1 GKG

Source:
- GDELT 2.0/2.1 Global Knowledge Graph raw 15-minute files.
- `DATE` is the GDELT observation/update timestamp.
- `V2SOURCECOMMONNAME` identifies source domain/common source.
- `V2DOCUMENTIDENTIFIER` provides the source document URL for web records.
- GDELT states its released datasets are available for unrestricted academic, commercial, or governmental use with attribution.

Local ignored probe files:
- `data/cache/candidate_gdelt/20180102000000.gkg.csv.zip`
- `data/cache/candidate_gdelt/20210615120000.gkg.csv.zip`
- `data/cache/candidate_gdelt/20230615120000.gkg.csv.zip`

Measured 15-minute batch audit:

| GDELT batch | Rows | nonblank source | distinct sources | web URLs | nonblank V2Organizations |
|---|---:|---:|---:|---:|---:|
| 2018-01-02 00:00 UTC | 1,358 | 1,358 | 454 | 1,358 | 1,030 (75.85%) |
| 2021-06-15 12:00 UTC | 1,532 | 1,532 | 411 | 1,532 | 1,178 (76.89%) |
| 2023-06-15 12:00 UTC | 2,235 | 2,235 | 457 | 2,235 | 1,560 (69.80%) |

Spot checks also found rows whose `V2Organizations` mention Apple or Microsoft, confirming that organization-level filtering is present in the source representation. This does not yet prove ticker/CIK mapping quality.

## Interpretation

The two candidates fail/succeed on different dimensions:

- Yahoo/CommonCrawl: strong publication-time precision, weak publisher diversity, restrictive NonCommercial license.
- GDELT GKG: strong source diversity and broad historical availability, open commercial-use terms, but native cadence is 15 minutes and `DATE` is observation time rather than article publication time.

Therefore neither candidate can be silently substituted into protocol v1.0.

GDELT is the stronger surviving candidate for the next probe because it preserves independent source identity and is compatible with commercial experimentation, but using it would require an explicit protocol redesign of time semantics and likely cadence unless a GDELT derivative such as GEMG/GAL provides defensible publication-time metadata at finer resolution.

## Exact next action

1. Probe GDELT organization→issuer mapping quality on a deterministic small issuer set.
2. Probe GEMG/GAL metadata availability/completeness for article publication times and source identity across representative years.
3. Quantify whether a 5-minute cadence is supportable; otherwise evaluate a 15-minute cadence explicitly.
4. Do not pin GDELT or issue protocol v1.1 until these instrumentation questions are resolved.
