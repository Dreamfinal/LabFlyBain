# 2026-10-02 — S20 Protocol v3 implementation freeze

## Intent

Implement the D-036 stream-first Protocol v3 collection/replay harness without starting scientific collection, then freeze the deterministic S20 implementation contract before any HN cursor/T0 exists.

## Implementation contract

Created:
- `experiments/LAB-001-market-loom/IMPLEMENTATION_SPEC_V3.md`
- `experiments/LAB-001-market-loom/implementation_config_v3.json`

Pins:
- `PROTOCOL_V3.md` SHA-256 `d61db1ab901afefe9e41763355cf8629fa69a6d4740a19854cccc97395ee2771`
- `frozen_config_v3.json` SHA-256 `11388074a10bc7c7ef758456a06fed13a9d9b0f5b0a16355eb1d7edb94ac49ac`
- `IMPLEMENTATION_SPEC_V3.md` SHA-256 `71cd135925e79500bd3d2cc575f3dadbba2b9aa7baddd16d8f121facb8aad437`
- `implementation_config_v3.json` SHA-256 `c869a6ef1943e227d9619f5f9794f5d7db888cbba79bcd80ad2f89a8301640f7`

Recorded D-037.

## New code

Added:
- `src/labflybain/stream_v3.py`
- `src/labflybain/hn_v3.py`
- `src/labflybain/reference_v3.py`
- `src/labflybain/poc_pipeline_v3.py`
- `src/labflybain/poc_cli_v3.py`

Updated:
- `src/labflybain/config.py`

### Stream/feature layer

`stream_v3.py` implements:
- the frozen ten-issuer Protocol-v3 universe;
- pseudonymous cheap-model entity ids;
- HN first-observed text normalization;
- reuse of D-014 guarded issuer association;
- normalized multi-leg stream records;
- canonical exact-content hashes;
- causal 24-hour trigram/Jaccard clustering;
- complete 15-minute tick construction;
- the frozen 12 raw/unscaled features;
- Protocol-v3 GDELT sidecars retaining title/url/source/provenance needed by later reference/semantic paths.

A bug was caught before checkpointing: deduplication at the loader boundary erased source/platform provenance. The implementation was corrected so loaders keep raw matched records. Exact dedup now happens only in the content view inside feature calculation.

Frozen dual-view behavior:
- content view: exact-deduped content for mention/growth/news/community counts and near-duplicate clustering;
- provenance view: every causal matched record for origin breadth, cross-leg presence, active status, and silence bins.

### Hacker News layer

`hn_v3.py` implements:
- official Firebase v0 client;
- prospective cursor initialization at current maxitem with zero backfill;
- immutable first-observed SQLite rows;
- score/descendants/rank exclusion from the causal schema;
- every-new-id range polling;
- 5,000-id fail-closed gap protection;
- 10-minute transient null-hole retry/expiry;
- poll ledger;
- payload hash validation;
- cursor regression fail-closed behavior.

No official Protocol-v3 HN store/cursor was initialized in this work block.

### Blind reference firewall

`reference_v3.py` implements:
- fixed calendar-derived entity-day units;
- raw causal evidence bundles only;
- prohibited detector/route/SEC/market key validation;
- explicit holdout-label loader block for development/tuning stages.

It does not create final judgments in S20.

### Pipeline/CLI

`poc_pipeline_v3.py` implements:
- HN + GDELT stream loading;
- raw feature materialization;
- feature-manifest validation;
- reference-bundle materialization;
- protocol-pin integrity checks;
- 24-hour shakedown gate calculation;
- write-once collection epoch construction after a passing shakedown.

`poc_cli_v3.py` exposes:
- status
- probe-hn
- hn-init
- hn-poll-once
- collect-loop
- fetch-gdelt-window
- build-raw-features
- build-reference-bundles
- check-integrity
- check-shakedown
- freeze-epoch

There is no train/tune/threshold-selection/benchmark/holdout-performance command.

## Warm-up clarification

Protocol v3 has 24-hour novelty and silence features.

D-037 freezes:
- 96 prior 15-minute bins for causal feature warm-up;
- model-visible history remains eight ticks;
- shakedown data may seed the first scientific feature state;
- shakedown ticks remain excluded from scientific evaluation.

## Live non-scientific smoke evidence

### HN

Ran:
`python -m labflybain.poc_cli_v3 probe-hn --timeout 15`

Observed:
- maxitem: 49,926,343 at the smoke time;
- item status: available;
- payload was not persisted;
- sanitized output contained only the frozen first-observed causal keys;
- prohibited score/descendant/rank fields were not persisted.

This did not initialize the official HN cursor.

### GDELT

Used one already cached GDELT bin:
- stamp: `20200429171500`
- no new GDELT network acquisition was required.

The Protocol-v3 sidecar path successfully read/built from the cached ZIP:
- ticks: 1
- available bins: 1
- missing bins: 0
- matched normalized records reported: 33 in that smoke before the later raw-provenance loader correction.

The sidecar/cache is ignored local acceleration evidence, not scientific result data.

## Verification

Added:
- `tests/test_stream_v3.py`
- `tests/test_hn_v3.py`
- `tests/test_implementation_v3.py`

Verified after all implementation changes:
- Python compile checks pass;
- full unittest suite: 150 passed, 0 failed;
- `poc_cli_v3 check-integrity`: valid;
- Protocol/config hashes match D-037 pins;
- HN scientific store status: not initialized;
- `git diff --check`: passes before checkpoint.

## Evidence boundary

Not run:
- HN scientific cursor initialization;
- 24-hour shakedown;
- collection epoch freeze;
- scientific 28-day collection;
- scaler fitting;
- Code training/tuning;
- Fly tuning;
- LLM benchmark;
- holdout performance inspection;
- final Cost-Time-Quality analysis.

No FlyBrain performance evidence was created.

## Exact next action

Remain in S20.

1. Commit/push the D-037 implementation checkpoint.
2. Only after that commit, initialize the official HN prospective cursor.
3. Run the foreground collector continuously for the excluded 24-hour shakedown, keeping HN poll gaps <=60 minutes and refreshing GDELT.
4. After 24 hours, fill/check GDELT missing bins and run `check-shakedown`.
5. If and only if the shakedown passes, freeze `collection_epoch_v3.json`; T0 is the next 00:00 UTC after the passing checkpoint.
6. Keep collection continuous from the passing shakedown through T0 so the first scientific tick retains full causal warm-up.
7. Do not train/tune/benchmark in S20.
