# 2026-10-01 — S10 GDELT issuer-association and density follow-up

## Scope

This work block continues LAB-001 in `S10 — LAB_READY / redesign_required`. It does **not** benchmark Code, LLM, Fly-Bio, Fly-inspired, or any detector. It does not calculate Recall, NTAR, latency, quality, or cost. Protocol v1.0 remains an audit reference only.

The goal was to answer the current source-instrumentation questions left after D-013:

1. can GKG organization metadata be turned into a reproducible issuer-association contract without treating organization mention as primary-topic truth;
2. can known weak issuers, especially AT&T and Micron, be handled without post-hoc per-article alias edits;
3. after applying a candidate association rule, is a 15-minute GDELT observation stream dense and source-diverse enough to remain viable.

Machine-readable evidence:

- `experiments/LAB-001-market-loom/manifests/gdelt-issuer-association-probe.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-issuer-association-manual-audit.json`

## Probe expansion

The prior GDELT instrumentation probe covered 24 GKG batches / 46,057 rows. This follow-up retained those files and added a contiguous 15:00-16:45 UTC window on the same representative days:

- 2018-01-02
- 2021-06-15
- 2023-06-15

The requested window is eight 15-minute bins per day. `20180102151500` returned HTTP 404, so it is recorded as **missing** rather than converted to zero or shifted to another observation time.

The resulting union is:

- 44 cached GKG files
- 98,701 GKG rows
- raw/sample archives remain ignored under `data/cache/candidate_gdelt/`
- the new manifest records SHA-256 hashes for the contiguous-window files and references the prior manifest for the original 24-file hashes

## Candidate issuer-association contract

The candidate output semantic is deliberately narrow:

> **issuer mention candidate, not primary issuer/topic**

Rules:

- `V2Organizations` may contribute only through exact normalized legal-name or frozen major-brand aliases.
- Safe PAGE_TITLE / decoded URL-path evidence may recover extraction misses.
- Surface fallback is alias-specific rather than one generic normalized-token matcher.
- Multiple issuers in one article are allowed.
- Subsidiaries are excluded unless a parent-child mapping and effective interval are explicitly frozen.
- Former names are excluded unless an effective interval is explicitly frozen.
- Ambiguous/common forms are excluded from organization-only matching unless a separately frozen corroboration rule exists.
- No alias is added or changed because of one observed article.

### Alias-specific guards discovered in this block

**Intel**

A permissive normalized surface rule matched the phrase `US intel report warns ...`. This is ordinary "intelligence", not Intel Corp. The strict candidate rule therefore accepts case-sensitive `Intel` in PAGE_TITLE or legal-name forms, but not a bare lower-case normalized `intel` surface token.

**AT&T**

Across the 98,701-row broad scan, strict frozen AT&T organization aliases produced:

- org-and-surface rows: 0
- org-only rows: 0
- strict surface-only rows: 13

GKG also emitted the organization string `T Inc` 26 times as an organization-field occurrence in the broad scan. That form is too ambiguous to promote into an issuer alias. It is therefore forbidden as an organization-only AT&T key. Safe AT&T title evidence and legal URL forms such as `att-inc` are permitted as fallback evidence.

**Micron**

The strict broad scan produced:

- org-and-surface rows: 3
- org-only rows: 36
- strict surface-only rows: 0

A permissive surface rule had also matched `Micron Ventures`. The strict rule excludes that case because a subsidiary/venture-arm mention must not be silently promoted to the parent issuer. This is a policy exclusion, not a claim that the subsidiary is unrelated.

## Broad strict stratum counts

The title/URL-to-organization miss proxy below is `surface_only / surface_total`. It is only an observable extractor-miss proxy under the frozen surface rules; it is **not** true recall.

| Issuer | Org + surface | Org only | Surface only | Union rows | Observable surface→org miss |
| --- | ---: | ---: | ---: | ---: | ---: |
| INTC | 22 | 176 | 7 | 205 | 24.14% |
| GILD | 1 | 26 | 2 | 29 | 66.67% |
| GOOG | 195 | 857 | 37 | 1,089 | 15.95% |
| BABA | 10 | 17 | 14 | 41 | 58.33% |
| BA | 117 | 301 | 7 | 425 | 5.65% |
| DIS | 139 | 611 | 15 | 765 | 9.74% |
| T | 0 | 0 | 13 | 13 | 100.00% |
| WMT | 61 | 258 | 4 | 323 | 6.15% |
| FDX | 22 | 32 | 2 | 56 | 8.33% |
| MU | 3 | 36 | 0 | 39 | 0.00% |

The denominator is very small for some issuers, so the percentages must not be compared as stable issuer quality scores.

## Deterministic manual audit

A 32-row audit set was selected by SHA-256 ordering:

`sha256(ticker|stratum|gdelt_stamp|url)`

Selection rule:

- one lowest-hash row from each non-empty issuer × stratum;
- AT&T surface-only oversampled to four rows;
- Micron org-only oversampled to three rows.

No article was swapped in or out after its content was inspected.

Labels:

- `direct`
- `incidental_valid`
- `probable_page_contamination`
- `unresolved`

