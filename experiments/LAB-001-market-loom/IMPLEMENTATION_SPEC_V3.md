# LAB-001 Protocol v3 — S20 Implementation Specification

## Status

Frozen under D-037 before any Protocol-v3 scientific collection.

Machine-readable companion:
- `experiments/LAB-001-market-loom/implementation_config_v3.json`

Protocol pins:
- `PROTOCOL_V3.md` SHA-256: `d61db1ab901afefe9e41763355cf8629fa69a6d4740a19854cccc97395ee2771`
- `frozen_config_v3.json` SHA-256: `11388074a10bc7c7ef758456a06fed13a9d9b0f5b0a16355eb1d7edb94ac49ac`

These rules clarify deterministic implementation only. They may not change the D-036 scientific contract.

## 1. Local storage layout

All raw/local collection data stays under ignored repository paths.

- Hacker News first-observed store:
  - `data/raw/stream-v3/hn/first_observed.sqlite3`
- GDELT raw cache:
  - reuse `data/cache/candidate_gdelt/`
- Protocol-v3 GDELT sidecars:
  - `data/cache/candidate_gdelt/stream_v3_index/`
- normalized/replay/intermediate data:
  - `data/interim/stream-v3/`
- materialized scientific dataset:
  - `data/processed/stream-v3/`
- local shakedown diagnostics:
  - `artifacts/local/stream-v3/`

No raw HN body/text payload is committed to git.

## 2. Prospective Hacker News baseline

Historical Hacker News replay from current API snapshots is prohibited.

The collector has two explicit phases.

### 2.1 Initialize

`hn-init`:
1. fetches current `/v0/maxitem.json`;
2. writes that value as the prospective cursor;
3. writes an initialization timestamp in UTC;
4. does not fetch any lower item id.

Therefore initialization cannot backfill pre-baseline HN items.

### 2.2 Poll

Every poll:
1. fetch current maxitem;
2. fetch every id in `cursor+1 .. maxitem`;
3. sanitize the first observed payload;
4. insert it with `INSERT OR IGNORE`;
5. advance the cursor only through the highest allocated id attempted;
6. record poll start/end/maxitem/status.

A null item becomes a transient hole and is retried on later polls for 10 minutes from first missing observation.

After 10 minutes:
- the unresolved id remains recorded as an expired hole;
- it is not silently converted to a zero/activity item;
- integrity reporting exposes the count.

The collector refuses a single poll range larger than 5,000 ids. It fails closed rather than skipping ids.

## 3. HN immutable first-observed schema

Persisted detector-eligible columns:

- `item_id`
- `first_observed_at_utc`
- `created_at_utc` for audit only
- `item_type`
- `author_id`
- `title_first_seen`
- `text_first_seen`
- `url_first_seen`
- `parent_id` for audit only
- `dead_first_seen`
- `deleted_first_seen`
- `payload_sha256`

Do not persist these fields into the causal replay table:
- score;
- descendants;
- ranking/list membership;
- later edited text as replacement for the first-observed payload.

Later observations may be logged to a separate audit table but cannot update the first-observed row.

## 4. Text surface and issuer association

For each HN item:
- HTML entities are unescaped;
- HTML tags in `text_first_seen` are removed;
- title and cleaned text are concatenated into one causal surface;
- URL is preserved separately.

Issuer association reuses the D-014/D-016 `safe_surface_hit` guards by passing:
- combined first-observed title/text as the title surface;
- first-observed URL as the URL surface.

No generic raw ticker-only matcher is added.

A source record may map to more than one issuer only when the frozen guarded surfaces independently match more than one issuer.

## 5. Normalized stream record

Every detector/reference input record is represented as:

- `source_class`: `news` or `community`
- `source_record_id`
- `first_observed_at_utc`
- `entity_ticker` internal-only
- `model_entity_id`
- `origin_id`
- `text_surface`
- `url`
- `canonical_content_hash`
- `provenance_id`

Cheap-model materialization removes `entity_ticker`, raw text, URL and provenance.

`model_entity_id = sha256("LAB-001-v3|" + ticker)[:16]`.

## 6. GDELT Protocol-v3 sidecar

The existing v2 sidecar is insufficient for Protocol v3 because downstream reference/semantic paths require causal text/title/url.

For each available GDELT 15-minute ZIP, the v3 sidecar stores:
- source ZIP byte size and SHA-256;
- source stamp;
- for every frozen issuer:
  - source;
  - URL;
  - PAGE_TITLE;
  - deterministic source record id;
  - canonical content hash.

The GDELT ZIP remains authoritative raw evidence.

The v3 sidecar is only deterministic acceleration and may be rebuilt from the pinned ZIP.

## 7. Exact deduplication

`canonical_content_hash = sha256(normalize_headline(text_surface))`.

Within one entity stream:
- identical canonical content keeps the earliest first-observed record for mention/cluster counting;
- later exact copies remain reachable through raw provenance and do not add another content mention;
- raw provenance still contributes to origin breadth, cross-leg presence, active-tick status, and zero/nonzero-bin silence status;
- tie order is `first_observed_at_utc, source_class, origin_id, source_record_id`.

This deliberately separates:
- **content view** — exact-deduped records for mention/growth/news/community content counts and near-duplicate clustering;
- **provenance view** — all causal matched records for unique origins, cross-leg presence, active ticks, and silence bins.

This prevents a verbatim repost from inflating content volume while still preserving the fact that a new independent source/platform observed the story.

Blank normalized text is not deduplicated across unrelated records; its fallback content hash includes `source_class|source_record_id`.

## 8. Near-duplicate clustering

