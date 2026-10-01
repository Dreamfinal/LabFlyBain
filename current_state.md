---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T15:47:07+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

D-029 records the owner's material redesign of LAB-001 into a POC-first experiment. For future POC source selection, the two owner hard gates are now only: (1) the stream is deterministically investment-related and (2) mandatory source/API/license access costs $0. Production-like source qualification is deferred until the POC demonstrates enough value to justify it.

The initial POC source is the existing GDELT GKG observation stream, not a new open-ended source search. Reuse the original ten D-014/D-016 pilot issuers unchanged (INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU), the existing hand-reviewed D-014 PAGE_TITLE/decoded-URL surface rule as the investment-news filter, and the already-supported 15-minute GDELT observation timestamp as the causal clock. Do not shrink to the seven D-018 qualifiers after the fact.

Remain in S10 with status redesign_required while protocol v2 is designed. D-012 through D-028 remain immutable audit evidence under their original contracts, but D-021's 100-issuer / D-016 / D-017 / production-commercial source-screen gates no longer control future POC source selection. No S20 transition, benchmark, training, tuning, Recall, NTAR, or benchmark latency/cost/quality claim is authorized until protocol v2 freezes the simplified feature schema, labels, splits, competitors, fairness/leakage rules, metrics, and numeric stop/continue criteria.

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
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md remains historical context for the old production-like branch; `S10_POC_REDESIGN_V3.md` is the controlling redesign note for the new POC branch.
- The full unittest suite passes 83 tests after D-029, including four v3 integrity tests that enforce the two owner hard gates, removal of the old production-like POC gates, GDELT selection, and the no-benchmark-before-protocol-v2 boundary.

## Current constraints / risks

- `poc_redesign_plan_v3.json` now controls future LAB-001 POC source selection. D-021/source-screen v2 remains audit-only for the prior production-like branch.
- The POC owner hard gates are exactly two: investment-related news and $0 mandatory source/API/license access.
- Source terms still must be obeyed. Removing the production-commercial hard gate does not authorize prohibited use.
- Do not resume open-ended source hunting while the selected GDELT POC path remains technically usable.
- The POC universe is the fixed original ten-issuer pilot: INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU. Do not shrink to the seven D-018 qualifiers or add replacements after seeing POC results.
- The investment-news rule is the existing hand-reviewed D-014 PAGE_TITLE/decoded-URL surface matcher. Do not add post-hoc aliases or raw ticker substring matching.
- GDELT's 15-minute observation timestamp is the current candidate causal clock. Protocol v2 must adapt all temporal windows explicitly; protocol v1.0's 5-minute feature names cannot silently carry forward.
- D-016/D-017/D-018 evidence remains immutable historical evidence but no longer imposes a 100-issuer, 24-source, or broad-registry gate on the POC.
- The exact simplified feature vector, target labels, chronological splits, competitor configs, Cost-Time-Quality metrics, fairness/leakage rules, and numeric stop/continue criteria are not frozen yet.
- SEC Form 8-K remains the preferred free external ground-truth path, but automated SEC acquisition is still paused because SEC_USER_AGENT/contact identity is unset. Do not invent a contact identity.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No Recall, NTAR, benchmark latency, quality, or cost result exists.
- POC success must not be reported as production data-source readiness, 100-issuer scalability, or production licensing readiness.

## Exact next action

Remain in S10 under D-029 with status redesign_required.

1. Treat `experiments/LAB-001-market-loom/poc_redesign_plan_v3.json` and `S10_POC_REDESIGN_V3.md` as the controlling redesign artifacts for future POC work.
2. Do not search for another source. Draft LAB-001 protocol v2 around the existing GDELT 15-minute observation stream, the fixed ten-company pilot, and the unchanged D-014 surface investment-news rule.
3. Freeze a simplified causal feature schema; remove v1.0 features that would recreate production-source qualification work rather than block the POC.
4. Freeze the free external ground-truth/label contract, chronological dev/tuning/holdout split, Code/LLM/Fly/Hybrid competitor definitions, Cost-Time-Quality metrics, fairness/leakage rules, and numeric continuation/kill criteria.
5. Preserve protocol v1.0 and D-012 through D-028 for audit; do not rewrite old evidence to fit the new POC.
6. Only after protocol v2 satisfies the S10 exit gate may LAB-001 enter S20. Benchmarking, training, tuning, final Recall/NTAR, and benchmark latency/cost/quality claims remain prohibited until then.

## Read next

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