Observed audit summary:

- direct: 18
- incidental valid: 6
- probable page contamination: 2
- unresolved: 6
- resolved rows: 26
- resolved rows consistent with an issuer mention: 24 / 26

This is a **small stratified diagnostic**, not a production precision estimate.

### By stratum

- `org_and_surface`: 9 / 9 reviewed rows were direct.
- strict `surface_only`: 12 / 12 reviewed rows were direct or valid incidental mentions.
- `org_only`: 3 valid incidental, 2 probable page contamination, 6 unresolved.

The org-only result is the important caution. `V2Organizations` is useful mention evidence, but it is not a primary-topic label and can be contaminated by page/template context.

Two concrete page-contamination diagnostics were recoverable:

1. the Walmart org-only sample pointed to the AP story about Guy Fieri's Times Square restaurant closure; equivalent syndicated copies contain no Walmart mention:
   - https://www.cbsnews.com/newyork/news/guy-fieris-times-square-restaurant/
2. the FedEx org-only sample pointed to Retail Dive's `Holiday returns to reach 1.4M in one day`; the article body discusses UPS and Walmart, while FedEx appears in surrounding listing/image metadata:
   - https://www.retaildive.com/news/holiday-returns-to-reach-14m-in-one-day/513826/

Other externally checked rows showed that org-only can also be real but incidental rather than noise, for example Google in Germany's social-media law coverage, Alibaba as a secondary stock mention, and Disney titles in a piracy story. Those cases reinforce the "issuer mention candidate" interpretation rather than a primary-topic interpretation.

## 15-minute issuer-filtered density

The strict candidate association contract was then applied to the contiguous 15-minute GDELT observation windows.

Each cell below is `rows / active bins / distinct sources`.

| Issuer | 2018 (7 available bins) | 2021 (8 bins) | 2023 (8 bins) |
| --- | ---: | ---: | ---: |
| INTC | 72 / 6 / 70 | 19 / 7 / 16 | 59 / 8 / 47 |
| GILD | 6 / 3 / 5 | 9 / 5 / 9 | 0 / 0 / 0 |
| GOOG | 226 / 7 / 161 | 175 / 8 / 133 | 206 / 8 / 156 |
| BABA | 11 / 6 / 10 | 12 / 6 / 9 | 8 / 4 / 8 |
| BA | 48 / 7 / 40 | 188 / 8 / 130 | 37 / 8 / 32 |
| DIS | 198 / 7 / 177 | 118 / 8 / 95 | 189 / 8 / 151 |
| T | 1 / 1 / 1 | 3 / 2 / 3 | 7 / 6 / 7 |
| WMT | 53 / 7 / 34 | 60 / 8 / 50 | 100 / 8 / 83 |
| FDX | 6 / 4 / 6 | 17 / 7 / 15 | 10 / 6 / 9 |
| MU | 4 / 3 / 3 | 1 / 1 / 1 | 33 / 8 / 24 |

Source entropy and per-window new-source-bin counts are recorded in the machine-readable manifest.

### Measured interpretation

- GOOG, DIS, BA, and WMT show strong row density and independent-source accumulation in these windows.
- INTC is also usable in these samples, though the level changes substantially by period.
- AT&T, Micron, Gilead, FedEx, and Alibaba show material sparsity in at least one representative period.
- Gilead is zero in the sampled 2023 two-hour window.
- Micron moves from 1 row / 1 source in the 2021 window to 33 rows / 24 sources in the 2023 window.
- AT&T moves from 1 active bin in the 2018 window to 6 active bins in the 2023 window.
- The stream therefore has material issuer and chronological drift.

These windows are intentionally small instrumentation probes. They are sufficient to show that the GDELT stream can be dense for some issuer-periods and sparse for others, but they are **not** sufficient to freeze a final issuer universe or chronological split.

## Source viability decision

GDELT remains the strongest surviving news-source candidate, but it is **not ready to pin** yet.

What is now defensible:

- D-013's 15-minute GDELT observation clock remains the candidate causal clock.
- domain-level source identity remains viable.
- a reproducible issuer-mention association contract can be defined with exact organization aliases plus guarded surface fallback.
- the filtered stream has strong density/source diversity for several issuer-periods.

What is not yet defensible:

- treating `V2Organizations` as primary-topic truth;
- using ambiguous aliases such as `T Inc`;
- silently promoting subsidiaries such as Micron Ventures;
- assuming the ten-issuer universe has uniform usable density across time;
- pinning GDELT or drafting/freeze-authorizing protocol v1.1 from one two-hour window per representative day.

## Exact next action

Remain in S10 and continue source viability validation:

1. expand contiguous 15-minute density sampling beyond a single two-hour window per representative day while keeping the candidate association rules frozen;
2. enlarge the deterministic org-only manual audit, focusing on page/template contamination and low-signal issuers;
3. decide whether LAB-001 needs a dedicated association/topicality layer or a revised issuer universe under GDELT;
4. only then decide the GDELT source pin and split/universe implications;
5. draft protocol v1.1 only after source, clock, association, universe, and split semantics are frozen.

No benchmark work is authorized.
