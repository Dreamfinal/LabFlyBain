# 2026-10-01 - S10 free-source documentation gate v2

## Intent

Execute the exact next action under D-021 without acquiring new candidate-source records: screen replacement/complement news-source paths at the documentation/terms level and reject any path that cannot reproduce the required 2018-2020 development evidence for $0 while also satisfying the existing commercial-use and provenance gates.

The controlling contract is `experiments/LAB-001-market-loom/source_screen_plan_v2.json`. D-016, D-017, and D-018 remain immutable.

## Evidence boundary

This work block is documentation-only.

- No new candidate-source article records were acquired.
- No new candidate-source issuer coverage was inspected.
- No 2021-2023 source-selection evidence was used.
- No SEC target outcomes, market outcomes, model performance, Recall, NTAR, benchmark latency, benchmark cost, or benchmark quality were used.
- No paid API, subscription, historical add-on, enterprise entitlement, trial, promotional credit, or vendor exception was used.
- D-016 thresholds and D-017 aliases/mappings were not changed.

The machine-readable result is `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2.json`.

## Documentation screen

### GDELT

Documentation gate result: **passes the $0 and commercial-use documentation gates, but cannot advance as the unchanged direct architecture**.

GDELT states that its released datasets are available for unlimited and unrestricted academic, commercial, or governmental use without fee, with redistribution permitted subject to citation.

Relevant documentation:
- https://www.gdeltproject.org/about.html
- https://www.gdeltproject.org/data.html

However, D-018 is immutable: the direct GDELT + D-016 + D-017 architecture qualified only 7 / 632 registry candidates and cannot support the intended 100-issuer universe. D-021 does not authorize lowering thresholds or broadening aliases. GDELT may only be reconsidered inside an explicitly new complement architecture. This screen did not identify a second component that passes all D-021 documentation gates.

### Tiingo

Result: **reject before data acquisition — paid required history**.

D-020 already established that the required 2018-2020 historical news access depends on paid commercial/institutional entitlement. D-021 makes that an immediate hard failure even though Tiingo had an admissible crawl-time field under the old screen.

### Finnhub

Result: **reject before data acquisition — required historical Company News is tied to Enterprise access**.

Relevant documentation:
- https://api.finnhub.io/pricing-startups-and-enterprise

Finnhub advertises 20 years of Company News and commercial-use rights on its Enterprise offering. That does not provide a reproducible $0 path for the frozen screen.

### NewsAPI.ai / Event Registry

Result: **reject before data acquisition — historical archive is part of the paid token plans**.

Relevant documentation:
- https://newsapi.ai/plans
- https://www.newsapi.ai/documentation

The free account is finite evaluation-style access. The plans page places historical access since 2014 inside paid packages and documents higher token consumption for historical searches. It does not satisfy the D-021 reacquisition rule.

### NewsAPI.org

Result: **reject before data acquisition — free tier is development/testing only and one-month history**.

Relevant documentation:
- https://newsapi.org/pricing

The $0 Developer plan exposes articles only up to one month old and is not permitted for production/internal production use. Longer historical/production access is paid.

### NewsCatcher

Result: **reject as standalone — chronology**.

The preserved D-020 evidence remains controlling: its archive begins in January 2019, so a standalone architecture cannot satisfy the frozen 2018-2020 chronology.

### Currents API

Result: **reject before data acquisition — free history only 30 days**.

Relevant documentation:
- https://currentsapi.services/en/product/price

The free plan documents recent history up to 30 days. Paid plans extend the archive, but the frozen screen cannot buy them.

### Mediastack

Result: **reject before data acquisition — free tier is Non-Commercial and lacks history**.

Relevant documentation:
- https://mediastack.com/pricing/

The free plan explicitly states Non-Commercial Use and lacks historical data; paid plans add both Commercial Use and Historical Data. It fails both D-021 gates for the free path.

### The News API

Result: **reject before data acquisition — public terms do not permit the required commercial automated use**.

Relevant documentation:
- https://www.thenewsapi.com/pricing
- https://www.thenewsapi.com/tos

