# 2026-10-01 — S10 D-019 source documentation / terms gate

## Intent

Execute the first post-freeze step under D-019: evaluate candidate replacement/complement sources only from public product/API/license documentation before acquiring or inspecting any new candidate-source coverage.

No new candidate-source article records or issuer coverage were acquired or inspected in this work block. No 2021-2023 source evidence, SEC target outcomes, market outcomes, or model/benchmark performance influenced the screen.

Machine-readable result:
- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate.json`

## Local credential check

Environment-variable presence was checked without reading or logging secret values. No Tiingo, Finnhub, Event Registry/NewsAPI.ai, or NewsCatcher API credential is currently declared in the local environment.

## Candidate results

### Tiingo News API — advance to development schema/provenance probe, currently blocked

Documentation reviewed:
- https://www.tiingo.com/documentation/news
- https://www.tiingo.com/products/news-api
- https://www.tiingo.com/about/pricing
- https://app.tiingo.com/tos/

D-019 gate assessment:
- chronology: pass in principle only with commercial/institutional historical entitlement; product documentation advertises history into the 1990s/1995, while normal plans expose only recent news history;
- causal clock: pass using `crawlDate` only. Tiingo defines it as the UTC time the story is added to its database and always records it. `publishedDate` is not acceptable as the primary clock because Tiingo documents a crawler-discovery fallback when the source omits publication time;
- source identity: pass; `source` is documented as the news-source domain;
- commercial use: pass conditionally for the intended internal company research/processing under an appropriate commercial/institutional contract; redistribution is separate;
- scalable issuer association: use the unchanged D-017 title matcher for the screen. Tiingo's proprietary `tickers` field is diagnostic only unless a stable/effective-dated source-native crosswalk is frozen before broad coverage.

Tiingo is therefore the first candidate allowed to advance to the frozen-calendar development schema/provenance probe. The probe cannot be executed now because no API token is declared locally and the required 2018-2020 history is an entitlement beyond ordinary recent-history access.

### Finnhub Company News — hold before probe

Documentation reviewed:
- https://finnhub.io/docs/api/quote
- https://api.finnhub.io/pricing-startups-and-enterprise

Enterprise documentation provides commercial use and 20 years of Company News; Company News exposes headline, original URL, source, related symbols, and a `datetime` described as Published time. However, the reviewed docs do not define ingestion/fallback/first-observed semantics for that timestamp. Because D-019 requires a defensible causal clock before data inspection, Finnhub remains on hold and no API query is authorized for this screen yet.

### NewsAPI.ai / Event Registry — hold before probe

Documentation reviewed:
- https://newsapi.ai/plans
- https://www.newsapi.ai/documentation/examples

Paid plans advertise archive access since 2014 and the API exposes source/original-URL metadata plus `dateTime` and `dateTimePub`. The reviewed public docs do not define the two timestamp semantics/fallback behavior precisely enough for the D-019 causal clock, and the public pages inspected did not provide sufficiently explicit paid commercial-use/internal-processing terms. Hold before any data probe.

### NewsCatcher — fail as standalone replacement

Documentation reviewed:
- https://www.newscatcherapi.com/news-api
- https://www.newscatcherapi.com/company/legal/terms-of-conditions

The product documents an archive beginning in January 2019. A standalone NewsCatcher source therefore cannot satisfy D-019's required 2018-2020 chronology and is rejected as a standalone replacement without inspecting coverage. It is not globally rejected as a possible future component of an explicitly frozen complement architecture that independently supplies 2018 and passes every other D-019 gate.

## Decision

Advance Tiingo only to the development-only schema/provenance-probe stage, subject to obtaining an authorized commercial/institutional historical entitlement. Hold Finnhub and NewsAPI.ai/Event Registry before any data probe until their hard documentation gaps are resolved. Do not run standalone NewsCatcher.

## Blocker

The next executable probe requires an authorized Tiingo API token/contract entitlement with 2018-2020 news history. No such credential is declared on the machine. Do not invent, scrape, or bypass a credential/entitlement.

## Tests and checks

- Added tests/test_source_documentation_gate.py with 2 gate-integrity tests.
- Full unittest suite: 54 passed, 0 failed.
- Documentation-gate JSON parses successfully.
- Documentation-gate manifest SHA-256: 4e9541d3083b95ea9e7c999169d5f055d9a945e09287e03c22664dc7599a383a.
- git diff --check passes.
- Environment credential checks logged booleans only; no secret values were read or printed.
- No new candidate-source records or issuer coverage were inspected.

## Exact next action

1. Preserve D-019 and this documentation-gate result unchanged.
2. When an authorized Tiingo historical-news credential is available, run only a development-only schema/provenance probe on the frozen D-016 calendar with `crawlDate` as `available_at_utc`.
3. Validate returned schema, access mechanics, source identity, stable item identity, backfill behavior, and missing/unavailable classification without computing broad issuer coverage.
4. Freeze the Tiingo source-specific parser and unchanged-D-017 association implementation before any broad 2018-2020 issuer coverage.
5. If the entitlement cannot expose the required chronology/clock records, record Tiingo as failed and return to other D-019 candidates; do not relax the frozen screen.
