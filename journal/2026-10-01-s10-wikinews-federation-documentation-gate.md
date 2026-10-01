# 2026-10-01 - S10 Wikinews federation documentation gate

## Intent

Continue from D-026 without changing D-021. Screen a genuinely new architecture that addresses the two recurring blockers simultaneously: Wikimedia Wikinews language editions as original publisher/editorial-origin streams, acquired through Wikimedia's public MediaWiki History dumps.

This checkpoint is documentation-only. It authorizes only a development schema/provenance probe if every documentation hard gate passes.

## Evidence boundary

- No candidate Wikinews records acquired or inspected.
- No issuer coverage inspected.
- No D-017 matching run.
- No paid access, trials, credits, or evaluation access used.
- D-016 thresholds and D-017 aliases/mappings unchanged.
- No 2021-2023 source-selection evidence, target outcomes, model evidence, benchmark work, protocol v1.1, or S20.

Machine-readable result:
- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-05.json`

## Candidate architecture

Candidate:
- `wikimedia-wikinews-language-edition-federation`

Class:
- frozen D-021 class `federated_original_publisher_archives`

Official Wikimedia distribution documentation lists 26 Wikinews language editions:
- ar, bs, ca, cs, de, en, es, fa, fi, fr, he, hu, it, ja, nl, no, pl, pt, ro, ru, sq, sr, th, tr, uk, zh.

All Wikinews editions were made read-only in May 2026. The candidate relies on public historical dumps, not live editorial activity.

## $0 and reproducible access

Pass for documentation probe.

Wikimedia MediaWiki History dumps:
- are public;
- are produced as full-history snapshots;
- contain history since the beginning of MediaWiki-time;
- are partitioned by wiki and time range;
- expose small-wiki histories in all-time files and larger wikis in time partitions;
- are regenerated regularly, so 2018-2020 history can be reacquired without a paid historical add-on.

No subscription, trial, credit, sales approval, or payment commitment is required.

Documentation:
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps
- https://wikitech.wikimedia.org/wiki/MediaWiki_Content_File_Exports

## Commercial-use / license gate

Pass for the 2018-2020 text/headline metadata needed by this candidate.

The Wikimedia Foundation implemented CC-BY-2.5 across all language versions of Wikinews in 2005. CC-BY permits commercial reuse with attribution. Later license changes do not remove the 2018-2020 grant. Wikimedia Terms likewise explicitly describe commercial reuse under the applicable free licenses.

This architecture does not require images or other non-text media with variable licenses.

Documentation:
- https://meta.wikimedia.org/wiki/Wikinews/License
- https://foundation.wikimedia.org/wiki/Terms_of_Use
- https://meta.wikimedia.org/wiki/How_to_use_or_reuse_our_content

## Causal clock

Pass for schema/provenance probe.

The candidate clock is not a claimed newspaper publication timestamp. It is a provider-recorded first-observed/platform-availability clock:
- filter the provider's revision-create events to the first revision of a page;
- candidate `available_at_utc` = first revision `event_timestamp`;
- cross-check against `page_first_edit_timestamp`;
- keep only documented provider timestamps; never infer time from article text, URL date, local file mtime, or later retrieval.

MediaWiki History documents `event_timestamp`, `page_first_edit_timestamp`, historical page title, page/revision ids, and historical namespace. MediaWiki timestamps are UTC.

Documentation:
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps
- https://www.mediawiki.org/wiki/Manual:Timestamp
- https://www.mediawiki.org/wiki/Help:Export

The probe must fail closed on restore/merge/deletion cases where first-revision semantics are not coherent.

## Headline, item identity, and provenance

Pass for schema/provenance probe.

Candidate fields:
- provider: Wikimedia;
- source/editorial origin: `wiki_db` / language edition;
- stable item: `wiki_db + page_id`;
- revision provenance: `revision_id`;
- candidate headline: `page_title_historical` at the first revision event;
- clock: `event_timestamp`, cross-checked with `page_first_edit_timestamp`.

MediaWiki History explicitly reconstructs historical page titles across page moves, avoiding use of a later current title as if it were the original headline.

## Source identity

Pass for probe, not yet a broad source-diversity claim.

The official Wikimedia list identifies 26 language editions. Under the candidate architecture each edition is treated as a candidate editorial-origin identity, because the provider exposes separate wiki databases/editions.

Before coverage, parser/dedup rules must fail closed on translations/reposts so derivative copies are not used to manufacture independent-source diversity. If the probe cannot support a defensible translation/repost rule, the candidate fails in S10.

## Issuer association

Pass method declaration only.

Use the unchanged D-017 title/alias registry against `page_title_historical`.

Do not:
- add multilingual company aliases;
- translate aliases after seeing coverage;
- search raw ticker substrings;
- introduce companies outside the frozen 889 candidate pool.

If the unchanged registry produces sparse foreign-language coverage later, that is evidence against the architecture, not permission to broaden the matcher.

## Deduplication path

Not frozen yet; this is intentionally a probe task.

The D-021 plan already freezes:
- shared provider item/document id;
- normalized canonical/original URL;
- same-issuer 24-hour normalized-title 3-gram Jaccard fallback.

Wikimedia also publishes interlanguage-link metadata that associates related pages across editions. The probe may inspect provider-native metadata such as `langlinks`, revision comments, and other documented fields only to determine whether a deterministic fail-closed translation/repost rule can be frozen before any broad coverage.

No dedup rule may be tuned after issuer counts are seen.

Documentation:
- https://www.mediawiki.org/wiki/Manual:Langlinks_table
- https://meta.wikimedia.org/wiki/Data_dumps/What%27s_available_for_download

## Documentation-gate result

**PASS TO SCHEMA/PROVENANCE PROBE ONLY.**

This is the first new D-021 candidate after D-022 that clears the documentation-level gates sufficiently to justify acquisition of development-only provider metadata.

It does **not** mean:
- Wikinews coverage is adequate;
- 100 issuers are feasible;
- 24 distinct sources per issuer are achieved;
- edition identities are finally accepted for source-diversity counting;
- a parser or dedup rule is frozen;
- the source is pinned;
- protocol v1.1 or S20 is authorized.

The candidate has only 26 edition identities against a D-016 floor of 24 distinct sources, so broad feasibility will be demanding. That fact does not itself fail the documentation contract because the cardinality ceiling is at least large enough to make the gate logically possible.

## Durable decision

Record D-027:
- keep D-021 unchanged;
- authorize only a frozen-calendar schema/provenance probe for the Wikimedia Wikinews language-edition federation;
- prohibit issuer coverage/matching during that probe;
- broad coverage remains unauthorized until source-specific extraction and translation/repost dedup semantics are frozen.

## Tests and checks

- Added `tests/test_source_documentation_gate_v2_followup_05.py` with 3 integrity tests.
- Targeted D-027 tests: 3 passed, 0 failed.
- Full unittest suite: 76 passed, 0 failed.
- `git diff --check`: passes.
- No candidate records or issuer coverage were acquired or inspected before this checkpoint.

## Exact next action

Run a development-only schema/provenance probe for `wikimedia-wikinews-language-edition-federation`.

The probe must:
1. use only provider metadata relevant to the frozen 2018-2020 D-016 calendar;
2. verify current dump paths/checksums and actual candidate-edition availability;
3. verify first-revision UTC clock extraction and historical title semantics;
4. verify stable source/page/revision provenance;
5. inspect only enough provider-native metadata to determine a fail-closed article filtering and translation/repost dedup design;
6. record missing/access/parse states explicitly;
7. not run D-017 issuer matching or calculate issuer/article coverage.

If the schema/provenance probe passes, freeze the parser and dedup rules before any broad 2018-2020 issuer coverage.
