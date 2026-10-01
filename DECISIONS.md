# Decision Log

Append only. Record durable choices that affect interpretation, comparability, architecture, or future sessions.

## D-001 — State-machine operation
**Date:** 2026-10-01
**Decision:** Run the lab through explicit sequential states with `current_state.md` as the canonical handoff pointer.
**Reason:** Work will span multiple AI-agent sessions and must survive context loss.

## D-002 — First experimental field
**Date:** 2026-10-01
**Decision:** The first fly test will target temporal emerging-event / looming detection for investment-news streams.
**Reason:** This is deliberately chosen as a biologically plausible, non-semantic task before attempting harder editorial reasoning.

## D-003 — Strong simple baseline is mandatory
**Date:** 2026-10-01
**Decision:** Compare fly approaches against a strong classical-code detector, not only against an LLM.
**Reason:** A fly solution has no business value if simpler code dominates it.

## D-004 — No experiment yet
**Date:** 2026-10-01
**Decision:** Infrastructure and protocol must be prepared before running LAB-001.
**Reason:** Prevent moving targets, leakage, and post-hoc metric selection.

## D-005 — Durable roadmap
**Date:** 2026-10-01
**Decision:** `ROADMAP.md` is the canonical durable overview for company context, research goals, planned labs, and long-term development direction.
**Reason:** Future sessions must understand why the lab exists and where it is going without relying on chat history.

## D-006 — LAB-001 data and ground truth
**Date:** 2026-10-01
**Decision:** Use the pinned FNSPID news corpus as the temporal news stream and SEC EDGAR Form 8-K acceptance timestamps as the primary material-corporate-event ground truth.
**Reason:** FNSPID provides a large timestamped multi-source financial-news corpus while EDGAR provides reproducible official disclosure timestamps without using future market returns as labels.

## D-007 — Chronological universe and holdout
**Date:** 2026-10-01
**Decision:** Select 100 issuers deterministically from development-period coverage, use 2018-2020 for development, 2021 for tuning/freeze, and 2022-2023 as untouched final holdout.
**Reason:** A chronological split better reflects deployment drift and prevents random-split leakage across related news episodes.

## D-008 — Biological comparator
**Date:** 2026-10-01
**Decision:** Define the primary biological path as a connectome-constrained LPLC2 → Giant Fiber looming circuit using FlyWire v783 relative connectivity, with a separately labeled fly-inspired reduced path allowed as a secondary comparator.
**Reason:** LPLC2 is an identified Drosophila looming detector and directly matches the experiment's temporal-emergence hypothesis; a reduced learned mechanism must not be mislabeled as the biological path.

## D-009 — LLM comparator
**Date:** 2026-10-01
**Decision:** Use OpenAI `gpt-5.6-luna` with low reasoning, no tools/web, fixed structured numeric inputs, and a fixed JSON decision prompt as the LAB-001 LLM baseline.
**Reason:** Luna is the cost-sensitive high-volume model relevant to the newsroom use case, while withholding company identity/headlines isolates the pre-reasoning routing problem.

## D-010 — LAB-001 protocol lock
**Date:** 2026-10-01
**Decision:** Lock `experiments/LAB-001-market-loom/PROTOCOL.md` v1.0 and advance the lab from S10 to S20.
**Reason:** The protocol now freezes the hypothesis, data/provenance plan, labels, 12-feature causal schema, competitors, leakage rules, splits, metrics, non-inferiority margin, numeric continuation gates, and kill rule required by the S10 exit gate.

## D-011 — S20 deterministic harness semantics
**Date:** 2026-10-01
**Decision:** Freeze the machine-readable S20 implementation clarifications in `experiments/LAB-001-market-loom/frozen_config.json` and `IMPLEMENTATION_SPEC.md`, including causal bin boundaries, finite zero-MAD handling, missing-publisher treatment, short-headline clustering, earliest-anchor event merging, SEC acceptance-time normalization, and conservative ticker aliasing.
**Reason:** The locked protocol defines the scientific features and labels but leaves several degenerate implementation cases unstated. Fixing them before data-ready/model work prevents cross-session drift and post-result choices without changing the frozen target, split, competitor, metric, or continuation definitions.

