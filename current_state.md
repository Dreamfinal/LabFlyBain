---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T10:43:00+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

The D-019 development-only replacement/complement source-screen contract is now frozen before any new candidate-source coverage inspection. The intended LAB-001 scope remains exactly 100 issuers by default. The next work is to instrument candidate replacement/complement source architectures under that predeclared contract using only 2018-2020 development evidence.

Remain in S10 with status redesign_required. D-016, D-017, and D-018 remain immutable: do not relax the failed GDELT gates, broaden aliases post hoc, add mappings to chase 100, or use later-period/model outcomes to select a source. The source screen must fail closed unless chronology, causal clock/provenance, independent source identity, commercial-use, scalable issuer association, cross-source deduplication where applicable, deterministic missing-data handling, and >=100-issuer development feasibility all pass.

GDELT remains unpinned. Protocol v1.0 remains audit-only and invalid for benchmark execution. Protocol v1.1 and S20 remain unauthorized.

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
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md records the redesign branches. The default branch preserves the intended 100-issuer scope and requires a replacement/complement source feasibility screen frozen before new evidence.
- The full unittest suite passes 52 tests after this work block, including 3 integrity tests that pin the D-019 source-screen scope/firewall and D-016/D-017 evidence hashes/thresholds.

## Current constraints / risks

- D-018 is a source/universe architecture failure, not permission to lower D-016 gates or broaden D-017 aliases after seeing the result.
- Do not add post-hoc issuer aliases/name mappings to make the broad GDELT run reach 100.
- Do not run broad 2021/2023 GDELT drift or prepare a GDELT source-pin proposal from this failed path.
- A smaller GDELT universe is a possible material redesign only if its target size is justified independently of the observed count of 7. Do not choose a convenient universe size from this result.
- The default redesign objective preserves 100 issuers; therefore the next work is source replacement/complement screening, not another GDELT coverage-tuning pass.
- The D-019 source-screen plan is now frozen before new candidate-source coverage inspection; do not modify its gates after new coverage is seen. Any material change requires an explicit S10 reset/new decision before re-screening.
- Source/issuer selection under D-019 may use only 2018-2020 development evidence. 2021-2023 coverage, target outcomes, market outcomes, and model performance have zero selection effect.
- A replacement/complement source must provide defensible clock semantics, independent source identity, scalable issuer association, reproducible history, deterministic missing-data handling, and commercially usable terms for the intended company use.
- The previously probed Yahoo/CommonCrawl candidate remains unsuitable as the primary foundation because publisher identity collapses to finance.yahoo.com and the source license is NonCommercial.
- The broad D-017 registry is development-anchor feasibility identity, not a final ticker-to-CIK freeze.
- Automated SEC acquisition remains paused. SEC_USER_AGENT is unset; do not invent a contact identity. If SEC remains in the redesign, a real declared contact email is required before automated acquisition.
- GDELT remains a candidate source only and is not pinned.
- Protocol v1.0 is preserved for audit but is invalid for benchmark execution.
- A 15-minute observation cadence is a material protocol change; old 5/15/60-minute feature names/windows cannot be silently reused.
- Any dataset, source, split, feature, cadence, universe, target, issuer-association, or missing-data change is material and requires a new frozen protocol before S20.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No Recall, NTAR, benchmark latency, quality, or cost result exists.

## Exact next action

Continue S10 architecture redesign under the frozen D-019 plan.

1. Treat experiments/LAB-001-market-loom/source_screen_plan.json as immutable for the next source-screen evidence block. Do not change thresholds, candidate-pool bounds, clock/source-identity/license/issuer-association/dedup/missing-data rules after new coverage is inspected.
2. Begin the documentation/terms gate for candidate replacement/complement sources from the predeclared allowed classes. Verify 2018-2020 reproducible history, causal clock semantics, original source identity, commercial-use rights, and scalable issuer association before broad coverage acquisition.
3. For candidates that pass documentation/terms, run a development-only schema/provenance probe on the frozen D-016 96-bin calendar. Do not inspect 2021-2023 evidence.
4. Freeze any source-specific parser and any source-native effective-dated issuer crosswalk before broad issuer coverage.
5. Run broad 2018-2020 coverage only against the frozen 889-candidate development pool. After the architecture chronology gate, require at least 100 issuers to pass every unchanged D-016 recurring multi-source viability floor.
6. If a candidate/architecture fails any hard gate or produces fewer than 100 qualifying issuers, record the failure and remain in S10. Do not rescue it by changing thresholds, deduplication, aliases/mappings, candidate-pool scope, or by consulting later-period/target/model evidence.
7. Only a source architecture that passes the frozen screen may advance to a source-pin/redesigned-instrumentation proposal. Do not draft/freeze protocol v1.1 until source, clock, association, universe, split, feature, target, and missing-data semantics are all frozen.
8. Continue to prohibit benchmark/training/tuning and Recall/NTAR/benchmark latency/cost/quality computation.

## Read next

- journal/2026-10-01-s10-source-screen-plan-freeze.md
- experiments/LAB-001-market-loom/S10_SOURCE_SCREEN_PLAN.md
- experiments/LAB-001-market-loom/source_screen_plan.json
- journal/2026-10-01-s10-gdelt-broad-universe-feasibility.md
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md
- DECISIONS.md (especially D-016 through D-019)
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
