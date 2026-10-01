# 2026-10-01 - S10 free-source follow-up documentation screen 02

## Intent

Continue D-023's exact next action without changing the D-021 contract. Screen additional genuinely new source/API/archive paths at documentation/terms level only.

The following remain frozen and unchanged:

- $0 source/API/license access for all required 2018-2020 development evidence;
- commercial automated internal-use suitability;
- intended 100-issuer universe;
- D-016 development calendar and viability floors;
- D-017 identity/association protections;
- chronology, causal-clock, source-identity, deduplication, and missing-data rules;
- no 2021-2023/model/target evidence for source selection.

## Evidence boundary

- No candidate-source article/event records acquired.
- No candidate-source issuer coverage inspected.
- No paid access used.
- No trial, promotional credit, recurring credit, or evaluation access used.
- No D-016 threshold change.
- No D-017 alias/mapping expansion.
- No protocol v1.1, S20, benchmark, training, tuning, Recall, NTAR, latency, cost, or quality work.

Machine-readable result:

- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-02.json`

## 1. ReliefWeb API

Result: **reject before data access - commercial-use rights for partner content are not explicit enough for D-021**.

Documentation reviewed:

- https://apidoc.reliefweb.int/
- https://apidoc.reliefweb.int/fields-tables

Positive fit:

- public read API;
- no API fee;
- historical archive;
- ISO-8601 `date.created`;
- ISO-8601 `date.original`, documented as first published by the original source;
- stable ReliefWeb report ID;
- title;
- original report URL/origin;
- stable source IDs and source names.

Hard failure:

ReliefWeb states that Reports/Jobs/Training data is contributed by information partners and may contain copyrighted material owned by the original source, and instructs API users to respect original-source IP rights. The public API terms do not explicitly grant the commercial automated internal-use and metadata-retention rights required by D-021 for that partner stream.

The schema is unusually strong, but ambiguous third-party commercial rights fail closed before any probe.

## 2. NewsData.io

Result: **reject before data access - required 2018-2020 history is not available through the qualifying $0 path**.

Documentation reviewed:

- https://newsdata.io/
- https://newsdata.io/blog/pricing-plan-in-newsdata-io/
- https://newsdata.io/blog/how-to-make-your-first-request-with-newsdata-io/
- https://github.com/newsdataapi/newsdata.io-free-datasets

Positive fit:

- commercial API usage is documented;
- publication timestamp is documented in UTC/date-time form;
- stable article ID;
- original link;
- source ID/domain;
- multi-publisher archive;
- free account exists;
- separate static datasets are published under CC BY 4.0.

Hard failure:

The free API exposes recent/delayed news only. The archive endpoint and long historical windows are paid/plan-dependent. The free static-dataset catalogue is a set of curated snapshots and does not document a reproducible archive spanning the frozen 2018-2020 calendar.

D-021 requires the exact required development history to be reacquirable at $0, so a paid archive cannot rescue the free tier.

## 3. GNews API

Result: **reject before data access - free commercial-use and chronology gates fail**.

Documentation reviewed:

- https://gnews.io/pricing
- https://gnews.io/faq
- https://gnews.io/legal/terms-of-service

Hard failures:

- free plan is explicitly non-commercial/development-and-testing only;
- free history is only 30 days;
- paid historical archive begins in 2020, so it does not cover the required start of 2018 anyway.

No D-021 path exists.

## 4. World News API

Result: **reject before data access - chronology fails even before the $0 rule is considered**.

Documentation reviewed:

- https://worldnewsapi.com/pricing
- https://worldnewsapi.com/terms/

Hard failures:

- free history is one month;
- paid plans document history only back to 1 January 2022;
- subscription terms are fee-based.

It cannot reproduce 2018-2020 under the documented service.

## 5. Webz.io News API

Result: **reject before data access - $0/commercial/history gates fail**.

Documentation reviewed:

- https://webz.io/pricing/
- https://docs.webz.io/docs/webz/web-content-time-range
- https://webz.io/tos-lite/

Positive fit:

- rich structured news metadata;
- publication/crawl-time mechanisms;
- source/domain identity;
- title and URL;
- historical archive exists.

Hard failures:

- recent history is the self-service/free path; deeper history consumes credits or requires archive/high-volume access;
- the long archive is not included in the $0 path;
- legacy News API Lite terms expressly limit the free service to non-commercial use;
- recurring free account credit is still a credit-based access mechanism and cannot be used to satisfy D-021's frozen no-credit requirement for the evidence.

## 6. Perigon News API

Result: **reject before data access - no documented reproducible $0 historical path**.

Documentation reviewed:

- https://site.goperigon.com/data-solutions/pricing
- https://site.goperigon.com/CSA.pdf
- https://site.goperigon.com/data-solutions/news-api

Positive fit:

- multi-source news;
- publication date/time;
- URLs;
- entities/companies;
- historical-news use cases;
- internal-analysis use cases.

Hard failure:

Public access is subscription/order-form driven. The public documentation does not establish a reproducible $0 plan that exposes the required 2018-2020 evidence. D-021 fails closed when the qualifying free path is absent.

## 7. Open headline-archive federation: ABC + Times of India + HuffPost

Result: **reject before data access - causal clock fails**.

Documentation reviewed:

- ABC/A Million News Headlines: https://www.kaggle.com/therohk/million-headlines
- Times of India News Headlines: https://doi.org/10.7910/DVN/DPQMQH
- HuffPost News Category Dataset: https://www.kaggle.com/rmisra/news-category-dataset/data

Why it was considered:

This is a genuinely different architecture from the commercial APIs: federate several free/open single-publisher headline archives to obtain independent publisher identities without relying on an aggregator license.

Positive fit:

- archives are documented as free/open licensed;
- ABC covers 2018-2020;
- HuffPost spans 2012-2022;
- Times of India spans 2001 to mid-2020;
- headline text and publication-date fields are documented.

Hard failure:

All three documented timestamp fields are calendar dates, not publication or first-observed timestamps with time-of-day semantics. The frozen LAB-001 clock is 15-minute causal availability. D-021 explicitly forbids inventing or backdating a time-of-day from a day-level date.

The architecture therefore fails at the causal-clock gate before issuer coverage matters.

## Result

Seven genuinely new source/architecture paths were screened in this block.

None is authorized for a D-016-calendar schema/provenance probe.

The recurring pattern is now clearer:

1. commercial aggregators often have the required timestamp/source schema but put 2018-2020 history behind paid access;
2. freely downloadable open headline archives often have acceptable licensing but only day-level publication dates;
3. open multi-source indexes can have excellent provenance but fail closed when third-party commercial-use rights are not explicitly granted.

D-022/D-023's S10 design failure persists under the unchanged D-021 contract.

This does not claim that every possible source on the internet has been exhausted.

## Durable decision

Record D-024:

- retain D-021 unchanged;
- the seven candidates/architectures in this checkpoint do not advance;
- no data acquisition, schema probe, or coverage inspection is authorized;
- remain S10 / `redesign_required`.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2_followup_02.py` with 3 integrity tests.
- Targeted D-024 tests: 3 passed, 0 failed.
- Full unittest suite: 67 passed, 0 failed.
- `git diff --check`: passes.
- No candidate-source records or issuer coverage were acquired or inspected.

## Exact next action

Remain in S10.

Continue documentation discovery only for genuinely new candidates not already present in D-022, D-023, or D-024.

The highest-value remaining discovery direction is now narrower: prioritize sources where the **source or index itself owns or explicitly licenses the metadata for commercial reuse**, and where it exposes a documented **time-of-day publication/first-observed clock** across 2018-2020 at $0.

Do not spend effort rechecking ordinary commercial news APIs whose historical tier is paid, or open headline datasets whose documented timestamps are only dates.

A candidate may advance only after every D-021 documentation hard gate passes.
