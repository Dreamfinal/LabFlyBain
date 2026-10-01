# 2026-10-01 - S10 Wikinews federation schema/provenance probe

## Intent

Execute the exact next action under D-027 without running issuer matching or broad coverage.

Candidate:
- `wikimedia-wikinews-language-edition-federation`

Controlling contract:
- `experiments/LAB-001-market-loom/source_screen_plan_v2.json`

Authorization boundary:
- `experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-05.json`

## Evidence boundary

This work block is a development-only schema/provenance probe.

Allowed:
- provider dump paths and integrity metadata;
- actual provider schema rows;
- first-revision clock semantics;
- historical title/page/revision provenance;
- article-filtering feasibility;
- provider-native metadata needed to decide whether a fail-closed translation/repost rule can be frozen.

Not run:
- D-017 issuer matching;
- issuer/article coverage counts;
- qualified issuer counts;
- 2021-2023 source-selection evidence;
- SEC target outcomes;
- model/benchmark work;
- Recall / NTAR / benchmark latency / cost / quality.

No paid access, trial, credit, or evaluation entitlement was used.

Machine-readable result:
- `experiments/LAB-001-market-loom/manifests/wikinews-federation-schema-provenance-probe.json`

## Dump availability

Provider snapshot probed:
- Wikimedia MediaWiki History `2026-08`

Candidate editions:
- ar, bs, ca, cs, de, en, es, fa, fi, fr, he, hu, it, ja, nl, no, pl, pt, ro, ru, sq, sr, th, tr, uk, zh

Result:
- all 26 candidate edition directories are path-accessible with an explicit User-Agent;
- English Wikinews exposes year partitions including 2018, 2019, and 2020;
- the other 25 candidate editions expose an all-time file covering development history.

Initial urllib requests without an explicit User-Agent returned HTTP 403. Repeating the read-only request with `LabFlyBain/0.1 schema-provenance-probe` succeeded. Record this as a client access requirement, not a missing archive.

Official documentation:
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps
- https://dumps.wikimedia.org/other/mediawiki_history/2026-08/

## Integrity / hashes

The MediaWiki History snapshot index exposes file size, ETag, and Last-Modified but does not publish a SHA/MD5 checksum manifest alongside these history files.

Two actual provider files were acquired into ignored local cache for the authorized schema probe and hashed locally:

- `2026-08.enwikinews.2018.tsv.bz2`
  - bytes: 6,648,015
  - SHA-256: `b5c5606b10d45d56701a6f811d6769c5e4c54ee999f1b283785b1f29ed5dbaaf`
- `2026-08.thwikinews.all-time.tsv.bz2`
  - bytes: 334,735
  - SHA-256: `08c1da9e1471226713491b170c539ab980de409dd8a154fa2fa57f2f10f712f8`

These cached source files remain ignored and are not committed.

## Actual schema and clock result

Both acquired files parse as 78-field TSV rows in the current 2026-08 schema.

Required fields are present in actual rows:
- `wiki_db`;
- `event_entity`;
- `event_type`;
- `event_timestamp`;
- `page_id`;
- `page_title_historical`;
- `page_namespace_historical`;
- `page_creation_timestamp`;
- `page_first_edit_timestamp`;
- `page_revision_count`;
- `revision_id`;
- `revision_parent_id`;
- `revision_is_from_before_page_creation`.

In inspected English 2018 first-revision samples:
- `event_entity == revision`;
- `event_type == create`;
- `page_revision_count == 1`;
- `event_timestamp == page_first_edit_timestamp`;
- `revision_parent_id == 0`;
- `revision_is_from_before_page_creation == false`.

Therefore the candidate first-observed/platform-availability clock is workable for fail-closed first revisions:
- candidate `available_at_utc = event_timestamp`.

Historical title and stable provider provenance also work:
- `wiki_db + page_id` identifies the provider page;
- `revision_id` identifies the revision;
- `page_title_historical` preserves the title at event time.

Official schema documentation:
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps
- https://www.mediawiki.org/wiki/Manual:Timestamp

## Article-filtering observation

The probe found an important filtering issue.

