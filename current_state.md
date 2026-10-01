---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required_signal_discovery
last_updated: 2026-10-01T21:28:45+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-035 materially corrects LAB-001 back to the owner’s actual business objective: continuously scan broad free investment-information streams, let a cheap Code/Fly detector discover emergent signal without knowing future labels, and route only promising candidates to expensive semantic/editorial AI for investigation and possible article writing.

Protocol v2 is preserved for audit/reuse but is no longer authorized for future benchmark execution because its SEC-conditioned positive/negative episode construction preselects where the detector should look. Stop the v2 episode build. The 302 acquired SEC current-report candidates remain valid hidden auxiliary evaluation anchors only; they must not select detector inputs/candidate windows or define the primary newsworthy universe.

Return to S10. Preserve existing GDELT cache, D-014 matcher, sidecar index, SEC manifests, and compatible ingestion/feature infrastructure. The next task is Protocol v3 design: stream-first candidate construction, bounded free news/social/official source mix, independent hidden editorial-worthiness/reference labeling, Code/Fly/LLM-everything/Code→LLM/Fly→LLM comparators, and frozen Cost-Time-Quality/leakage/stop criteria. No training, tuning, benchmark, holdout model-performance inspection, Recall/NTAR, or final Cost-Time-Quality result exists.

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
- Historical S10/S20 artifacts remain audit context. The v4 signal-discovery redesign artifacts control the active branch until Protocol v3 is frozen.
- The full unittest suite passes 125 tests at the D-035 S20→S10 stream-first redesign checkpoint, including four tests that enforce the no-SEC-sampling boundary and Protocol v2 audit-only status.

## Current constraints / risks

- `signal_discovery_redesign_plan_v4.json` and `S10_SIGNAL_DISCOVERY_REDESIGN_V4.md` now control the active LAB-001 redesign intent.
- Protocol v2 / `frozen_config_v2.json` / `IMPLEMENTATION_SPEC_V2.md` are audit/reusable infrastructure only and are not authorized for future benchmark execution.
- Do not continue SEC-conditioned episode construction, matched-negative completion, or mass GDELT acquisition solely to finish the v2 plan.
- The owner POC source gates remain only: investment relevance and $0 mandatory source/API/license access. Source terms must still be obeyed.
- Stream-first means Code/Fly must inspect causal information activity before hidden labels; SEC/official events, future market data, editorial labels, and detector outcomes must not decide what stream regions the detector sees.
- The 302 acquired SEC target candidates are preserved as hidden auxiliary evaluation anchors only.
- Existing GDELT cache, D-014 matcher, sidecar indexes, acquisition/provenance code, and compatible temporal feature primitives may be reused.
- Protocol v3 must define a bounded free source mix that covers news and evaluates the minimum viable social/community leg; official/primary sources may be input and/or hidden anchors only under explicit causal rules.
- The central unresolved S10 design problem is an unbiased, reproducible hidden reference for whether a stream region contains an investment story worth editorial investigation/writing.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked. No final Recall/NTAR/latency/cost/quality result exists.

## Exact next action

Remain in S10 under D-035 with status redesign_required_signal_discovery.

1. Treat `signal_discovery_redesign_plan_v4.json` and `S10_SIGNAL_DISCOVERY_REDESIGN_V4.md` as the controlling owner-intent artifacts.
2. Define the stream-first candidate unit without SEC/hidden-label conditioning, likely an entity/topic/cluster × causal time-window representation.
3. Reuse GDELT for the existing news leg and perform only bounded discovery needed to evaluate one credible $0 social/community leg; define any official/primary leg explicitly.
4. Design and freeze a blind editorial-worthiness / important-story reference protocol independent of detector routing. SEC 302 may be one hidden auxiliary reference, never the whole truth set.
5. Freeze strong Code, Fly, LLM-everything, Code→LLM, and Fly→LLM competitors on equivalent permitted inputs.
6. Freeze causal features, chronological splits, Cost-Time-Quality metrics, leakage/fairness rules, and numeric go/no-go criteria.
7. Write/freeze Protocol v3 and machine-readable config.
8. Only after the S10 exit gate is satisfied may LAB-001 return to S20.

## Read next

- journal/2026-10-01-s20-to-s10-stream-first-correction.md
- experiments/LAB-001-market-loom/S10_SIGNAL_DISCOVERY_REDESIGN_V4.md
- experiments/LAB-001-market-loom/signal_discovery_redesign_plan_v4.json
- DECISIONS.md (especially D-035)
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
