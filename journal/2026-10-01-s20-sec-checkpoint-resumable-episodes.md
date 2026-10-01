# 2026-10-01 - S20 SEC checkpoint and resumable episode build

## Intent

Recover cleanly from an overlong monolithic `build-all` run without changing the frozen POC science.

## What completed successfully

The owner supplied a truthful SEC contact identity for the request header.

Live SEC acquisition was rerun from a clean SEC-v2 raw directory.

Generated:

- `experiments/LAB-001-market-loom/manifests/poc-v2-sec-sources.json`
- `experiments/LAB-001-market-loom/manifests/poc-v2-sec-targets.json`

The contact email is **not** persisted in repository config or manifests.

Target-candidate counts:

- development: 84
- tuning: 113
- holdout: 105
- total: 302

The manifest preserves the frozen 9 domestic 8-K issuers plus the BABA 6-K exception.

## What did not complete

The first monolithic GDELT episode-construction run required thousands of 15-minute GKG files and exceeded a practical single-session/tool execution window.

At interruption:

- SEC stage was complete.
- GDELT cache had grown to more than four thousand files.
- no final `poc-v2-episode-plan.json` had been written;
- no selected-positive SEC verification manifest existed;
- no real episode feature dataset existed;
- no model training/tuning/benchmark was run.

Therefore no partial pair result from the interrupted monolithic run is authoritative.

## Resume fix

The scientific contract is unchanged.

Implementation-only changes:

1. Missing GDELT bins may be downloaded concurrently with a bounded default of 4 workers.
2. Returned manifest/tick order remains deterministic.
3. `build_episode_plan_v2` now supports split/ticker filters without changing default full-plan behavior.
4. `build-episodes` writes one shard per split × issuer under:
   - `experiments/LAB-001-market-loom/manifests/poc-v2-episode-shards/`
5. Each shard is pinned to:
   - frozen config SHA-256;
   - SEC target-manifest SHA-256.
6. A valid existing shard is reused on retry.
7. The final episode plan is merged only after all required shards are available.

No change to:

- source;
- universe;
- clock;
- D-014 investment-news matcher;
- exact dedup;
- missing-bin semantics;
- observability rule;
- positive hash order;
- weekly negative schedule;
- negative eligibility;
- pair cap;
- holdout sufficiency rule.

## Tests

- Full unittest suite: 121 passed, 0 failed.
- `git diff --check`: passes.

## Exact next action

Remain in S20.

1. Do not reacquire SEC unless its pinned target/source manifests are invalidated.
2. Run resumable episode construction with `--fetch-missing`.
3. Let each split × issuer shard checkpoint independently.
4. If the process/session is interrupted, rerun the same command; completed valid shards must be reused.
5. After all shards merge into `poc-v2-episode-plan.json`, inspect only pair counts and holdout sufficiency.
6. Then run selected SEC acceptance verification, feature materialization, and dataset integrity.
7. Do not train/tune/benchmark in S20.