Current English Wikinews siteinfo marks namespace 0 as content and namespace 102 as `Comments`.

However, actual MediaWiki History rows in the 2026-08 English sample report `page_namespace_is_content_historical == false` even for inspected namespace-0 first revisions.

Therefore:
- do not use `page_namespace_is_content_historical` as the sole article filter;
- if this candidate otherwise survived, use explicit historical namespace ID and fail-closed deletion/redirect guards.

Actual namespace-0 first revisions also contain later-deleted spam/non-news pages. A conservative candidate filter would therefore require at least:

1. `event_entity == revision`;
2. `event_type == create`;
3. `page_revision_count == 1`;
4. `page_namespace_historical == 0`;
5. `event_timestamp == page_first_edit_timestamp`;
6. `revision_parent_id in {0, empty}`;
7. `revision_is_from_before_page_creation == false`;
8. `page_is_deleted == false`;
9. `page_is_redirect == false`.

This filter is not frozen because the architecture fails the cross-edition dedup gate below.

Provider namespace metadata:
- https://dumps.wikimedia.org/enwikinews/latest/

## Translation / repost dedup probe

This is the decisive failure.

The current English Wikinews `langlinks` SQL dump was inspected as provider-native metadata.

Observed table schema:
- `ll_from`;
- `ll_lang`;
- `ll_title`.

There is no timestamp, start/end validity interval, revision id, or other effective-period field.

MediaWiki documentation describes `langlinks` as the table that tracks current interlanguage links for page display. The MediaWiki History 78-field schema does not contain historical langlink relations.

Documentation:
- https://www.mediawiki.org/wiki/Manual:Langlinks_table
- https://www.mediawiki.org/wiki/Interlanguage_links
- https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Edits/MediaWiki_history_dumps

Consequence:

A present-day langlink can identify some related cross-language pages, but **absence of a present-day langlink cannot prove that two pages in 2018-2020 were independent stories rather than translations/reposts at the historical time**.

Revision comments or import markers are not a complete translation relation.

Therefore no deterministic fail-closed rule can be frozen that simultaneously:
- prevents translations/reposts from manufacturing source diversity; and
- treats otherwise-unlinked language editions as independent D-016 source identities.

The architecture has only 26 candidate edition identities against the D-016 floor of 24 distinct sources. Source-independence ambiguity is therefore material, not incidental.

## Result

**FAIL schema/provenance probe.**

What passed:
- public $0 access;
- development-history paths for all 26 candidate editions;
- actual 78-field schema;
- provider-recorded first-revision clock;
- historical page title;
- stable wiki/page/revision provenance.

What failed:
- historical cross-edition translation/repost provenance sufficient to freeze a fail-closed dedup/source-identity rule before broad coverage.

Therefore:
- do not freeze the Wikinews parser/dedup architecture;
- do not run D-017 issuer matching;
- do not calculate issuer or article coverage;
- do not run broad 2018-2020 feasibility;
- do not pin the source;
- protocol v1.1 and S20 remain unauthorized.

## Durable decision

Record D-028:

The D-027 Wikimedia Wikinews language-edition federation fails its authorized schema/provenance probe because provider-native metadata does not provide effective-dated historical cross-edition relations sufficient to prevent translation/repost double-counting while treating editions as independent source identities.

Remain in S10 / `redesign_required`.

## Exact next action

Return to same-contract documentation-level discovery under D-021.

Only genuinely new candidates absent from D-022 through D-028 may be screened.

Prioritize architectures that provide all of the following directly in provider metadata:
1. reproducible $0 2018-2020 history;
2. explicit commercial automated-use permission;
3. exact publication or first-observed timestamps;
4. stable original source identity;
5. title/headline and stable item identity;
6. scalable issuer association under unchanged D-017 or a documented source-native identifier;
7. provider-native duplicate/translation/repost identity with historical/effective semantics sufficient to freeze dedup before coverage.

Reject on the first hard-gate failure. Broad coverage, protocol v1.1, S20, benchmark/training/tuning, Recall/NTAR, and benchmark latency/cost/quality remain prohibited.
