# S10 Development-Only Replacement / Complement Source-Screen Plan

## Status

This is the frozen D-019 source-screen contract for the D-018 redesign. It is frozen before inspecting any new candidate-source coverage. It is not protocol v1.1, does not pin a source, and does not authorize S20.

Default scientific scope remains exactly 100 issuers. A smaller universe is a separate material owner decision and must not be chosen from the observed GDELT result of seven qualifiers.

Machine-readable contract:
- `experiments/LAB-001-market-loom/source_screen_plan.json`

## Selection firewall

Only 2018-2020 development evidence may affect source or issuer feasibility in this screen. The following have zero selection effect:
- 2021-2023 candidate-source coverage or density;
- SEC target outcomes or event hit/miss outcomes;
- future market returns/prices;
- Code/LLM/Fly/Fly-inspired/hybrid performance;
- Recall, NTAR, benchmark latency, benchmark cost, or benchmark quality.

The broad screen candidate pool is bounded by the already-frozen 889 FNSPID development candidates in the D-017 evidence manifest. Name-based association may use only the unchanged D-017 registry. A source-native stable entity identifier may map other members of the same 889 raw pool, but this screen may not add issuers outside that pool after coverage is observed.

## Allowed candidate-source classes

1. Structured multi-publisher news archives with article/headline, a causal timestamp, original publisher identity, stable item identity/original URL, and reproducible 2018-2020 history.
2. Commercially licensed news aggregator or wire archives that preserve original editorial source/wire identity rather than only an aggregator host.
3. Open/commercially usable multi-publisher news or event indexes with original-document provenance, stable source identity, and a defensible causal observation/publication clock.
4. Federated original-publisher archives collected under one deterministic provenance contract.
5. Explicit multi-source complement architectures that satisfy the same clock, identity, deduplication, issuer-association, licensing, chronology, and missing-data rules.

Hard exclusions include NonCommercial/research-only/unclear commercial terms, aggregator-only source identity, no reproducible 2018-2020 archive, unmarked mixed timestamp semantics, unsafe ticker/name substring association, or any architecture whose selection depends on 2021-2023/targets/model results.

## Historical chronology and fixed development sample

Required history spans 2018-01-01 through 2020-12-31 UTC. The screening grid reuses the D-016 development calendar to avoid inventing a new evidence window after D-018:

- second Tuesday of January/April/July/October for 2018, 2019, and 2020;
- 00:00, 03:00, 06:00, 09:00, 12:00, 15:00, 18:00, and 21:00 UTC;
- 15-minute screening bins;
- 96 requested bins total.

Before issuer qualification, a candidate architecture must expose at least 90% of the 96 requested bins and at least three sampled days with some available data in every development year. This chronology gate is evaluated before issuer activity so missing archives cannot make issuer qualification artificially easier.

## Causal clock and provenance

Every record must use one explicitly documented clock type:
- original publication time, only when the source actually documents that semantic without an unmarked fallback; or
- first-observed/feed-availability time.

The normalized causal field is `available_at_utc`. Raw timestamp value, raw field name, timezone/semantic documentation, provider provenance, and `clock_type` must be retained. Observation time may never be relabeled as publication time. Crawl time, URL dates, page-text guesses, file mtimes, and later archive retrieval may not be used to backdate an item.

A complement architecture may include both admissible clock types only when every record remains tagged. If the same article appears through multiple admissible components, its canonical availability is the earliest admissible `available_at_utc`, while all contributing provenance is retained.

## Independent source identity

Source diversity must represent original editorial/publisher identity, not merely the portal or aggregator that hosts a copy. A stable source-provided publisher identifier is preferred; otherwise the normalized registrable domain of the original article URL is the deterministic fallback. Ambiguous identity fails closed.

Multiple feeds exposing the same original publisher collapse to one source identity. An aggregator host is not counted as an independent publisher when it simply republishes third-party material and the origin cannot be resolved.

## Commercial-use / license gate