## D-012 — LAB-001 v1.0 redesign trigger
**Date:** 2026-10-01
**Decision:** Trigger `PROTOCOL.md` section 15.5 and return LAB-001 from S20 to S10 before any benchmark work. Do not continue constructing the v1.0 SEC/universe/feature benchmark until the news-data instrumentation is redesigned and re-locked.
**Reason:** The pinned FNSPID artifact was acquired and SHA-256 verified, then full-window normalization showed that the frozen 5-minute causal stream is not supported across the chronological splits: all 181,623 tuning rows in 2021 and all 280,354 rows in 2022 are timestamped exactly 00:00:00 UTC; most development/holdout rows are likewise at midnight, and publisher is blank for every 2021-2023 normalized row. This is a data/instrumentation defect discovered before benchmarking, exactly matching the protocol redesign rule.

## D-013 — GDELT candidate temporal clock
**Date:** 2026-10-01
**Decision:** For continued GDELT candidate evaluation, treat five-minute publication-time semantics as unsupported by the current instrumentation. Any GDELT-based redesign should use the 15-minute GDELT observation timestamp as the canonical causal availability clock unless a separately frozen, empirically validated precise-publication subset is later approved. Do not mix exact-publication and observation-fallback timestamps into one unmarked clock. This decision does not pin GDELT or authorize protocol v1.1.
**Reason:** A deterministic 24-batch GKG probe scanned 46,057 rows. `PAGE_PRECISEPUBTIMESTAMP` was present in 24,292 rows (52.74%); 954 of those precise values (3.93%) were more than five minutes after the corresponding GDELT observation, and 532 (2.19%) were more than seven days older. Corrected GEMG samples exposed time-bearing publication metadata in only 41.01%-69.14% of rows, depending on year/sample. GAL documentation defines its date as exact publication time where available and otherwise GDELT seen-time, while the sampled GAL schema has no field that marks which semantic applies. In contrast, `V2SOURCECOMMONNAME` was populated for 100% of the 46,057 sampled GKG rows, making the 15-minute observation stream the more defensible causal basis while issuer-association validation continues.

## D-014 — GDELT candidate issuer-association semantics
**Date:** 2026-10-01
**Decision:** For continued S10 GDELT evaluation, treat any GKG-derived issuer association as an **issuer-mention candidate, not a primary-issuer/topic label**. Exact normalized `V2Organizations` legal-name/major-brand aliases may provide mention evidence, and guarded alias-specific PAGE_TITLE/decoded-URL-path evidence may recover extractor misses. Ambiguous forms such as `T Inc` are forbidden as organization-only aliases; subsidiaries and former names require explicit mappings with effective intervals; multiple issuers are allowed. Keep the GDELT source pin deferred. This decision does not authorize protocol v1.1 or S20.
**Reason:** The expanded deterministic probe covers 44 GKG files / 98,701 rows. Under the strict candidate rules, AT&T has 13 direct surface rows but zero exact frozen organization hits, while GKG emits ambiguous `T Inc` organization-field occurrences. A 32-row hash-selected manual diagnostic found all 9 reviewed org+surface rows direct and all 12 strict surface-only rows direct or valid incidental, but the 11 reviewed org-only rows included 3 valid incidental mentions, 2 probable page-contamination cases, and 6 unresolved cases. The 15-minute density probe also shows material issuer/time drift: dense multi-source windows for issuers such as GOOG/DIS/BA/WMT coexist with sparse or zero windows for T/MU/GILD and others. Therefore the association contract is promising for continued instrumentation work but is not yet sufficient for a final source/universe pin.

