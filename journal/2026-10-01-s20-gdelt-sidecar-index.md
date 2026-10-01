# 2026-10-01 - S20 GDELT sidecar index optimization

## Intent

Remove a runtime bottleneck discovered during resumable episode construction without changing the frozen Protocol v2/D-031/D-033 scientific contract.

## Observed bottleneck

The interrupted GDELT build had already cached:

- 4,660 GKG ZIP files;
- approximately 49,011.8 MB total;
- approximately 10.52 MB per file on average.

The planner was repeatedly opening and parsing the same large ZIP for different ticker/candidate checks. That repeated parsing dominated runtime and made shards appear stalled.

## Optimization

D-034 adds an ignored local sidecar index under:

- `data/cache/candidate_gdelt/poc_v2_index/`

For each cached 15-minute GKG ZIP, the sidecar stores:

- source ZIP byte size;
- source ZIP SHA-256;
- frozen D-014 surface-matched POC records for all ten frozen issuers.

The source ZIP remains the authoritative raw cache. The sidecar is only a deterministic local acceleration artifact.

Subsequent episode checks read the tiny sidecar instead of reparsing the same ZIP.

## Progress visibility

Episode planning now reports progress for:

- target scan start;
- negative candidate scan;
- per split × issuer completion.

This is operational visibility only.

## Scientific invariants unchanged

No change to:

- GDELT observation timestamps;
- D-014 surface matcher;
- ten-issuer universe;
- exact record identity/dedup semantics;
- missing-bin fail-closed behavior;
- observability rule;
- positive hash order;
- weekly negative schedule;
- 24-hour target distance;
- active-news requirement;
- pair cap;
- holdout sufficiency;
- feature schema;
- train/tune/benchmark boundaries.

## Diagnostic shard

A GOOG-development offline/no-fetch diagnostic demonstrated:

- progress output is visible;
- at least one deterministic pair can be admitted from existing cache;
- some candidate windows still contain uncached bins.

That diagnostic shard is not committed as an authoritative final shard because it was run with fetch disabled and includes missing-source statuses.

## Tests

- Targeted POC/episode tests pass after transport/index changes.
- Full unittest suite: 121 passed, 0 failed.
- `git diff --check`: passes.

## Exact next action

Remain in S20.

1. Keep the pinned SEC manifests.
2. Resume episode construction using deterministic split × issuer shards.
3. Reuse GDELT cache and sidecar indexes.
4. Download only missing bins required by active shards.
5. Checkpoint each completed valid shard.
6. Do not train/tune/benchmark.
