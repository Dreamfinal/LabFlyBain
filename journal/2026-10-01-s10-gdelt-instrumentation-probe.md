# 2026-10-01 — S10 GDELT instrumentation and issuer-mapping probe

## Intent

Continue the D-012 LAB-001 data-instrumentation redesign without running a detector benchmark, training/tuning any model, or inspecting holdout performance.

This checkpoint tests whether GDELT can defensibly provide:

- source/publisher identity;
- organization-to-issuer mapping;
- article publication-time instrumentation;
- a causal temporal clock suitable for a redesigned LAB-001 stream.

No replacement source is pinned by this checkpoint.

## Deterministic probe design

### GKG sampling

Three representative UTC days were sampled:

- 2018-01-02;
- 2021-06-15;
- 2023-06-15.

Eight 3-hour anchors were used per day. For each anchor the probe used the first available 15-minute GKG file within that hour. Two 2018 anchor files were absent and deterministically fell forward to 09:15 and 12:15.

Total:

- 24 GKG files;
- 46,057 rows.

Raw/sample files remain under ignored `data/cache/candidate_gdelt/`.

The committed machine-readable evidence is:

- `experiments/LAB-001-market-loom/manifests/gdelt-instrumentation-probe.json`.

### Issuer selection

The issuer probe did not hand-pick companies.

The deterministic set is the top 10 FNSPID development-period tickers by article count from the existing normalized database:

| Rank | Ticker | Development rows |
|---:|---|---:|
| 1 | INTC | 6,407 |
| 2 | GILD | 5,247 |
| 3 | GOOG | 4,269 |
| 4 | BABA | 4,249 |
| 5 | BA | 4,055 |
| 6 | DIS | 3,911 |
| 7 | T | 3,669 |
| 8 | WMT | 3,490 |
| 9 | FDX | 3,408 |
| 10 | MU | 3,284 |

Ticker, CIK, and legal-name identities were checked against the SEC `company_tickers_exchange.json` source.

The mapping probe used conservative normalized legal-name/brand aliases and exact organization-surface matches. It did not use ticker substring matching.

## GKG source-identity evidence

Across the 46,057 sampled rows:

- `V2SOURCECOMMONNAME` nonblank: 46,057 / 46,057 = 100%;
- `V2Organizations` nonblank: 34,022 / 46,057 = 73.87%;
- distinct sources per sampled batch:
  - minimum 274;
  - median 453.5;
  - maximum 844.

Interpretation:

- GKG source-domain identity is viable in this sample;
- source-count, source-entropy, and independent-source-growth features remain instrumentable at domain level under a GDELT observation-time design;
- organization extraction is useful but incomplete and must not be treated as a perfect issuer-label field.

## GKG precise-publication-time evidence

GKG EXTRAS can contain `PAGE_PRECISEPUBTIMESTAMP`; this was not visible in the earlier three-field audit.

Measured across the 46,057 rows:

- precise timestamp present: 24,292 = 52.74%;
- absent: 47.26%.

Coverage by representative year:

| Year | Rows | Precise timestamp | Coverage |
|---:|---:|---:|---:|
| 2018 | 17,525 | 10,411 | 59.41% |
| 2021 | 12,339 | 5,899 | 47.81% |
| 2023 | 16,193 | 7,982 | 49.29% |

Presence alone is not sufficient evidence of a valid causal timestamp.

Among the 24,292 rows with a precise timestamp:

- 954 (3.93%) were more than 5 minutes *after* the GDELT observation timestamp;
- 122 were 0-5 minutes after observation;
- 173 were 0-15 minutes before observation;
- 6,089 were 15-60 minutes before observation;
- 15,928 were 1-24 hours before observation;
- 494 were 1-7 days before observation;
- 532 (2.19%) were more than 7 days before observation.

Spot checks included implausibly stale timestamps several years before the observation and future timestamps several hours after the observation, consistent with source metadata/timezone quality problems.

Measured fact:

> `PAGE_PRECISEPUBTIMESTAMP` is useful metadata for some rows but cannot be the unconditional primary causal clock for a five-minute full-stream benchmark.

## GEMG probe

Representative GEMG samples were fetched only as small historical files.

Corrected publication-time extraction deliberately excludes publisher-name metadata from timestamp coverage.

| Sample | Rows | Pub-date/time candidate | Candidate coverage | Has obvious time component | Time-component coverage |
|---|---:|---:|---:|---:|---:|
| 2018-07-16 00:01 | 2,653 | 1,193 | 44.97% | 1,088 | 41.01% |
| 2021-06-15 12:01 | 791 | 528 | 66.75% | 496 | 62.71% |
| 2023-06-15 12:02 | 1,251 | 920 | 73.54% | 865 | 69.14% |

GEMG exposes useful META/JSON-LD fields such as `article:published_time`, `datePublished`, and related publisher-specific tags, but coverage is incomplete and heterogeneous.

A first-pass local heuristic accidentally counted keys containing `publisher` as time metadata. That result was discarded. The committed manifest uses the corrected audit only.

