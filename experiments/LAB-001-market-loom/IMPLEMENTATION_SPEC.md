# LAB-001 S20 Implementation Specification

**Status:** frozen implementation clarification for the locked v1.0 protocol  
**State:** S20 — EXPERIMENT_LOCKED  
**Purpose:** make under-specified edge behavior deterministic before data-ready/model work.

This document does not change the LAB-001 target definition, permitted inputs, competitor definitions, chronological splits, metrics, or continuation/kill thresholds. If any item below is later judged to materially change those frozen elements, the state-machine reset rule applies before benchmark work.

## 1. Time and bins

- All normalized times are UTC.
- Decision cadence is exactly five minutes.
- A trailing window ending at decision time `t` is `(t-window, t]`.
- An article is first visible at the earliest five-minute boundary at or after its publication timestamp; an article exactly on a boundary is visible on that boundary.
- The source warmup begins at `2017-12-18T00:00:00Z` so the first development tick has a complete prior 14-calendar-day history.
- `previous_15m_count` for `growth_5_vs_prev15` is the sum of the three immediately preceding, non-overlapping five-minute bins and excludes the current bin.

## 2. Robust rate z-score

For the current `mentions_5m = x`:

```
median = median(prior 14 calendar days of 5-minute counts)
MAD = median(abs(history - median))
rate_z_5m = (x - median) / max(1.482602218505602 * MAD, 1.0)
```

The one-count denominator floor keeps the feature finite in the common degenerate case where historical mention counts are all identical/zero. Only past bins enter the statistic.

## 3. Headline normalization and clustering

The protocol normalization order is preserved: Unicode NFKC, lowercase, URL/ticker-punctuation removal, punctuation stripping except intra-token apostrophes, whitespace collapse, then token 3-grams.

Within the rolling 24-hour cluster window:
- Jaccard threshold is `>= 0.80`.
- Highest Jaccard match wins; ties use the earliest/stable representative headline ID.
- If both headlines have empty token-3-gram sets (fewer than three normalized tokens), they cluster only when their normalized headline strings are exactly equal. Distinct short headlines must not collapse merely because both 3-gram sets are empty.

## 4. Publisher features

Blank/missing publisher values are not treated as an independent publisher.

- `unique_publishers_15m` counts distinct nonblank publisher strings.
- `publisher_entropy_60m` uses nonblank publishers only.
- Normalized entropy is Shannon entropy divided by `ln(k)`, where `k` is the number of nonblank publishers; it is zero for `k < 2`.

## 5. Novelty

A cluster present in the trailing 15-minute window is novel when that cluster was not observed in the 24-hour interval immediately preceding the trailing 15-minute window. Current-window observations do not make themselves non-novel.

## 6. SEC acceptance timestamps

- Candidate filing metadata may be identified from SEC submissions JSON.
- Final selected-universe target events must be verified against the complete submission text `<ACCEPTANCE-DATETIME>`.
- Complete-submission timestamps are interpreted with U.S. Eastern DST rules and converted to UTC.
- For the LAB-001 2018-2023 interval, DST is the post-2007 U.S. rule: second Sunday in March at 02:00 local through first Sunday in November at 02:00 local.
- Header-derived UTC time must agree with SEC submissions `acceptanceDateTime` within one second or acquisition fails.

## 7. Event merging

For one issuer, sorted qualifying filings are merged against the earliest filing in the current event. A later filing joins only when:

```
later_acceptance - earliest_event_anchor <= 6 hours
```

This prevents transitive chaining from stretching one merged event beyond the frozen six-hour window.

## 8. Ticker/CIK mapping and operating-company filter

- Exact uppercase ticker match is preferred.
- Dot/hyphen aliasing is allowed only when the alias resolves to exactly one CIK.
- Exact or alias mappings that are genuinely ambiguous are excluded rather than guessed.
- SEC CIKs are normalized to ten digits.
- A mapped issuer is eligible only when the SEC submissions payload has top-level `entityType` equal to `operating` (case-insensitive). Missing or other entity types are excluded; no SIC/name heuristic substitutes for this field.
- The final 100-issuer mapping is hashed and frozen before tuning.

## 9. Storage/reproducibility

- Raw FNSPID and SEC artifacts remain under gitignored `data/raw/`.
- FNSPID is streamed; article bodies are never copied into the normalized news store.
- Large local normalized/feature data lives under gitignored `data/interim/` and `data/processed/`.
- Commit-candidate manifests live under `experiments/LAB-001-market-loom/manifests/`.
- Manifests store source hashes, byte sizes, pinned source identifiers, and repo-relative local paths.
- SEC acquisition respects the SEC fair-access rate ceiling and requires a declared `SEC_USER_AGENT` containing a contact email.

## 10. Integrity tests

S20 tests must cover at least:
- source/config pins and SHA-256;
- exact ordered 12-feature schema;
- chronological split boundaries;
- future-data causal isolation;
- event merging;
- ticker/CIK ambiguity;
- complete-submission acceptance-time conversion;
- missing-publisher handling;
- short-headline clustering degeneracy;
- large/multiline FNSPID CSV fields;
- raw article body exclusion from normalized storage.

These checks validate harness semantics only. They do not inspect benchmark performance.
