---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T13:22:36+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-023 records the owner's explicit choice to retain the D-021 source-screen v2 constraints unchanged and completes a documentation-only follow-up screen of four genuinely new candidate paths: Cline Center Global News Index/Archer, ICEWS Coded Event Data, POLECAT Weekly Event Data, and Wikinews structured source citations. None passes every frozen pre-data gate, so no schema/provenance probe or broad coverage is authorized. No candidate-source article/event records or issuer coverage were acquired or inspected.

D-022 remains the prior broad documentation-screen checkpoint. GDELT remains documentation-compatible with the $0/commercial-use requirement, but the unchanged direct GDELT + D-016 + D-017 architecture remains an immutable D-018 failure. The follow-up candidates do not supply an admissible replacement or complement: GNI/Archer fails closed on reproducible non-discretionary access/commercial permission, while ICEWS, POLECAT, and Wikinews-source-index paths fail the frozen causal-clock/news-item semantics.

Remain in S10 with status redesign_required. The intended universe remains 100 issuers, D-016/D-017/D-018 evidence remains immutable, and no 2021-2023 source-selection evidence, paid source acquisition, protocol v1.1, S20, benchmark, training, tuning, Recall, NTAR, benchmark latency, cost, or quality work is authorized. Further same-contract work may only discover and documentation-screen genuinely new candidates; any material rule change still requires another explicit S10 owner/design decision before new evidence is inspected.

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
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md records the redesign branches. The default branch preserves the intended 100-issuer scope and requires a replacement/complement source feasibility screen frozen before new evidence.
- The full unittest suite passes 64 tests after D-023, including integrity tests that pin the unchanged v2 contract, verify the follow-up candidates are genuinely new relative to D-022, preserve the documentation-only evidence boundary, and prohibit schema/provenance probing.

## Current constraints / risks

- D-018 is a source/universe architecture failure, not permission to lower D-016 gates or broaden D-017 aliases after seeing the result.
- Do not add post-hoc issuer aliases/name mappings to make the broad GDELT run reach 100.
- Do not run broad 2021/2023 GDELT drift or prepare a GDELT source-pin proposal from this failed path.
- A smaller GDELT universe is a possible material redesign only if its target size is justified independently of the observed count of 7. Do not choose a convenient universe size from this result.
- The default redesign objective still preserves 100 issuers. The D-022 reviewed set plus the D-023 follow-up set have no admissible architecture; do not start another GDELT coverage-tuning pass, re-probe a rejected candidate, or silently broaden the candidate contract.
- The D-021 source-screen v2 plan is the controlling frozen contract before new candidate-source coverage inspection; do not modify its gates after new coverage is seen. Any later material change requires another explicit S10 owner/design decision before re-screening.
- Source/issuer selection under D-021 v2 may use only 2018-2020 development evidence. 2021-2023 coverage, target outcomes, market outcomes, and model performance have zero selection effect.
- A replacement/complement source must provide defensible clock semantics, independent source identity, scalable issuer association, reproducible history, deterministic missing-data handling, and commercially usable terms for the intended company use.
- The D-021 v2 plan forbids paid source/API/license acquisition for LAB-001 experimental screening. The previous Tiingo credential blocker is no longer an action item because paid Tiingo historical access fails the new $0 hard gate.
- Free trials, promotional credits, enterprise evaluation access, or one-off vendor exceptions do not satisfy the free-source requirement; the required 2018-2020 evidence must be reproducibly reacquirable at $0.
- The previously probed Yahoo/CommonCrawl candidate remains unsuitable as the primary foundation because publisher identity collapses to finance.yahoo.com and the source license is NonCommercial.
- The broad D-017 registry is development-anchor feasibility identity, not a final ticker-to-CIK freeze.
- Automated SEC acquisition remains paused. SEC_USER_AGENT is unset; do not invent a contact identity. If SEC remains in the redesign, a real declared contact email is required before automated acquisition.
- GDELT remains an admissible documentation-level component only; its unchanged direct architecture is failed under D-018 and is not pinned.
- Protocol v1.0 is preserved for audit but is invalid for benchmark execution.
- A 15-minute observation cadence is a material protocol change; old 5/15/60-minute feature names/windows cannot be silently reused.
- Any dataset, source, split, feature, cadence, universe, target, issuer-association, or missing-data change is material and requires a new frozen protocol before S20.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No Recall, NTAR, benchmark latency, quality, or cost result exists.

## Exact next action

Remain in S10 under D-023 with status redesign_required.

1. Treat experiments/LAB-001-market-loom/source_screen_plan_v2.json as the controlling frozen contract, with the D-022 documentation result and the D-023 follow-up manifest as completed pre-data screens.
2. Continue only documentation-level discovery of genuinely new candidate architectures that are absent from both reviewed sets. Prioritize paths with public, non-discretionary $0 access, explicit commercial automated-use permission, 2018-2020 history, a documented publication/first-observed timestamp, original source identity, title/headline plus stable item identity/URL, and scalable issuer association.
3. Reject a candidate before data access as soon as any hard gate fails. Only a complete documentation pass may authorize the frozen D-016-calendar schema/provenance probe.
4. Do not acquire or probe any source already rejected or held by D-022/D-023. Do not pay for data, use trials/credits/evaluation access, lower D-016 thresholds, broaden D-017 aliases/mappings, or use later-period/model evidence to rescue the design.
5. Any continuation that changes the $0 source requirement, candidate source classes, intended 100-issuer universe, chronology, commercial-use gate, association semantics, or other material source-screen rules requires a new explicit S10 owner/design decision before new evidence is inspected.
6. Protocol v1.1, S20, benchmark/training/tuning, Recall/NTAR, and benchmark latency/cost/quality computation remain prohibited.

## Read next

- journal/2026-10-01-s10-free-source-followup-documentation-screen.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2-followup-01.json
- journal/2026-10-01-s10-free-source-documentation-gate.md
- experiments/LAB-001-market-loom/manifests/source-screen-documentation-gate-v2.json
- DECISIONS.md (especially D-016 through D-023)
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