## D-015 — GDELT direct-pin architecture rejected
**Date:** 2026-10-01
**Decision:** Do not pin GDELT using the current top-10 FNSPID-derived issuer set plus the D-014 issuer-mention contract alone (Option A). Continued GDELT evaluation must explicitly test and freeze both a development-only issuer-universe qualification path (Option C) and a dedicated association/topicality validation layer or equivalent inclusion contract for organization-only candidates (Option B) before any source pin. D-013 and D-014 remain unchanged. This decision does not pin GDELT, authorize protocol v1.1, or authorize S20.
**Reason:** The expanded temporal probe requested 96 15-minute observation bins across eight one-hour windows spaced every three hours on each representative 2018/2021/2023 day; 92 bins were available and four 2018 bins were recorded as missing. GOOG, DIS, BA, and WMT had no zero windows, while T had 16/24 zero windows, MU 18/24, GILD 12/24, and BABA/FDX 6/24, so the earlier sparsity finding is not explained only by the original 15:00-16:45 UTC window. A second deterministic org-only audit added 13 rows; combined with the prior org-only audit, 24 reviewed rows comprise 2 direct mentions, 8 valid incidental mentions, 2 probable page-contamination cases, and 12 unresolved cases. This remains a small stratified diagnostic, not a production precision estimate, but it is sufficient to reject the unchanged current-universe/current-contract direct pin as defensible.

## D-016 — GDELT development-only qualification and surface-required inclusion contract
**Date:** 2026-10-01
**Decision:** For continued S10 GDELT evaluation, freeze the development-only issuer qualification design in `experiments/LAB-001-market-loom/gdelt_qualification_config.json`: twelve deterministic second-Tuesday calendar days across 2018-2020, eight 15-minute observation samples per day, and the `surface_required_v1` inclusion contract. Primary-stream issuer rows require the existing strict alias-specific PAGE_TITLE or decoded-URL-path surface evidence; org-only rows remain diagnostics and are not sufficient for inclusion. An issuer must pass all frozen development gates: active-day fraction >= 0.75, at least 3 active sampled days in each development year, active-bin fraction >= 0.20, median distinct sources per active day >= 2, and at least 24 distinct sources across the development sample. Later-period evidence may diagnose drift only and cannot modify thresholds or issuer selection. Applied to the existing top-10 FNSPID development-period pilot, GOOG, DIS, BA, and WMT qualify; this does not freeze the final issuer universe or pin GDELT.
**Reason:** The combined deterministic manual audits contain 21 surface-confirmed reviewed rows with zero page-contamination/unresolved labels, while 24 org-only reviewed rows include 2 probable page-contamination and 12 unresolved cases. Under the frozen development-only rule, 91 of 96 requested bins were available and only 4 of the 10 pilot issuers passed recurring multi-source coverage gates. Later 2021/2023 drift checks preserved usable signal for those four without affecting selection. The evidence supports a conservative qualification architecture but is insufficient to establish that the intended 100-issuer LAB-001 universe is feasible, so the GDELT source pin remains deferred.

## D-017 — Broad development-only GDELT identity / alias registry
**Date:** 2026-10-01
**Decision:** For the D-016 scalability test only, freeze `fnspid_development_anchor_registry_v1` in `experiments/LAB-001-market-loom/gdelt_broad_pool_policy.json` before broad GDELT coverage inspection. The raw pool is every FNSPID ticker with at least 500 articles in 2018-2020. Automatic issuer-name evidence must come from repeated company-name text immediately before an explicit same-ticker parenthetical marker in development-period FNSPID titles. Automatic aliases are fail-closed: fund/ETF/index/trust-like identities are rejected; numeric names are not truncated; disjoint supported name families fail as possible identity shifts; substantive root extensions, subsidiaries, and former names are not auto-promoted; normalized collisions are disabled; automatic single-token aliases do not produce surface/org matches; automatic multiword aliases use normalized title/decoded-URL boundaries and exact normalized organization matches. The ten D-014/D-016 pilot issuers retain their existing hand-reviewed guards. This registry is development-anchor feasibility identity, not a final ticker-to-CIK freeze.
**Reason:** The policy was finalized using FNSPID 2018-2020 evidence only, before the first broad GDELT qualification scan. FNSPID produced 889 raw >=500-article candidates; the frozen safety policy retained 632 registry-eligible candidates. Pre-coverage QA fixed a numeric-token truncation defect, tightened same-family handling to equal non-corporate roots, and disabled automatic single-token surface matching. No 2021/2023 GDELT density, model performance, or future market outcomes influenced the pool or aliases.