GEMG historical coverage also starts in July 2018, so it cannot by itself reproduce the full original January-2018-start development period.

## GAL probe

Small GAL samples show:

- `date`, `domain`, and `outletName` are populated in all sampled rows;
- human-readable outlet names are often available in addition to domains.

However GDELT's GAL documentation defines `date` as a mixed field: roughly 30% use an exact publication timestamp and otherwise it falls back to when GDELT saw the article.

The GAL record itself exposes no provenance flag distinguishing those two cases.

Therefore GAL `date` cannot be used as an unmarked exact-publication-time clock.

GAL backfiles begin in 2020, so GAL also cannot preserve the original 2018-2023 split unchanged.

## Organization → issuer mapping probe

Across the deterministic ten-issuer set:

- mapped articles by conservative exact organization aliases: 1,260;
- title/URL issuer-surface evidence articles: 311;
- title/URL evidence without a matching GKG organization alias: 60;
- observable title/URL → organization miss proxy: 19.29%;
- GKG organization mappings without title/URL issuer surface: 1,009;
- articles mapping to more than one probed issuer: 47;
- alias collisions inside the ten-issuer table: 0.

The observable miss proxy is issuer-dependent:

- BA: 6.67%;
- WMT: 5.88%;
- FDX: 0% in this small sample;
- GOOG: 18.10%;
- DIS: 14.10%;
- INTC: 41.38%;
- BABA: 55.56%;
- GILD: 50% on a tiny denominator;
- T: 100% on five title/URL evidence rows;
- MU: 100% on one title/URL evidence row.

These values are instrumentation diagnostics, not detector metrics.

Important limitation:

GKG `V2Organizations` represents organizations mentioned in the article, not a guaranteed primary-issuer/topic label. The 1,009 organization matches without title/URL surface evidence cannot be called false associations without article-level semantic review.

Therefore this probe establishes that issuer mapping is promising but not yet accurate enough to pin as the LAB-001 issuer-association contract.

## Temporal-semantics conclusion

The empirical evidence does not support a full-stream five-minute publication-time clock for the GDELT candidate:

1. exact publication time is missing for 47.26% of sampled GKG rows;
2. some populated precise timestamps are causally implausible relative to GDELT observation;
3. GEMG publication metadata is incomplete and heterogeneous;
4. GAL intentionally mixes exact publication time and GDELT observation fallback without a per-record provenance flag.

By contrast, the GKG observation timestamp has explicit 15-minute availability semantics and the sampled source-domain field is 100% populated.

Decision D-013 therefore records:

- five-minute publication-time semantics are unsupported as the primary GDELT clock;
- 15-minute GDELT observation time is the viable candidate causal clock;
- GDELT is still not pinned as the replacement source.

## Source/publisher feature viability

For a 15-minute GKG-observation design, the following remain viable in the sampled instrumentation:

- distinct source-domain count;
- source-domain entropy;
- independent-source growth;
- source spread across observation windows.

Organization/entity mapping remains a separate unresolved layer and must not be conflated with source identity.

Any shift from the v1.0 five-minute windows to 15-minute observation bins is a material protocol change. The frozen v1.0 feature names/window definitions may not be silently reused.

## External documentation checked

Official GDELT documentation used during interpretation:

- GKG article metadata / `PAGE_PRECISEPUBTIMESTAMP`:
  `https://blog.gdeltproject.org/new-gkg-2-0-article-metadata-fields/`
- GEMG:
  `https://blog.gdeltproject.org/announcing-the-global-embedded-metadata-graph/`
- GAL:
  `https://blog.gdeltproject.org/announcing-the-gdelt-article-list-rss-feed/`

SEC identity source:

- `https://www.sec.gov/files/company_tickers_exchange.json`

## What this checkpoint does not establish

It does not:

- pin GDELT;
- approve a protocol v1.1;
- prove semantic issuer-association precision;
- train/tune any system;
- run Code/LLM/Fly;
- inspect detector holdout performance;
- produce Recall, NTAR, latency, quality, or cost claims.

## Exact next action

Continue S10 with targeted issuer-association validation before source pinning:

1. expand the deterministic/manual-audit mapping probe, especially low-signal/ambiguous issuers such as AT&T and Micron;
2. freeze and test alias/entity rules that distinguish legal issuer names, major brands, subsidiaries, and incidental organization mentions;
3. quantify issuer-filtered GKG row density and independent-source diversity under 15-minute observation-time semantics across representative chronological periods;
4. decide whether GDELT GKG plus a defensible issuer-association policy is sufficient, or whether another source/association layer must be probed;
5. only after that evidence, decide the replacement source, chronological split implications, and draft a new protocol version.

No benchmark may begin in this state.

## Completion checks

At this checkpoint:

- both committed JSON manifests parse successfully with `python -m json.tool`;
- `python -m unittest discover -s tests -v`: 29 tests passed, 0 failed;
- `git diff --check` is required to pass before commit;
- raw GKG/GEMG/GAL samples and local probe scripts remain under ignored `data/cache/` and must not be staged.