A source may advance only when public license/terms or documented vendor terms permit the required commercial automated use. Required permission includes historical ingestion/API access, commercial internal processing for the intended newsroom, use/retention of the needed metadata (timestamp, title/headline, source identity, item identity/URL), and reproducible derived metrics/manifests.

NonCommercial, research-only, personal-use-only, or materially unclear commercial status fails closed. Proprietary raw content remains uncommitted unless separately approved.

## Scalable issuer association

Allowed association paths are:

1. a source-native stable issuer/entity ID with a deterministic, effective-dated mapping to ticker/SEC CIK; or
2. the already-frozen D-017 registry for name-based association, unchanged.

Source-native IDs may recover only issuers already in the frozen 889-candidate pool during this screen. Ambiguity fails closed. Subsidiaries, former names, mergers, and substantive name changes require an explicit effective-dated mapping frozen before broad coverage. Manual review may reject or annotate a mapping but may not add aliases/mappings after broad coverage is visible. Raw ticker substring matching is forbidden.

## Cross-source deduplication for complements

Complement architectures must deduplicate before coverage metrics. Hard duplicates are collapsed first by a shared semantic item/document ID, then by normalized canonical/original URL. If neither exists, the deterministic fallback is the frozen LAB-001 headline normalization plus token 3-gram Jaccard >= 0.80 within 24 hours for the same issuer.

A duplicate contributes one article/document to coverage counts. All contributing provenance is retained. The same original publisher represented by multiple feeds counts once. Dedup rules may not be tuned after coverage counts are seen.

## Missing / unavailable data

Every requested bin is classified as `available`, `archive_missing`, `access_denied_or_license_blocked`, `retrieval_failed`, or `parse_failed`.

Only available bins/days enter issuer activity denominators after the architecture-level chronology gate passes. Missing/unavailable bins are not zeros and are never shifted. Genuine available bins with zero rows remain true zero activity. Retrieval and parse failures remain distinguishable from zero activity.

## Predeclared 100-issuer coverage feasibility criterion

After chronology, clock, source identity, license, association, and dedup gates pass, the architecture is feasible only if at least 100 issuers pass every recurring multi-source viability floor below on the fixed 2018-2020 screen:

- active-day fraction >= 0.75;
- at least 3 active sampled days in each development year;
- active-bin fraction >= 0.20;
- median distinct sources per active day >= 2;
- at least 24 distinct sources across the development sample.

These are the unchanged D-016 instrumentation viability floors applied to a normalized, deduplicated 15-minute source screen; they are not detector-quality or benchmark thresholds. Activity denominators use available bins/days after the chronology gate.

If fewer than 100 issuers qualify, the source/architecture fails under this plan. Do not lower thresholds, change deduplication, broaden aliases/mappings, inspect later periods to rescue it, or use target/model outcomes. Record the failure and remain in S10.

## Execution order after this freeze

1. Check documentation/terms for chronology, clock, source identity, commercial use, and issuer-association mechanism before broad coverage.
2. Run a development-only schema/provenance probe on the frozen 96-bin calendar.
3. Freeze any source-specific parser and source-native entity crosswalk before broad issuer coverage.
4. Run broad 2018-2020 coverage against the frozen candidate pool and apply the fixed feasibility gates.
5. Only an architecture passing every hard gate and qualifying at least 100 issuers may advance to a source-pin/redesigned-instrumentation proposal.

Later-period drift, redesigned split/feature/target semantics, protocol v1.1, and S20 are later work. None may retroactively affect this source selection.

## Prior evidence boundary

D-016, D-017, and D-018 remain immutable. The direct GDELT path may not be repaired by relaxed thresholds or aliases. The prior Yahoo/CommonCrawl candidate remains unsuitable as a primary foundation because its structured source identity collapses to finance.yahoo.com and its license is NonCommercial. GDELT may be reconsidered only inside an explicitly new complement architecture that obeys this contract.

## Still prohibited

- protocol v1.1 or S20;
- benchmark/training/tuning;
- Recall/NTAR computation;
- benchmark latency/cost/quality computation;
- broad 2021/2023 source-selection evidence.
