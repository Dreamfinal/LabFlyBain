---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S20
state: EXPERIMENT_LOCKED
status: episode_build_resumable
last_updated: 2026-10-01T21:16:00+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-034 adds deterministic local GDELT sidecar indexing and progress visibility on top of the D-033 resumable episode build. Live SEC acquisition remains complete and pinned at 302 official target candidates (84 development, 113 tuning, 105 holdout); the owner contact identity was used only in the SEC request header and is not persisted in repo config/manifests.

The performance bottleneck was operational, not scientific: the interrupted run had already cached 4,660 GKG ZIP files totaling about 49 GB, and repeated parsing of the same ~10 MB archives per ticker/candidate dominated runtime. Each cached GKG ZIP may now be parsed once into an ignored local sidecar containing the frozen D-014 matches for all ten issuers plus the source ZIP hash/size. Subsequent episode checks reuse the sidecar without changing source evidence or selection semantics.

Episode construction remains resumable by deterministic split × issuer shards. Progress callbacks now expose target/negative scans so long-running work is visible. No training, tuning, benchmark, holdout model-performance inspection, Recall/NTAR, or final Cost-Time-Quality calculation has occurred.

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
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md remains historical context for the old production-like branch; `S10_POC_REDESIGN_V3.md`, `PROTOCOL_V2.md`, and `IMPLEMENTATION_SPEC_V2.md` control the current POC branch.
- The full unittest suite passes 121 tests at the D-033 resumable-episode checkpoint.

## Current constraints / risks

- `PROTOCOL_V2.md` and `frozen_config_v2.json` are now frozen. Any material change to source, universe, labels, episode construction, feature schema, splits, competitors, metrics, or stop criteria requires returning to S10/S20 and recording a new decision before final benchmark work.
- The POC universe is fixed at INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU.
- The investment-news rule remains the existing D-014 PAGE_TITLE/decoded-URL surface matcher. Do not add post-hoc aliases or raw ticker substring matching.
- GDELT 15-minute observation time is the frozen POC causal clock.
- Development/tuning/holdout are frozen to calendar years 2018/2019/2020.
- BABA uses the protocol's separately reported 6-K target class; the other issuers use item-filtered non-amendment 8-K events.
- Live SEC acquisition is complete and pinned by `poc-v2-sec-sources.json` / `poc-v2-sec-targets.json`. Do not reacquire SEC unless those manifests are invalidated.
- The local S20 implementation is complete through dataset orchestration: config/episode/feature helpers, SEC 8-K/6-K candidate acquisition, GDELT pairing, selected-positive SEC header verification, development-only scaling, and dataset-integrity validation are implemented and tested.
- Episode construction now checkpoints one split × issuer shard. A retry must reuse valid completed shards rather than restart the full 302-event scan.
- Bounded GDELT download concurrency is transport-only; do not change tick/order/matcher/dedup/missing/pair-selection semantics.
- `poc_cli_v2.py` intentionally exposes only dataset-construction/integrity commands; it contains no train/tune/benchmark command.
- No model training, tuning, holdout model-performance inspection, benchmark execution, final Recall/NTAR, or final Cost-Time-Quality computation is authorized in S20.
- POC results must not be presented as production source readiness, 100-issuer scalability, or production licensing readiness.

## Exact next action

Remain in S20 under D-033 with status episode_build_resumable.

1. Keep the completed SEC source/target manifests; do not repeat SEC acquisition.
2. Run resumable episode construction with GDELT missing-bin acquisition. Each split × issuer shard must checkpoint independently.
3. If the process/session is interrupted, rerun the same episode-build command; valid shards pinned to the same config/target hashes must be reused.
4. Merge the final `poc-v2-episode-plan.json` only after all required shards are present.
5. Inspect only pair counts and the frozen holdout-sufficiency gate.
6. Then verify selected SEC acceptance headers, materialize six-feature files, fit the scaler on development only, and run dataset integrity.
7. If integrity and holdout sufficiency pass, evaluate S30. If holdout sufficiency fails, return to S10 as inconclusive without a FlyBrain verdict.
8. Do not train, tune, benchmark, or inspect model performance in S20.

