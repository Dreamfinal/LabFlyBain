# 2026-10-01 — S20 FNSPID validation and redesign trigger

## Intent

Execute the S20 exact next action from the locked LAB-001 v1.0 protocol: acquire the pinned FNSPID artifact, verify provenance/hash, normalize only permitted news metadata, inspect the real timestamp/schema properties, and proceed toward S30 only if the frozen 5-minute causal stream is supportable.

No model training, tuning, benchmark execution, holdout-performance inspection, or Cost–Time–Quality claim was performed.

## Repository starting point

- State at session start: `S20 — EXPERIMENT_LOCKED`.
- Local `main` matched `origin/main`.
- Starting commit: `bfd7e482eec5ea43fbd029f7feb63f2787d28d08` — `lock LAB-001 experimental protocol`.
- Working tree was clean before S20 harness implementation.

## FNSPID acquisition evidence

Frozen source:

- Dataset: FNSPID
- Hugging Face file commit: `fcd1056`
- Source path: `Stock_news/nasdaq_exteral_data.csv`
- Local ignored path: `data/raw/fnspid/nasdaq_exteral_data.csv`
- Byte size: `23,232,979,597`
- Expected SHA-256: `1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da`
- Measured SHA-256: `1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da`
- Hash verification: PASS

Committed provenance evidence is in:

- `experiments/LAB-001-market-loom/manifests/fnspid-source.json`

The raw artifact remains gitignored and must not be committed.

## Normalization evidence

The stdlib-only streaming normalizer scanned the full pinned CSV and retained only the frozen warmup-through-holdout window.

Measured ingestion facts:

- Source rows scanned: `15,549,299`
- Rows retained: `3,081,255`
- Rows with unparseable timestamp: `0`
- Rows dropped for missing ticker/title key: `105,343`
- Development-period tickers observed: `7,263`
- Development tickers with at least 500 retained articles: `889`
- Rows outside the frozen normalized time window: `0`

Normalized local ignored database:

- `data/interim/fnspid-news.sqlite3`
- Size after ingestion: approximately 1.18 GB
- Columns only:
  - `source_row`
  - `headline_id`
  - `ts_utc`
  - `ticker`
  - `title`
  - `url`
  - `publisher`
- Article body is not copied into the normalized store.

Committed ingestion/data-quality evidence:

- `experiments/LAB-001-market-loom/manifests/fnspid-ingestion.json`
- `experiments/LAB-001-market-loom/manifests/fnspid-data-quality.json`

## Data-quality finding that invalidates the v1.0 5-minute stream

The normalized timestamps preserve the source timestamp value; timestamp parsing reported zero failures.

### Frozen-split observations

| Split | Rows | Exact 00:00:00 rows | Blank publisher rows | Distinct HH:MM:SS values |
|---|---:|---:|---:|---:|
| development 2018-2020 | 1,646,893 | 1,606,781 | 446,857 | 17,051 |
| tuning 2021 | 181,623 | 181,623 | 181,623 | 1 |
| holdout 2022-2023 | 1,234,471 | 1,207,848 | 1,234,471 | 80 |

### Year-level observations

| Year | Rows | Exact 00:00:00 rows | Blank publisher rows | Distinct HH:MM:SS values |
|---|---:|---:|---:|---:|
| 2018 | 654,639 | 649,244 | 175,114 | 2,913 |
| 2019 | 640,422 | 634,097 | 121,468 | 4,406 |
| 2020 | 351,832 | 323,440 | 150,275 | 11,967 |
| 2021 | 181,623 | 181,623 | 181,623 | 1 |
| 2022 | 280,354 | 280,354 | 280,354 | 1 |
| 2023 | 954,117 | 927,494 | 954,117 | 80 |

These are acquisition/schema facts, not detector-performance results.

## Interpretation

LAB-001 v1.0 requires:

- fixed 5-minute bins;
- causal publication-time ordering;
- 5/15/60-minute activity features;
- source-spread features from `unique_publishers_15m` and `publisher_entropy_60m`;
- a source-expansion arm in both the Code-CUSUM and Fly-Bio definitions.

The real pinned artifact does not instrument those quantities consistently across the frozen chronological splits:

1. tuning year 2021 has only one time of day, exactly midnight;
2. 2022 also has only one time of day, exactly midnight;
3. most development and holdout rows are also midnight-stamped;
4. publisher is absent from every retained 2021-2023 row.

Therefore treating these rows as genuine five-minute publication timestamps would manufacture temporal precision that the source does not contain, and treating missing publisher as source breadth would manufacture source information.

This matches `PROTOCOL.md` section 15.5 exactly:

> Return to S10/S20 rather than continuing if the FNSPID timestamps/provenance cannot support the frozen 5-minute causal stream.

The trigger is a data/instrumentation defect discovered before benchmark work, not an unfavorable benchmark result.

## State action

Decision D-012 records the protocol-reset decision.

LAB-001 must return from:

`S20 — EXPERIMENT_LOCKED`

to:

`S10 — LAB_READY`

with v1.0 preserved for audit but marked invalid for benchmark execution.

Do not proceed to S30 under v1.0.

## S20 harness work preserved for reuse

The session implemented and tested reusable acquisition/normalization components:

- resumable FNSPID download + SHA-256 verification;
- large/multiline CSV streaming normalization;
- source/ingestion/data-quality manifests;
- SEC client with fair-access throttling and declared-contact requirement;
- SEC 8-K parsing/acceptance-time verification scaffolding;
- deterministic ticker/CIK and operating-entity filtering scaffolding;
- six-hour anchored event merging;
- frozen 12-feature schema implementation;
- causal feature-stream implementation;
- split helpers and integrity tests.

These are implementation assets, not evidence that protocol v1.0 is viable.

## Secondary operational blocker

Automated SEC acquisition was not continued after the FNSPID redesign trigger.

Separately, the local environment has no compliant `SEC_USER_AGENT` containing a real contact email. The harness intentionally refuses to invent one. If SEC remains part of the redesigned protocol, a real declared contact must be configured before acquisition.

## Exact next action

At S10, redesign the LAB-001 data/provenance plan before any further benchmark construction:

1. identify a news source (or defensible source subset) with real intraday publication timestamps and publisher/source identity across all proposed development/tuning/holdout periods;
2. probe a small sample first and publish a time-resolution/source-completeness audit before pinning the full source;
3. decide whether the 5-minute cadence, publisher features, chronological periods, and source definition remain viable;
4. treat any dataset/split/feature/cadence change as material and issue a new protocol version;
5. re-lock to S20 only after the replacement instrumentation is empirically shown to support the frozen-style causal stream.

No benchmark may begin until that redesign is documented and locked.


## Checkpoint repair

A follow-on session applied the handoff rule that repository evidence overrides stale chat expectations.

- `current_state.md` was corrected from stale S20 metadata to `S10 — LAB_READY` with `status: redesign_required`.
- `ROADMAP.md` and the experiment README were aligned to D-012.
- Local `HEAD` and fetched `origin/main` were both `bfd7e482eec5ea43fbd029f7feb63f2787d28d08` before this checkpoint.
- GitHub also reported `bfd7e48` as the latest remote commit before this checkpoint.
- The S20 integrity suite was rerun after discovery: 29 tests passed, 0 failed.
- No benchmark/model training/tuning/holdout-performance inspection was performed.

The exact next action remains the S10 data-instrumentation redesign described above.
