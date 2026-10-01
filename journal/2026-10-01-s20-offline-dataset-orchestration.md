# 2026-10-01 - S20 offline dataset orchestration complete

## Intent

Continue S20 without inventing the SEC contact identity and complete every dataset-construction step that can be implemented/tested offline before live SEC acquisition.

## New orchestration

Added:

- `src/labflybain/poc_pipeline_v2.py`
- `src/labflybain/poc_cli_v2.py`

The pipeline now supports:

1. frozen ten-issuer SEC target acquisition;
2. item-filtered 8-K targets for domestic issuers;
3. BABA 6-K target acquisition;
4. deterministic source-observability classification;
5. D-031 positive/negative episode pairing;
6. selected-positive complete-submission header verification;
7. six-feature episode materialization;
8. development-only robust scaler fit;
9. episode-plan integrity validation;
10. feature-file/hash/timestamp/entity/scaler integrity validation.

## CLI

Run with the repo `src` on `PYTHONPATH`:

`python -m labflybain.poc_cli_v2 status`

Commands:

- `status`
- `acquire-sec`
- `build-episodes --fetch-missing`
- `verify-selected-sec`
- `build-features`
- `check-dataset`
- `build-all`

There are deliberately no training or benchmark commands in this S20 CLI.

### One-command continuation

After a real SEC contact identity is supplied:

1. set `SEC_USER_AGENT` to an identifying string containing the real email;
2. run `python -m labflybain.poc_cli_v2 build-all`.

`build-all` executes only:

SEC candidate acquisition → GDELT episode construction → selected SEC acceptance verification → feature materialization → dataset integrity checks.

It does not train/tune/benchmark.

## Fail-closed behavior

The orchestration blocks if:

- `SEC_USER_AGENT` lacks a real email;
- required SEC target artifacts do not exist;
- required GDELT source bins are unavailable;
- selected SEC complete-submission acceptance verification does not cover every admitted pair;
- feature files do not exactly cover positive/negative for every pair;
- feature hashes, columns, entity IDs, tick order, row counts, or numeric values fail integrity checks;
- scaler metadata is not development-only.

## Offline verification

Verified without SEC network access:

- CLI status reports SEC blocker and no benchmark command.
- `acquire-sec` fails before network access when `SEC_USER_AGENT` is empty.
- Synthetic SEC acquisition builds all ten frozen issuer target candidates.
- Synthetic BABA target form is 6-K; domestic target form is 8-K.
- Synthetic source-observable event pairs deterministically.
- Missing source files fail closed.
- Selected-positive SEC header verification path writes pinned manifests.
- Feature materialization fits scaler from development only.
- Dataset integrity validators accept a correct synthetic dataset.

## Evidence boundary

No:
- live SEC request;
- model training;
- model tuning;
- threshold selection;
- benchmark;
- holdout model-performance inspection;
- Recall / NTAR result;
- final cost / latency / quality result.

## Tests and checks

- Full suite: 118 passed, 0 failed.
- `git diff --check`: passes.

## Durable decision

Record D-032.

The remaining live-data blocker is no longer missing code. It is only the real SEC requester/contact identity.

## Exact next action

Remain in S20.

When the owner supplies a real contact email:

1. set `SEC_USER_AGENT` to a truthful requester string containing that email;
2. run `python -m labflybain.poc_cli_v2 build-all`;
3. inspect only dataset/integrity outputs;
4. if dataset integrity passes and the frozen holdout sufficiency gate passes, evaluate transition to S30;
5. if the holdout sufficiency gate fails, follow Protocol v2 and return to S10 as inconclusive without a FlyBrain verdict;
6. do not train/tune/benchmark in S20.