## D-018 — GDELT 100-issuer scalability fails under D-016/D-017
**Date:** 2026-10-01
**Decision:** The D-016 GDELT path cannot support the intended 100-issuer LAB-001 universe under the pre-coverage D-017 registry and must remain in S10 with status `redesign_required`. The broad development-only run requested the same 96 D-016 bins, found the same 91 available bins, and qualified only GOOG, DIS, BA, WMT, WFC, GS, and AAL (7 / 632). Do not relax D-016 gates, broaden D-017 aliases, add post-hoc name mappings, run broad later-period drift, or prepare a GDELT source-pin proposal to manufacture feasibility. Any continuation requires an explicit source/universe redesign declared before new evidence is inspected. Protocol v1.1 and S20 remain unauthorized.
**Reason:** The failure is structural rather than a near-threshold count: 304 candidates have zero included development rows; 568 fail all seven recorded gates; 622 fail active-bin fraction and 622 fail the 24-source requirement. Only 10 candidates pass active-bin fraction individually and only 10 pass total-source count individually. The ten original pilot issuers reproduce their D-016 metrics exactly in the broad run, ruling out a matcher-regression explanation. Because the >=100 development condition fails, no broad 2021/2023 drift validation was run. The default redesign objective is to preserve the intended 100-issuer scope and screen a replacement/complement source under a newly frozen development-only plan; changing universe size is a separate material redesign that must be justified independently of the observed count of seven.

## D-019 — Freeze development-only replacement/complement source-screen contract
**Date:** 2026-10-01
**Decision:** Freeze `experiments/LAB-001-market-loom/source_screen_plan.json` and its explanatory companion `S10_SOURCE_SCREEN_PLAN.md` before inspecting any new candidate-source coverage. Preserve the intended 100-issuer scope. Candidate replacement/complement architectures must pass predeclared 2018-2020 chronology, causal-clock/provenance, independent source-identity, commercial-use, scalable issuer-association, cross-source deduplication (for complements), and deterministic missing-data gates. Broad feasibility is tested only against the frozen 889-candidate FNSPID development pool, with name-based association limited to the unchanged D-017 registry and source-native stable identifiers allowed only for members of that same raw pool. After the architecture chronology gate, at least 100 issuers must pass the unchanged D-016 recurring multi-source viability floors. 2021-2023 evidence, target outcomes, market outcomes, and model/benchmark performance have zero source-selection effect.
**Reason:** D-018 demonstrates that the direct GDELT path is structurally incapable of supporting the intended universe under its frozen contract. A source redesign must therefore be protected from post-hoc source, mapping, deduplication, or threshold choices. The new contract fixes admissible source classes and evidence semantics before new coverage is observed, preserves a common development-only candidate pool for comparability, and makes source feasibility fail closed rather than allowing later-period or benchmark evidence to rescue an inadequate architecture.


