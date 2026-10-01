# 2026-10-02 — S10 Protocol v3 lock and return to S20

## Intent

Complete the D-035 stream-first redesign as a bounded scientific contract, repair the startup checkpoint drift without treating late Protocol-v2 outputs as evidence, and return LAB-001 to S20 only after the S10 exit gate is actually frozen.

## Startup verification

Repository source of truth was read from `AGENTS.md`, `current_state.md`, `ROADMAP.md`, `STATE_MACHINE.md`, `LAB_CHARTER.md`, `DECISIONS.md`, the D-035 stream-first correction journal, and the v4 redesign artifacts.

Verified before redesign work:
- latest committed checkpoint: `bb62893 — return lab001 to stream first s10`;
- `git fetch origin` completed;
- local `HEAD` and `origin/main` both resolved to `bb6289385c270bf66b9608167e8681b04f52486e`;
- baseline full unittest suite: 125 passed.

## Startup checkpoint repair

The handoff expected a clean tree, but six untracked Protocol-v2 outputs existed when this session started. No `poc_cli_v2` or `poc_pipeline_v2` process remained active.

The files were written after the D-035 checkpoint:
- `poc-v2-episode-plan.json` — created 2026-10-01 23:07:30 +07, SHA-256 `0f41202b7012c15252321b68305e5d2ff45bf33241ad80c19b8a296f425cdcc4`;
- `poc-v2-sec-selected-filing-sources.json` — created 2026-10-01 23:09:33 +07, SHA-256 `cbbbdfe926ea94ef8a614d896d21d4c94a39201366e33a33759b09fd6368b388`;
- `poc-v2-sec-selected-verification.json` — created 2026-10-01 23:09:33 +07, SHA-256 `f26c0c6a2002106bf3b39de06cb0cfbccb8404e0616386877f3bc9e61a7b4605`;
- `poc-v2-scaler.json` — created 2026-10-02 00:22:58 +07, SHA-256 `9ce7778cd8818d880ac319ee39b00f791c9e6ec87159cd8cf49b2841467ec6bb`;
- `poc-v2-feature-files.json` — created 2026-10-02 00:23:00 +07, SHA-256 `4795a84c990ceded2a8cee58b1b73d36b48092e607e1a161a537b1702a157e78`;
- `poc-v2-dataset-integrity.json` — created 2026-10-02 00:23:02 +07, SHA-256 `a0c683591a249410532aad29046bc1905848e20a142f1fb690fb75e686baae3e`.

They were not deleted. They were moved to ignored local quarantine:
`artifacts/local/quarantine/post-d035-v2-artifacts-2026-10-02`

They are non-authoritative because D-035 had already invalidated Protocol-v2 benchmark execution. No content from these files was used to choose Protocol-v3 candidates, labels, thresholds, sources, or metrics.

After quarantine, the tracked working tree returned to the expected D-035 checkpoint baseline before v3 edits.

## Bounded community-source work

The source search was intentionally bounded to the minimum needed by D-035.

### Hacker News

Official API documentation:
https://github.com/HackerNews/API

Observed documentation properties:
- public Hacker News data is exposed through the Firebase v0 API in near real time;
- item ids are stable integers;
- items expose fields including author, creation time, type, title/text/url, score, and descendant count;
- `/v0/maxitem` exposes the current largest item id;
- the official documentation states there is currently no rate limit.

A tiny schema/history probe used the official API only to confirm that old item ids remain retrievable. Binary search found item id 34225524 at 2023-01-03T00:00:06Z in 25 requests.

Scientific conclusion: old API objects are current item snapshots, not a versioned historical content log. Protocol v3 therefore does not pretend current historical snapshots are causal old snapshots. Hacker News is admitted only through prospective immutable first-observed capture, and later score/rank/descendant information is prohibited from detector features.

### Stocktwits

Developer status:
https://api.stocktwits.com/developers

The current developer page states that new API registrations are not being accepted while the API/documentation/terms are under review. Stocktwits is therefore not selected for Protocol v3.

### Bluesky / AT Protocol

Jetstream reference:
https://github.com/bluesky-social/jetstream

Jetstream provides a full-network archive/replay/streaming path. It remains a future fallback, but its network-wide acquisition surface is larger than needed for this bounded POC, so v3 does not continue source hunting.

These references support access-mechanics decisions only. They do not assert transfer of downstream content rights. Source/site terms and provenance remain mandatory.

## Protocol v3 freeze

Created:
- `experiments/LAB-001-market-loom/PROTOCOL_V3.md`;
- `experiments/LAB-001-market-loom/frozen_config_v3.json`;
- `tests/test_protocol_v3.py`.

Recorded D-036 in `DECISIONS.md`.

Key frozen choices:
- candidate field: every one of the ten fixed issuers × every 15-minute tick;
- news input: existing causal GDELT path;
- community input: prospective first-observed Hacker News capture;
- official source: SEC 302 hidden auxiliary evaluation only;
- chronology: excluded 24-hour shakedown, then fixed 28 prospective days (10 development / 8 tuning / 10 holdout);
- reference: all 280 entity-day review units, detector-independent, two blind high-reasoning reference passes plus defined adjudication;
- features: 12 causal temporal/spread/novelty features;
- competitors: Code CUSUM, Code HGB/Code-Strong, FLY-BIO, LLM-everything, Code→LLM, Fly→LLM;
- downstream semantic package/model held equivalent across semantic paths;
- quality/time/cost metrics and route-story matching frozen;
- numeric continuation, kill, source-sufficiency, and inconclusive gates frozen;
- no training/tuning/benchmark/holdout performance inspection is authorized in S20.

## State transition

Transition:
- from: `S10 — LAB_READY / redesign_required_signal_discovery`;
- to: `S20 — EXPERIMENT_LOCKED / protocol_v3_locked_collection_implementation_pending`.

Reason:
the complete D-035 S10 exit gate is now represented in Protocol v3 and its machine-readable config before any scientific collection/model work.

## Documentation updates

Updated:
- `current_state.md`;
- `ROADMAP.md`;
- `experiments/LAB-001-market-loom/README.md`;
- the historical D-035 integrity test so it verifies the recorded S20→S10 transition rather than incorrectly requiring the repository to remain forever in S10.

## Completion checks

After Protocol-v3 edits:
- full unittest suite: 133 passed, 0 failed;
- `git diff --check`: passes.

No model training, tuning, benchmark, holdout performance inspection, final Recall/NTAR, or final Cost-Time-Quality measurement occurred.

## Exact next action

Remain in S20.

1. Freeze Protocol-v3 implementation details before scientific collection.
2. Implement the prospective HN first-observed collector/replay store and adapt the reusable GDELT path.
3. Implement normalization, entity association, dedup, complete tick grid, 12-feature materialization, provenance, and blind-reference/firewall scaffolding.
4. Run unit/integrity checks and the excluded 24-hour shakedown.
5. Only after shakedown success, commit `collection_epoch_v3.json` with T0 at the next 00:00 UTC and begin the fixed 28-day collection.
6. Do not train, tune, benchmark, inspect holdout model performance, or issue a FlyBrain verdict in S20.
