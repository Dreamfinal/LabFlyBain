---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S20
state: EXPERIMENT_LOCKED
status: protocol_v3_locked_collection_implementation_pending
last_updated: 2026-10-02T00:55:25+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-036 freezes Protocol v3 around the owner’s stream-first business objective: continuously scan free investment-information activity, let a cheap Code/Fly detector discover salience without hidden labels, and route only promising ticks to expensive semantic/editorial AI.

The frozen candidate field is the ten-issuer × 15-minute tick grid. GDELT is the news input, Hacker News is a prospective first-observed community input, and the 302 SEC current-report candidates remain hidden auxiliary evaluation anchors only. Blind reference labels are constructed independently across every fixed entity-day; detector outputs, SEC anchors, future records, and market outcomes cannot choose what gets labeled.

LAB-001 is now in S20. Work is limited to implementing/acquiring the frozen Protocol v3 data and harness: collectors, causal replay store, normalization/entity association, complete tick grid, feature materialization, blind-reference storage/integrity scaffolding, and the excluded 24-hour shakedown. No training, tuning, benchmark, holdout model-performance inspection, or FlyBrain verdict is authorized.

## Completed

- Lab infrastructure, cross-session state machine, handoff rules, decision log, journal, and roadmap are established.
- LAB-001 protocol v1.0 was previously locked, then invalidated for benchmark execution by D-012 after FNSPID timestamp/publisher instrumentation failed the causal-stream requirements. The experiment returned from S20 to S10 before any benchmark, training, tuning, or holdout performance inspection.
- D-013 established that GDELT cannot support the original five-minute publication-time clock and that 15-minute observation time is the viable candidate clock; GDELT was not pinned.
- D-014 froze GKG associations as issuer-mention candidates, not primary-topic labels, with guarded surface fallback and fail-closed ambiguous-name/subsidiary/former-name handling.
- D-015 rejected the unchanged direct GDELT pin and required development-only issuer qualification plus a topicality/inclusion contract.
- D-016 froze the development qualification design: twelve second-Tuesday development days across 2018-2020, eight observation samples/day, surface_required_v1, 96 requested bins, explicit missing-bin semantics, and recurring multi-source qualification gates. Later evidence cannot alter selection/thresholds.
- D-016 pilot development qualification found 91 / 96 bins available and qualified GOOG, DIS, BA, and WMT from the original ten issuers. The existing 2021/2023 pilot drift evidence remains diagnostic only.
- D-017 freezes fnspid_development_anchor_registry_v1 for the broad scalability test before broad GDELT coverage inspection.
- The broad raw pool is every FNSPID ticker with at least 500 articles from 2018-01-01 through 2020-12-31: 889 candidates.
- The final pre-coverage fail-closed registry retains 632 candidates. Automatic aliases are development-title parenthetical anchors only; numeric truncation is rejected; disjoint supported name families fail closed; substantive root extensions, subsidiaries, and former names are not auto-promoted; collisions are disabled; automatic single-token aliases do not match; automatic multiword aliases use safe normalized surface/org rules. The ten D-014/D-016 pilot issuers retain their hand-reviewed guards.
- The broad candidate/alias evidence is frozen in experiments/LAB-001-market-loom/manifests/gdelt-broad-development-candidate-pool.json.
- experiments/LAB-001-market-loom/gdelt_broad_qualification_config.json copies the D-016 development_calendar, topicality_contract, qualification_rule, drift_validation, and missing_bin_policy unchanged and pins the broad registry by SHA-256.
- The broad development-only GDELT scan used the existing cache with fetch_missing disabled: 96 bins requested, 91 available.
- Only GOOG, DIS, BA, WMT, WFC, GS, and AAL qualify: 7 / 632.
- Broad failure is structural: 304 candidates have zero included rows; 568 fail all seven recorded gates; 622 fail active-bin fraction and 622 fail the 24-distinct-source requirement.
- All important metrics for the original ten D-016 pilot issuers are identical between the old pilot manifest and the broad result, ruling out a matcher-regression explanation.
- Because the required >=100 development condition failed, no broad 2021/2023 drift validation was run.
- D-018 records that the current GDELT + D-016 + D-017 path cannot support the intended 100-issuer universe and requires explicit source/universe redesign in S10.
- D-019 freezes the development-only replacement/complement source-screen contract in experiments/LAB-001-market-loom/source_screen_plan.json before any new candidate-source coverage is inspected. The contract preserves the 100-issuer target, limits selection evidence to 2018-2020, freezes admissible source classes/clock/source identity/license/issuer association/dedup/missing-data semantics, and requires >=100 issuers to pass the unchanged D-016 viability floors after an architecture chronology gate.
- D-020 completes the pre-coverage documentation/terms gate. Tiingo advances only to a development-only schema/provenance probe using crawlDate as the candidate causal clock and unchanged D-017 title matching; Finnhub and NewsAPI.ai/Event Registry are held before probing on unresolved hard documentation gates; NewsCatcher fails as a standalone replacement because its archive begins in January 2019. No new source records or coverage were inspected.
- D-021 supersedes D-019 for future source-screen work with source_screen_plan_v2.json and adds a hard $0 experimental source/API/license-access requirement. Commercial-use suitability remains required. Paid Tiingo historical access is therefore disallowed for LAB-001.
- D-022 completes the v2 documentation/terms screen without acquiring candidate-source records. The reviewed set includes GDELT, Tiingo, Finnhub, NewsAPI.ai/Event Registry, NewsAPI.org, NewsCatcher, Currents, Mediastack, The News API, Guardian Open Platform, Common Crawl/CC-News, Media Cloud, NELA-GT, and All the News 2.0. No reviewed replacement/complement architecture passes every D-021 hard gate. GDELT clears the no-fee/commercial documentation gate but its direct architecture remains failed under D-018 and no admissible second component was found. No schema/provenance probe is authorized.
- D-023 records the owner's explicit choice to retain D-021 unchanged and a documentation-only follow-up screen of Cline Center Global News Index/Archer, ICEWS Coded Event Data, POLECAT Weekly Event Data, and Wikinews structured source citations. None advances past the pre-data gate; no source records or coverage were acquired or inspected.
- D-024 completes a second same-contract documentation screen of ReliefWeb API, NewsData.io, GNews API, World News API, Webz.io News API, Perigon News API, and an ABC/Times of India/HuffPost open-headline federation. None advances. The screen narrows the remaining search toward sources/indexes with explicit commercial metadata rights plus time-of-day causal timestamps at $0 across 2018-2020.
- D-025 completes a third same-contract documentation screen of Europe Media Monitor (EMM), WCEP, EventKG, and NOW Corpus. None advances; no source records or coverage were acquired. The remaining discovery direction is an explicitly open/commercial multi-publisher metadata index or predeclared original-publisher federation with exact causal timestamps.
- D-026 screens the original-publisher/open-license branch through The Conversation, Global Voices, Mongabay, and Horizon Magazine. None advances. Licensing is stronger for several components, but no reviewed component establishes both the required automated commercial-use path and documented historical time-of-day causal clock.
- D-027 advances `wikimedia-wikinews-language-edition-federation` to a development-only schema/provenance probe. Wikimedia documents 26 Wikinews language editions, public full-history metadata dumps, exact UTC revision timestamps, historical page titles, stable ids, and commercial-reusable Wikinews text licensing for the 2018-2020 period. No issuer matching or coverage is authorized yet.
- D-028 completes the authorized Wikinews federation schema/provenance probe and rejects the candidate before issuer matching or broad coverage. Dump access, first-revision clock, historical title, and stable wiki/page/revision provenance pass, but current `langlinks` metadata has no historical/effective timestamp and MediaWiki History contains no historical cross-edition relation. A fail-closed translation/repost dedup rule that preserves independent edition identities therefore cannot be frozen.
- D-029 supersedes D-021 for future LAB-001 POC source selection with `poc_redesign_plan_v3.json`. The POC has only two owner source gates: investment-related news and $0 source access. The initial POC path is GDELT plus the fixed ten-company pilot and existing D-014 surface matcher; open-ended source discovery is explicitly paused.
- D-030 locks `PROTOCOL_V2.md` and `frozen_config_v2.json`, freezes the complete POC scientific contract, and advances the lab to S20 — EXPERIMENT_LOCKED. Automated SEC acquisition is deferred until a real owner-provided contact email is available, but local harness/GDELT implementation may continue.
- D-031 freezes `implementation_config_v2.json` and `IMPLEMENTATION_SPEC_V2.md` before episode acquisition, implements the v2 harness foundation, and records a development-only GOOG smoke manifest. Exact dedup, 120-minute feature warm-up, missing-bin fail-closed behavior, and deterministic weekly negative selection are fixed before SEC evidence is acquired.
- D-032 adds the offline S20 orchestration layer: SEC target acquisition, episode-plan construction, selected-positive SEC header verification, six-feature materialization, development-only scaling, and dataset integrity checks. `poc_cli_v2.py build-all` intentionally contains no model training or benchmark stage.
- D-033 checkpoints successful live SEC acquisition: 302 official candidates across the frozen splits (84 development, 113 tuning, 105 holdout). The first monolithic GDELT episode build was interrupted before a final episode plan existed. Episode construction is now resumable by deterministic split × issuer shards pinned to the frozen config and SEC target-manifest hashes; bounded GDELT download concurrency changes transport only.
- D-034 adds ignored per-stamp GDELT POC sidecar indexes and visible progress callbacks. The index pins each source ZIP hash/size and stores the frozen D-014 matches for all ten issuers, eliminating repeated ZIP parsing without changing evidence or selection semantics.
- `feature_schema_v2.json` pins the six-feature schema to the frozen Protocol v2 config. The v2 code path keeps v1 loaders/features intact and adds deterministic GDELT/episode/scaling helpers plus the BABA 6-K current-report support.
- D-035 returns LAB-001 from S20 to S10 and freezes the stream-first owner intent in `signal_discovery_redesign_plan_v4.json` / `S10_SIGNAL_DISCOVERY_REDESIGN_V4.md`. Protocol v2 and its episode machinery become audit/reusable infrastructure only; SEC 302 becomes hidden auxiliary evaluation evidence.
- D-036 freezes `PROTOCOL_V3.md` and `frozen_config_v3.json`: ten-issuer × 15-minute stream-first grid, GDELT news + prospective first-observed Hacker News community input, SEC hidden-only auxiliary anchors, 28-day prospective chronology, blind all-entity-day reference, Code/Fly/LLM-everything/hybrid comparators, 12 causal features, Cost-Time-Quality metrics, and numeric continue/kill/inconclusive gates.
- The bounded social-source decision is closed for Protocol v3: Stocktwits is not selected because new API registration is closed; Bluesky Jetstream is deferred as a larger fallback surface. No open-ended social-source search is authorized in v3.
- Startup checkpoint repair preserved six Protocol-v2 outputs that appeared after D-035 by moving them without deletion to ignored local quarantine `artifacts/local/quarantine/post-d035-v2-artifacts-2026-10-02`; they are non-authoritative and did not inform v3.
- Historical S10/S20 artifacts remain audit context. D-035/v4 is the owner-intent parent; D-036/Protocol v3 now controls implementation.
- The full unittest suite passed 125/125 before Protocol v3 edits and 133/133 after the Protocol-v3 lock; `git diff --check` also passes.