## D-020 — Documentation gate advances Tiingo to development-only schema probe
**Date:** 2026-10-01
**Decision:** Under the frozen D-019 source-screen plan, complete the documentation/terms gate without inspecting any new candidate-source article or issuer coverage. Advance Tiingo News API only to the development-only schema/provenance-probe stage, using documented crawlDate as the candidate available_at_utc clock and the unchanged D-017 title matcher for source-screen issuer association. Hold Finnhub Company News because the reviewed public documentation does not define its datetime ingestion/fallback semantics sufficiently for the frozen causal-clock gate. Hold NewsAPI.ai/Event Registry because the reviewed public documentation leaves both causal timestamp semantics and paid commercial-use/internal-processing terms insufficiently explicit. Reject NewsCatcher as a standalone replacement because its documented archive begins in January 2019 and therefore cannot satisfy the required 2018-2020 chronology. No candidate may proceed to broad coverage from this decision.
**Reason:** D-019 requires chronology, clock/provenance, source identity, commercial-use, and scalable issuer-association semantics to be screened before data coverage. Tiingo uniquely clears those documentation gates in principle because it separately documents crawlDate as the UTC time a story is added to its database, preserves a source-domain field, provides long historical news access under commercial/institutional products, and requires business users to operate under commercial terms. The next Tiingo evidence step is blocked until an authorized historical-news credential/entitlement exists locally; no credential may be invented or bypassed.


## D-021 - Free source access is mandatory for LAB-001 experimental screening
**Date:** 2026-10-01
**Decision:** At the owner's direction, supersede D-019 for all future source-screen work with experiments/LAB-001-market-loom/source_screen_plan_v2.json. The LAB-001 experimental source/API/license path must now cost $0 for all access needed to acquire and reproduce the required 2018-2020 development evidence. Paid subscriptions, paid API plans, historical-data add-ons, enterprise/institutional entitlements, per-call/data-license fees, free trials, temporary credits, sales evaluation access, one-off vendor exceptions, or payment commitments do not qualify. The existing commercial-use/license gate remains in force, so a source must be both free for the experiment and legally suitable under the existing commercial-use requirement. The 100-issuer target, D-016 viability floors, D-017 identity protections, chronology, causal-clock, source-identity, deduplication, missing-data, and no-later-period/no-model-selection rules remain unchanged.
**Reason:** The owner explicitly added a cost constraint for the experimental field before any new candidate-source coverage was inspected. This is a material S10 redesign and is therefore recorded as a new frozen plan rather than silently editing D-019. Under the new gate, the D-020 Tiingo advancement is superseded because the required 2018-2020 historical news access depends on paid commercial/institutional entitlement; no Tiingo data probe or purchase is authorized for LAB-001 under v2.

## D-022 - D-021 free-source documentation screen yields no admissible architecture
**Date:** 2026-10-01
**Decision:** Complete the D-021 source-screen v2 documentation/terms gate without acquiring any new candidate-source records or inspecting issuer coverage. No reviewed replacement source passes every frozen hard gate, and no admissible complement architecture is available. GDELT remains documentation-compatible with the $0/commercial-use requirements but its unchanged direct architecture remains an immutable D-018 failure; it may not be rescued by lower D-016 thresholds or broader D-017 aliases, and this screen identified no second component that independently clears the D-021 gates. Therefore no candidate is authorized for a D-016-calendar schema/provenance probe, parser/association freeze, or broad coverage. Record this as an S10 design failure while retaining state `S10 — LAB_READY` with status `redesign_required`.
**Reason:** The v2 documentation screen rejected paid historical/API paths, NonCommercial/research-only paths, archives whose commercial rights are materially ambiguous, and paths that are not reproducibly reacquirable at $0. In particular, the original NELA corpora were documented as formerly CC0 but are now de-accessioned, while the available derivative is NonCommercial; Common Crawl/CC-News does not grant the required third-party publisher commercial rights; and commercial news APIs with adequate history require paid tiers. The failure occurs before data probing, so no 2021-2023 evidence, target/model outcomes, coverage counts, or benchmark metrics influenced the decision. Any material continuation requires another explicit S10 owner/design decision rather than payment, threshold relaxation, post-hoc alias expansion, or silent protocol change.