The pricing page advertises a $0 tier with historical data, but the public Terms grant access solely for personal, non-commercial use, restrict commercial endeavors unless specifically approved, and prohibit automated/non-human access. The pricing claim therefore cannot satisfy the frozen commercial automated-use gate.

### Guardian Open Platform

Result: **reject before data acquisition — retention/use contract incompatible with LAB-001**.

Relevant documentation:
- https://www.theguardian.com/open-platform/terms-and-conditions

The Developer terms require held OP Content to be re-requested or deleted at least every 24 hours. Rights Managed and Full Access require separate arrangement. This does not establish the internal retention/use rights required by the frozen commercial-use contract for reproducible LAB-001 evidence.

### Common Crawl / CC-News

Result: **reject before data acquisition — third-party commercial rights are not explicitly granted**.

Relevant documentation:
- https://www.commoncrawl.org/terms-of-use
- https://huggingface.co/datasets/stanford-oval/ccnews

Common Crawl is openly accessible, but its Terms state that Crawled Content may remain subject to the original owners' separate terms and rights and explicitly recommend legal counsel before commercial use. The CC-News dataset card reports an unknown license. D-021 requires ambiguous commercial status to fail closed.

### Media Cloud

Result: **reject before data acquisition — third-party news-content rights are not granted**.

Relevant documentation:
- https://www.mediacloud.org/legal/media-cloud-terms-of-use

Media Cloud permits broad use of its own aggregate outputs but explicitly says it cannot grant permission to use third-party news content and describes the platform as designed for academic, nonprofit, and journalistic research rather than as a commercial tool. This is insufficient for the required commercial automated internal processing/retention gate.

### NELA-GT 2018-2020

Result: **reject before data acquisition — original archive is no longer reproducibly reacquirable; accessible derivative is NonCommercial**.

Relevant documentation:
- https://huggingface.co/datasets/ioverho/misinfo-general
- https://github.com/MELALab/nela-gt

NELA was initially attractive because the corpus schema includes article ID, source, title, publication timestamp, collection timestamp, and URL, and the 2018/2019/2020 iterations cover hundreds of publishers. The current `misinfo-general` dataset card documents that the original NELA corpora were downloaded from Harvard Dataverse under CC0 1.0 but have since been de-accessioned. The available derivative is licensed CC BY-NC-SA 4.0.

This is a D-021 hard failure. Historical open licensing does not rescue an archive that another authorized session can no longer reacquire from the documented original path, and the accessible NonCommercial derivative cannot satisfy the company-use gate.

### All the News 2.0

Result: **reject before data acquisition — NonCommercial and incomplete 2020 chronology**.

Relevant documentation:
- https://components.one/datasets/all-the-news-2-news-articles-dataset

The dataset explicitly states that it is for non-commercial research purposes only and ends on 2020-04-02, before multiple D-016 sampled dates in 2020.

## Result

No newly screened replacement source passes all D-021 hard documentation gates.

GDELT remains the only reviewed path in this block with an explicit no-fee commercial-use grant, but its unchanged direct architecture is already an immutable D-018 failure and no documentation-qualified second component was found for a new complement architecture.

Therefore:

- no source is authorized for the frozen D-016-calendar schema/provenance probe;
- no parser/association freeze is started;
- no broad 2018-2020 candidate coverage is authorized;
- the intended universe remains 100 issuers;
- D-016 viability floors remain unchanged;
- protocol v1.1 and S20 remain unauthorized.

This is recorded as an **S10 design failure under the current D-021 source-screen contract**, not as permission to pay for data or weaken the gates.

## Durable decision

Record D-022: the D-021 free-source documentation screen yields no documentation-qualified replacement/complement architecture. LAB-001 remains in S10 / `redesign_required`.

Any material continuation that changes the $0 requirement, source classes, intended universe, chronology, license gate, or other frozen source-screen semantics requires a new explicit owner/design decision before new evidence is inspected.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2.py` with 3 integrity tests.
- Targeted source-screen/documentation tests: 9 passed, 0 failed.
- Full unittest suite: 61 passed, 0 failed.
- `git diff --check`: passes.
- No new candidate-source records or issuer coverage were acquired or inspected.