Near-duplicate clusters use the existing deterministic token-trigram/Jaccard mechanism.

Frozen settings:
- lookback: 24 hours;
- threshold: 0.80;
- representative: earliest record in cluster;
- tie: higher Jaccard, then lexicographically lower representative source-record id.

Clustering is causal and per entity.

It is used only to derive duplicate/novelty features and reference packaging. It never selects which ticks or entity-days exist.

## 9. Tick semantics

Cadence is exactly 15 minutes UTC.

A record is assigned to the first 15-minute boundary `>= first_observed_at_utc`.

For an exact boundary timestamp, the record belongs to that boundary.

Every frozen issuer has every tick regardless of activity.

An active tick has at least one causal matched record in the trailing 60 minutes, using the provenance view.

## 10. Feature warm-up

Protocol v3 includes 24-hour novelty and silence features, so deterministic calculation requires 96 prior 15-minute bins.

Implementation therefore uses:
- feature warm-up = 96 bins / 24 hours;
- model-visible history remains exactly 8 ticks;
- warm-up ticks are not scientific evaluation ticks.

The excluded 24-hour shakedown is permitted to seed causal feature state for the first development tick after T0.

No shakedown reference label or model outcome enters the scientific dataset.

## 11. Frozen 12-feature calculation

Order exactly matches `frozen_config_v3.json`.

1. `log_mentions_15m`
2. `log_mentions_60m`
3. `growth_15m`
4. `acceleration_15m`
5. `log_unique_origins_60m`
6. `origin_growth_60m`
7. `log_news_mentions_60m`
8. `log_community_mentions_60m`
9. `cross_leg_count_60m`
10. `duplicate_ratio_60m`
11. `novelty_ratio_60m`
12. `silence_fraction_24h`

Details:
- `previous_45m` means the three immediately preceding 15-minute bins.
- previous non-overlap origin window means bins t-105m through t-60m versus current t-45m through t.
- duplicate ratio uses causal near-duplicate cluster count after exact dedup.
- novelty ratio = fraction of clusters present in current trailing 60m with no occurrence in the preceding part of the trailing 24h.
- silence fraction = count of zero-record bins among the 96 trailing 15-minute bins divided by 96.

At the first shakedown tick, missing pre-shakedown history is represented as empty only for shakedown diagnostics. Scientific ticks begin only after a full 24-hour causal warm-up exists.

## 12. Scaling

Scaler fitting is not authorized in S20.

The future S30/S40 implementation must fit median/MAD from development only exactly as Protocol v3 specifies.

S20 may materialize raw unscaled feature ticks and validate their schema/causality.

## 13. Blind reference firewall

Reference review units are calendar-derived, never detector-derived.

Storage layout:
- `data/processed/stream-v3/reference/development/`
- `data/processed/stream-v3/reference/tuning/`
- `data/processed/stream-v3/reference/holdout/`

A reference bundle contains raw causal stream evidence only. It cannot contain keys/payloads named:
- detector;
- score;
- route;
- watch;
- code;
- fly;
- SEC anchor;
- market price;
- market return.

Training/tuning loaders must raise on any attempt to open holdout reference labels.

S20 implements the firewall and validators but does not create final reference judgments.

## 14. Collection ledger

Collector status is recorded independently of content.

HN poll ledger records:
- poll start/end UTC;
- prior cursor;
- observed maxitem;
- ids attempted;
- new rows inserted;
- unresolved holes;
- status/error.

GDELT ledger records:
- expected 15-minute stamp;
- first fetch attempt UTC;
- availability status;
- ZIP hash/bytes when available.

Missing source is never treated as zero activity.

## 15. Shakedown gate

The 24-hour shakedown begins only after:
- D-037 implementation checkpoint is committed;
- unit/integrity tests pass;
- HN prospective cursor initialization succeeds.

The shakedown is excluded from scientific splits.

Pass requires:
- HN poll ledger has no gap >60 consecutive minutes;
- no expired HN hole remains unresolved;
- all HN first-observed rows pass immutability/schema checks;
- GDELT missing-bin fraction <=1%;
- normalized entity tick grid is complete/monotonic;
- no prohibited HN fields exist in causal replay;
- no training/tuning/benchmark command exists in the S20 CLI.

Only after a passing shakedown may `collection_epoch_v3.json` be written.

## 16. collection_epoch_v3.json

The epoch manifest is written once after shakedown success.

It pins:
- Protocol-v3 hash;
- implementation-config hash;
- shakedown start/end;
- T0 = next 00:00 UTC after the passing shakedown checkpoint;
- development/tuning/holdout exact UTC boundaries;
- ten-issuer universe;
- collector-store identifiers/hashes needed for replay continuity.

No date replacement or extension rule exists.

## 17. S20 CLI

Entry point:
`python -m labflybain.poc_cli_v3`

Allowed commands:
- `status`
- `probe-hn`
- `hn-init`
- `hn-poll-once`
- `collect-loop` — foreground collector loop for bounded shakedown/collection operation; no background daemon semantics
- `fetch-gdelt-window`
- `build-raw-features`
- `build-reference-bundles`
- `check-integrity`
- `check-shakedown`
- `freeze-epoch`

There is intentionally no training, tuning, threshold-selection, model-benchmark, or holdout-performance command.

## 18. Evidence boundary

S20 outputs are data/acquisition/integrity evidence only.

They do not authorize:
- Code fitting;
- Fly tuning;
- LLM benchmark execution;
- holdout performance inspection;
- Recall/Cost/Time/Quality verdicts;
- FlyBrain success/failure claims.