## D-023 - Owner retains D-021 constraints; follow-up free-source screen yields no authorized probe
**Date:** 2026-10-01
**Decision:** At the owner's direction, retain the D-021 source-screen v2 contract unchanged: required source/API/license access remains $0, commercial-use suitability remains mandatory, the intended universe remains 100 issuers, and D-016/D-017 rules remain unchanged. Under that same frozen contract, a documentation-only follow-up screened four genuinely new candidate paths: Cline Center Global News Index/Archer, ICEWS Coded Event Data, POLECAT Weekly Event Data, and Wikinews structured source citations. None is authorized for a schema/provenance probe or broad coverage.
**Reason:** GNI/Archer has unusually strong chronology and metadata shape but current access is permission/eligibility-gated and public documentation does not establish reproducible $0 access plus the required commercial automated-use permission for the full workflow. ICEWS lacks a documented publication/first-observed causal timestamp and news-item title/URL shape. POLECAT's EventDate is an inferred real-world event-occurrence date rather than an admissible publication/availability clock. Wikinews source citations preserve publisher/title/URL/date metadata under commercially reusable content terms, but the cited-source date lacks the documented time-of-day/first-observed semantics required by the frozen 15-minute clock. No candidate-source records or issuer coverage were acquired or inspected; D-022's S10 design failure therefore persists.

## D-024 - Second same-contract free-source follow-up yields no authorized probe
**Date:** 2026-10-01
**Decision:** Keep D-021 unchanged and reject seven additional documentation-level candidates/architectures before data access: ReliefWeb API, NewsData.io, GNews API, World News API, Webz.io News API, Perigon News API, and a federated open-headline architecture using ABC/Times of India/HuffPost. None is authorized for a schema/provenance probe or broad coverage.
**Reason:** ReliefWeb has strong free historical provenance but does not explicitly grant the required commercial rights over partner-contributed copyrighted material. NewsData.io, GNews, World News API, Webz.io, and Perigon fail the $0/reproducible-history and/or commercial-use/chronology gates because the required historical access is paid, credit-based, non-commercial, absent, or too recent. The ABC/Times of India/HuffPost open federation has acceptable open-access characteristics but only day-level publication fields, which cannot satisfy the frozen 15-minute publication/first-observed causal clock. No candidate records or issuer coverage were acquired; D-016/D-017 rules and the 100-issuer target remain unchanged.

## D-025 - Third same-contract free-source follow-up yields no authorized probe
**Date:** 2026-10-01
**Decision:** Keep D-021 unchanged and reject four additional documentation-level paths before data access: Europe Media Monitor (EMM), the WCEP multi-document summarization dataset, EventKG, and the NOW Corpus. None is authorized for a schema/provenance probe or broad coverage.
**Reason:** EMM has strong multi-source metadata and EU-licensed derived metadata, but its own format documentation says article-title permission may need to be obtained from the respective publishers and the reviewed open artifact does not establish a general reproducible 2018-2020 archive. WCEP reconstructs third-party publisher articles through the Internet Archive/Common Crawl, so commercial rights and per-article causal timestamps are not established. EventKG is CC BY but models real-world event times rather than news publication/availability times and is not an article stream. NOW has broad 2010-present news coverage but the complete downloadable archive is a paid product built from copyrighted third-party publisher material. No candidate records or issuer coverage were acquired; D-016/D-017 rules and the 100-issuer target remain unchanged.

## D-026 - Open-license original-publisher follow-up yields no authorized complement
**Date:** 2026-10-01
**Decision:** Keep D-021 unchanged and reject four additional original-publisher/open-license components before data access: The Conversation, Global Voices, Mongabay, and Horizon Magazine. None is authorized for a schema/provenance probe, a GDELT complement, or broad coverage.
**Reason:** The Conversation's public republication guidance prohibits systematic republication and says commercial non-journalism usage may require fees, so automated bulk internal historical processing is not explicitly a qualifying $0 path. Global Voices, Mongabay, and Horizon provide substantially stronger reuse rights, but the reviewed documentation does not establish a historical time-of-day original-publication or first-observed clock across 2018-2020 that can be frozen as `available_at_utc`; date-only or undocumented page metadata cannot be promoted to the 15-minute causal clock. No candidate records or issuer coverage were acquired, and D-016/D-017 plus the 100-issuer target remain unchanged.
