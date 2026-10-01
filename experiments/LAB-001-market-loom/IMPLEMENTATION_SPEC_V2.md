# LAB-001 Protocol v2 — S20 Implementation Clarifications

## Status

Frozen under D-031 before SEC episode acquisition or episode selection.

Machine-readable companion:
- `experiments/LAB-001-market-loom/implementation_config_v2.json`

These are deterministic implementation clarifications for the already locked Protocol v2. They do not change the POC source, issuer set, target forms, feature schema, splits, metrics, or continuation criteria.

## 1. Feature warm-up

The frozen `source_growth_60m` feature compares:
- the current 60-minute source window; against
- the immediately preceding non-overlapping 60-minute source window.

Therefore each episode acquisition includes exactly eight 15-minute source bins before the first emitted episode tick.

This 120-minute warm-up:
- is used only for causal feature calculation;
- is not an evaluated episode tick;
- is not emitted as extra model history before the episode.

## 2. Exact duplicate identity

For the POC GDELT stream:

`record_id = sha256(source | url | PAGE_TITLE)`

The GDELT observation stamp is intentionally not part of this exact-record identity.

If the same source/url/title is observed in multiple GDELT files, it contributes one exact POC record at its earliest observed timestamp.

This is exact dedup only. Semantic near-duplicate perfection remains outside the POC hard gates.

## 3. Missing source bins

Every source bin required to construct an admitted episode must be available.

A missing/unavailable required GDELT file is:
- not zero activity;
- not shifted to a neighboring bin;
- recorded as `episode_source_missing`.

An episode with missing required bins is not admitted to the benchmark manifest.

## 4. Positive-pair admission

For each issuer and split:

1. construct official target candidates;
2. classify source-unobservable targets separately;
3. sort observable target candidates by SHA-256 of `split|CIK|accession`;
4. walk them in that order;
5. attempt deterministic negative matching;
6. admit the positive only when a valid negative is found;
7. continue until five positive-negative pairs are admitted or observable candidates are exhausted.

An observable positive without a valid negative is recorded as:
- `negative_unavailable`.

The holdout sufficiency gate counts admitted positive-negative pairs.

## 5. Negative candidate schedule

For a positive target at `t0`:

Base anchor:
- floor `t0` to the 15-minute UTC boundary.

Generate candidate anchors at:
- minus 1 through 26 weeks;
- plus 1 through 26 weeks.

Weekly offsets preserve weekday and approximate UTC time-of-day without scanning an entire year.

Keep only candidates whose full required source window — including the 120-minute feature warm-up and the emitted episode window — stays within the same split.

Order candidates by:
- SHA-256 of `issuer_CIK|negative_anchor_utc`.

Evaluate candidates in hash order.

The first candidate satisfying every eligibility condition is selected.

## 6. Negative eligibility

A negative candidate must:

1. be at least 24 hours from every official target candidate for the issuer;
2. have every required GDELT source bin available, including feature warm-up;
3. contain at least one included D-014 surface-matched investment-news row in the emitted `[-120,+90]` episode window.

If none of the frozen weekly candidates qualifies:
- no replacement rule is invented;
- the positive remains logged but is not admitted to the paired benchmark manifest.

## 7. Observable target presence

The observable-target test remains Protocol v2:

- at least one included D-014 surface-matched GDELT row in `[t0-60m, t0+120m]`.

No model output, market return, or benchmark result may influence this classification.

## 8. Holdout firewall

These rules are frozen before SEC episode acquisition.

The same implementation runs unchanged for:
- development;
- tuning;
- holdout construction.

Final holdout outcomes remain unavailable to model tuning and benchmark analysis until the state machine authorizes them.

## 9. S20 dataset-construction CLI

The frozen S20 orchestration entry point is:

`python -m labflybain.poc_cli_v2`

Run with the repository `src` directory on `PYTHONPATH`.

Supported commands:
- `status` — inspect prerequisite/artifact state without network access;
- `acquire-sec` — acquire/hash frozen SEC submission histories and target candidates; requires a truthful `SEC_USER_AGENT` containing a real contact email;
- `build-episodes --fetch-missing` — construct deterministic observable positive / matched-negative episode plan and acquire missing GDELT bins;
- `verify-selected-sec` — retrieve selected positive complete submissions and cross-check `ACCEPTANCE-DATETIME`;
- `build-features` — materialize scaled six-feature episode files using a development-only scaler;
- `check-dataset` — validate episode plan, hashes, file coverage, columns, tick order, entity identity, numeric finiteness, and scaler metadata;
- `build-all` — run the preceding dataset-construction/integrity stages in order.

There is intentionally no training, tuning, or benchmark command in this S20 CLI.

After the owner provides a real SEC contact identity, the intended continuation is:

1. set `SEC_USER_AGENT` to a truthful identifying string containing the real email;
2. run `python -m labflybain.poc_cli_v2 build-all`;
3. inspect dataset/integrity outputs only;
4. do not train/tune/benchmark until the state machine authorizes later states.