## Current constraints / risks

- `PROTOCOL_V3.md` and `frozen_config_v3.json` control LAB-001 implementation under D-036. D-035/v4 remains the owner-intent parent.
- Protocol v2 and all SEC-conditioned episode machinery are audit/reusable infrastructure only and are not authorized for benchmark execution.
- The owner POC source gates remain investment relevance and USD 0 mandatory source/API/license access; source/site terms and provenance must still be obeyed.
- GDELT is the frozen news input. Hacker News is the frozen community input only through prospective first-observed capture; historical current-state HN snapshots, score/rank/descendant features, and later backfill into prior ticks are prohibited.
- SEC 302 is hidden auxiliary evaluation evidence only and cannot create/select detector ticks or blind-reference review units.
- The scientific T0 is not set yet. It may be frozen only after implementation checks and an excluded 24-hour shakedown pass, by committing `collection_epoch_v3.json`.
- The 28-day development/tuning/holdout calendar may not be replaced or extended post hoc.
- Six late Protocol-v2 outputs are preserved only in ignored local quarantine and are non-authoritative.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked. No final recall, latency, cost, or quality result exists.

## Exact next action

Remain in S20 under D-036 with status `protocol_v3_locked_collection_implementation_pending`.

1. Freeze `IMPLEMENTATION_SPEC_V3.md` and a machine-readable implementation config before any scientific collection starts.
2. Implement the prospective Hacker News first-observed collector/replay store and adapt the reusable GDELT path without changing Protocol v3 semantics.
3. Implement the normalized multi-leg record schema, D-014-compatible entity association, exact/near dedup, complete entity × 15-minute grid, frozen 12-feature materialization, provenance hashes, and integrity checks.
4. Implement blind-reference storage/firewall scaffolding and ensure holdout labels cannot reach training/tuning code.
5. Run unit/integrity tests and then the excluded 24-hour collector shakedown.
6. Only if the shakedown passes, commit `collection_epoch_v3.json` with T0 equal to the next 00:00 UTC and begin the fixed 28-day prospective collection.
7. Do not train, tune, benchmark, inspect holdout model performance, or make a FlyBrain verdict in S20.

## Read next

- experiments/LAB-001-market-loom/PROTOCOL_V3.md
- experiments/LAB-001-market-loom/frozen_config_v3.json
- journal/2026-10-02-s10-protocol-v3-lock.md
- DECISIONS.md (especially D-036 and D-035)
- experiments/LAB-001-market-loom/S10_SIGNAL_DISCOVERY_REDESIGN_V4.md
- experiments/LAB-001-market-loom/signal_discovery_redesign_plan_v4.json
- journal/2026-10-01-s20-to-s10-stream-first-correction.md
- experiments/LAB-001-market-loom/feature_schema_v2.json (reusable temporal primitives only)
- src/labflybain/features.py
- src/labflybain/poc_v2.py
- ROADMAP.md
- STATE_MACHINE.md