## Read next

- journal/2026-10-01-s20-gdelt-sidecar-index.md
- DECISIONS.md (especially D-034)
- journal/2026-10-01-s20-sec-checkpoint-resumable-episodes.md
- DECISIONS.md (especially D-033)
- journal/2026-10-01-s20-offline-dataset-orchestration.md
- DECISIONS.md (especially D-032)
- src/labflybain/poc_cli_v2.py
- src/labflybain/poc_pipeline_v2.py
- journal/2026-10-01-s20-poc-v2-harness-foundation.md
- experiments/LAB-001-market-loom/IMPLEMENTATION_SPEC_V2.md
- experiments/LAB-001-market-loom/implementation_config_v2.json
- experiments/LAB-001-market-loom/feature_schema_v2.json
- experiments/LAB-001-market-loom/manifests/poc-v2-development-smoke.json
- DECISIONS.md (especially D-031)
- journal/2026-10-01-s10-protocol-v2-lock.md
- experiments/LAB-001-market-loom/PROTOCOL_V2.md
- experiments/LAB-001-market-loom/frozen_config_v2.json
- DECISIONS.md (especially D-030)
- journal/2026-10-01-s10-owner-poc-first-redesign.md
- experiments/LAB-001-market-loom/S10_POC_REDESIGN_V3.md
- experiments/LAB-001-market-loom/poc_redesign_plan_v3.json
- DECISIONS.md (especially D-029)
- journal/2026-10-01-s10-wikinews-federation-schema-provenance-probe.md
- experiments/LAB-001-market-loom/manifests/wikinews-federation-schema-provenance-probe.json
- journal/2026-10-01-s10-wikinews-federation-documentation-gate.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-05.json
- journal/2026-10-01-s10-free-source-followup-documentation-screen-04.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-04.json
- journal/2026-10-01-s10-free-source-followup-documentation-screen-03.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-03.json
- journal/2026-10-01-s10-free-source-followup-documentation-screen-02.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-02.json
- journal/2026-10-01-s10-free-source-followup-documentation-screen.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-01.json
- journal/2026-10-01-s10-free-source-documentation-gate.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2.json
- DECISIONS.md (especially D-016 through D-029)
- journal/2026-10-01-s10-owner-free-source-requirement.md
- experiments/LAB-001-market-loom/S10_SOURCE_SCREEN_PLAN_V2.md
- experiments/LAB-001-market-loom/source_screen_plan_v2.json
- journal/2026-10-01-s10-source-documentation-gate.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate.json
- journal/2026-10-01-s10-source-screen-plan-freeze.md
- experiments/LAB-001-market-loom/S10_SOURCE_SCREEN_PLAN.md
- experiments/LAB-001-market-loom/source_screen_plan.json
- journal/2026-10-01-s10-gdelt-broad-universe-feasibility.md
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md
- experiments/LAB-001-market-loom/gdelt_broad_pool_policy.json
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-candidate-pool.json
- experiments/LAB-001-market-loom/gdelt_broad_qualification_config.json
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-qualification.json
- journal/2026-10-01-s10-gdelt-development-qualification-topicality.md
- experiments/LAB-001-market-loom/gdelt_qualification_config.json
- experiments/LAB-001-market-loom/manifests/gdelt-development-qualification.json
- experiments/LAB-001-market-loom/manifests/gdelt-qualification-drift-validation.json (pilot drift evidence only; do not use for broad reselection)
- journal/2026-10-01-s10-data-source-probe.md
- experiments/LAB-001-market-loom/PROTOCOL.md (v1.0, audit reference only)
- ROADMAP.md
- STATE_MACHINE.md
