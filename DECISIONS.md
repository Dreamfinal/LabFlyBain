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

## D-027 - Wikinews federation passes documentation gate to schema/provenance probe only
**Date:** 2026-10-01
**Decision:** Keep D-021 unchanged and advance one genuinely new architecture, `wikimedia-wikinews-language-edition-federation`, only to the development-only schema/provenance-probe stage. The architecture uses Wikimedia MediaWiki History metadata for the 26 officially listed Wikinews language editions. Candidate `available_at_utc` is the provider-recorded first-revision event timestamp, historical page title is the headline candidate, `wiki_db` is the candidate editorial-origin source identity, and `wiki_db + page_id + revision_id` supplies stable provenance. Issuer association remains the unchanged D-017 title/alias registry. No issuer matching, coverage counting, parser/dedup freeze, broad coverage, source pin, protocol v1.1, or S20 is authorized by this decision.
**Reason:** Unlike prior candidates, Wikimedia documents a reproducible $0 full-history dump path, exact UTC revision timestamps, historical page titles, stable page/revision identifiers, and a Wikinews text license that permits commercial reuse with attribution for the 2018-2020 period. The official distribution list contains 26 Wikinews editions, so the architecture does not fail the D-016 24-source floor by source-identity cardinality alone. Translation/repost independence is still unresolved and must be probed/frozen fail-closed before any broad coverage; the candidate remains an S10 feasibility path, not a pinned source.

## D-028 - Wikinews federation schema/provenance probe fails historical cross-edition dedup
**Date:** 2026-10-01
**Decision:** The D-027 `wikimedia-wikinews-language-edition-federation` does not advance beyond the authorized development-only schema/provenance probe. Public MediaWiki History access, the provider-recorded first-revision clock, historical title, and stable wiki/page/revision provenance are workable, but provider-native metadata does not provide effective-dated historical cross-edition relations sufficient to freeze the required translation/repost dedup and source-identity rule before issuer coverage. Do not run D-017 issuer matching or broad coverage for this candidate.
**Reason:** All 26 candidate edition dump paths are accessible for the 2026-08 full-history snapshot with an explicit User-Agent, and actual English/Thai dump rows expose the required 78-field schema. English 2018 first-revision samples support `event_timestamp == page_first_edit_timestamp` with stable page/revision ids. However, the provider `langlinks` table contains only `ll_from`, `ll_lang`, and `ll_title` and has no timestamp/effective-period history; the MediaWiki History schema likewise contains no historical langlink relation. Therefore absence of a current langlink cannot establish that two 2018-2020 pages were independent rather than translations/reposts. Because the architecture needs language editions to supply independent-source diversity, proceeding would risk manufacturing the D-016 distinct-source count. The failure occurs before issuer matching, coverage, later-period evidence, or benchmark work.

## D-029 - Redesign LAB-001 as a POC-first free investment-news experiment
**Date:** 2026-10-01
**Decision:** At the owner's direction, supersede D-021 for all future LAB-001 proof-of-concept source selection with `experiments/LAB-001-market-loom/poc_redesign_plan_v3.json`. The POC has only two owner source-selection hard gates: (1) the stream is deterministically investment-related and (2) all mandatory source/API/license access costs $0. Production-like requirements including exactly 100 issuers, the mandatory 2018-2020 source-screen chronology, D-016 viability floors, D-017 broad-registry scalability, the 24-distinct-source floor, production-commercial suitability, perfect original-source identity, and historically complete translation/repost deduplication are no longer POC source-selection hard gates. Source terms must still be obeyed. Preserve D-012 through D-028 as immutable audit evidence under their original contracts.
**Implementation choice:** Use the existing GDELT GKG observation stream as the initial POC source rather than resuming open-ended source discovery. Reuse the original ten D-014/D-016 pilot issuers unchanged (INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, MU) and the existing hand-reviewed D-014 PAGE_TITLE/decoded-URL surface rule as the deterministic investment-news relevance rule. Use GDELT's already-supported 15-minute observation timestamp as the candidate causal clock. Do not shrink the pilot set to the seven D-018 qualifiers after the fact.
**Reason:** The prior source-screen effort became a production-data-qualification project before testing the FlyBrain hypothesis. GDELT already satisfies the owner's two POC source gates and has usable temporal instrumentation; D-018 only showed that the old 100-issuer D-016/D-017 architecture was infeasible. The new POC asks a narrower question: whether Code, Fly/Fly-inspired, LLM, or Hybrid routing can produce a useful Cost-Time-Quality tradeoff on a small free investment-news stream. Protocol v2 must still freeze the simplified feature schema, labels, chronological splits, competitors, metrics, fairness/leakage rules, and numeric stop/continue criteria before S20 or benchmarking.

## D-030 - Lock LAB-001 POC protocol v2 and advance to S20
**Date:** 2026-10-01
**Decision:** Lock `experiments/LAB-001-market-loom/PROTOCOL_V2.md` and `frozen_config_v2.json` as LAB-001 protocol v2.0 POC under D-029 and advance the lab from S10 to S20 — EXPERIMENT_LOCKED. The protocol freezes the GDELT 15-minute observation stream, fixed ten-issuer universe, D-014 investment-news surface rule, 2018/2019/2020 chronological splits, SEC current-report anchors with a BABA 6-K exception, observable-target and deterministic matched-negative episode rules, six-feature causal schema, CODE/LLM/FLY/Hybrid comparators, Cost-Time-Quality metrics, leakage/fairness rules, holdout sufficiency gate, and numeric continuation/kill criteria.
**Reason:** D-029 intentionally reduced the source-selection problem to a POC. Protocol v2 now satisfies the S10 exit requirements without reintroducing the old 100-issuer production-like gates. The next work is implementation/acquisition only. Automated SEC acquisition remains operationally blocked until the owner supplies a real contact email in `SEC_USER_AGENT`; no identity may be invented. That blocker does not reopen source selection or authorize benchmark work.

## D-031 - Freeze Protocol v2 implementation semantics before episode acquisition
**Date:** 2026-10-01
**Decision:** Freeze `experiments/LAB-001-market-loom/implementation_config_v2.json` and `IMPLEMENTATION_SPEC_V2.md` before SEC episode acquisition or benchmark-manifest selection. Protocol v2 feature construction uses an eight-bin (120-minute) causal source warm-up before the first emitted episode tick; exact GDELT duplicate identity is `sha256(source|url|PAGE_TITLE)` without the observation stamp; any missing required source bin fails the episode closed rather than becoming zero or being shifted. Observable positives are walked in the already-frozen hash order and are admitted only when a deterministic matched negative is available. Negative candidates are generated at +/-1 through 26 weekly offsets from the 15-minute-floored positive anchor, constrained so the complete warm-up plus episode source window remains in the same split, then evaluated in `sha256(CIK|anchor)` order against the frozen 24-hour target-distance, complete-source, and active-news requirements.
**Reason:** Protocol v2 intentionally specifies the scientific experiment without every low-level acquisition tie-break. Freezing these deterministic semantics before SEC event acquisition prevents episode availability, sparse-source behavior, or later holdout evidence from influencing warm-up, missing-data, exact-dedup, or negative-selection choices. A development-only GOOG smoke run against pre-existing GDELT cache confirms the loader and six-feature builder operate on real provider files without SEC access, training, tuning, benchmarking, or holdout inspection.

## D-032 - Complete offline S20 orchestration; live dataset build remains gated only by SEC contact identity
**Date:** 2026-10-01
**Decision:** Add a dedicated Protocol v2 S20 orchestration layer (`poc_pipeline_v2.py` + `poc_cli_v2.py`) that can acquire frozen SEC target candidates, build deterministic GDELT positive/negative episode pairs, verify selected SEC complete-submission acceptance timestamps, materialize development-scaled six-feature files, and run dataset-integrity checks. The CLI intentionally exposes no training or benchmark command. `build-all` executes only dataset construction/integrity stages and must fail closed when `SEC_USER_AGENT` lacks a real contact email, when required GDELT files are unavailable, when selected SEC header verification is incomplete, or when dataset integrity fails.
**Reason:** D-031 completed the local feature/episode primitives but the session should not require more code work after the owner supplies the SEC identity. Freezing and testing the orchestration before live SEC acquisition prevents later episode availability or holdout evidence from changing acquisition, pairing, verification, scaling, or integrity behavior. Synthetic SEC/GDELT fixtures verify domestic 8-K, BABA 6-K, deterministic pairing, selected-positive acceptance verification, feature materialization, and integrity validation without network access or model evidence.

## D-033 - Checkpoint live SEC acquisition and make episode construction resumable
**Date:** 2026-10-01
**Decision:** Treat the live SEC acquisition stage as complete and checkpointed under the owner-supplied truthful SEC requester/contact identity. Preserve the resulting `poc-v2-sec-sources.json` and `poc-v2-sec-targets.json` manifests; the requester email itself is not written to repository config or manifests. The SEC target manifest contains 302 official current-report candidates across the frozen 2018/2019/2020 splits (84 development, 113 tuning, 105 holdout). The first monolithic GDELT episode-construction attempt was terminated before a final episode plan was written after tool/session instability; no paired episode plan or model evidence from that failed run is authoritative.
**Decision:** Episode construction is now transport-resumable without changing Protocol v2 scientific semantics. Missing GDELT files may be fetched with bounded transport concurrency (maximum 4 workers by default), while manifest order, tick semantics, D-014 matching, exact dedup, missing-bin handling, positive ordering, negative schedule, and hash selection remain unchanged. `build-episodes` checkpoints one deterministic shard per split × issuer, keyed to the frozen config and SEC target-manifest hashes, and resumes completed shards after interruption before merging the final episode plan.
**Reason:** The previous all-in-one episode build required thousands of 15-minute GDELT files and exceeded a practical single-session execution window. Sharding and bounded download concurrency change only persistence/transport behavior, not which evidence is eligible or how episodes are selected. Full tests pass after the resume fix.

## D-034 - Add local GDELT sidecar indexing to remove repeated ZIP parsing
**Date:** 2026-10-01
**Decision:** Preserve all D-033 scientific and episode-selection semantics, but optimize local GDELT transport/parsing by building one ignored sidecar POC index per cached 15-minute GKG ZIP. Each sidecar records the archive hash/size and the frozen D-014 surface-matched records for all ten POC issuers. Episode construction reads the sidecar on subsequent accesses instead of reparsing the same large ZIP per ticker/candidate. Progress callbacks report target and negative-candidate scans so long-running shards no longer appear silent.
**Reason:** The interrupted/resumed build revealed a performance bottleneck unrelated to the experiment: 4,660 cached GKG ZIP files occupied about 49 GB and repeated parsing of the same ~10 MB archives dominated runtime. Sidecar indexing changes only local reuse of already-frozen source records; it does not change timestamps, issuer matching, dedup identity, missing-bin semantics, episode ordering, pair selection, or any benchmark rule.

## D-035 - Correct LAB-001 back to stream-first signal discovery and return to S10
**Date:** 2026-10-01
**Decision:** The owner clarifies that LAB-001 is not primarily an SEC-event detector. Its business role is to continuously scan broad free investment-information streams (news, social/community, and official/primary sources), cheaply detect emergent signal, and route only promising candidates to expensive semantic/editorial AI for investigation and possible article writing. Protocol v2 is therefore invalidated for future benchmark execution and preserved as audit/reusable infrastructure only because its target-conditioned SEC episode construction asks the wrong scientific question.
**Decision:** Transition LAB-001 from S20 back to S10 with status `redesign_required_signal_discovery`. SEC events must not select what the detector is allowed to inspect, cap the positive sampling frame, or define the primary candidate universe. The 302 already acquired SEC current-report candidates remain valid hidden auxiliary evaluation anchors only. Existing GDELT cache, D-014 matcher, sidecar index, and acquisition/feature infrastructure may be reused where compatible, but mass GDELT acquisition solely to complete the invalidated Protocol v2 episode plan must stop.
**Reason:** The intended FlyBrain value proposition is attention allocation before expensive reasoning: observe the stream first, notice unusual/emerging activity without knowing future labels, and escalate only the regions likely to contain a worthwhile investment story. Conditioning the experiment on known SEC events lets the benchmark preselect where to look and risks measuring event recognition rather than independent signal discovery. Protocol v3 must freeze stream-first candidate construction, bounded free source mix, independent hidden editorial-worthiness/reference labeling, Code/Fly/LLM-everything/Code→LLM/Fly→LLM comparators, and Cost-Time-Quality/leakage/stop criteria before re-entering S20.


## D-036 — Freeze Protocol v3 stream-first routing contract
**Date:** 2026-10-02
**Decision:** Freeze `experiments/LAB-001-market-loom/PROTOCOL_V3.md` and `frozen_config_v3.json` as the LAB-001 scientific contract and transition from S10 to S20. The candidate universe is the deterministic ten-issuer × 15-minute tick grid; no hidden label, SEC event, detector output, future market outcome, or future source record may create/select candidate ticks.
**Decision:** Use GDELT as the news leg, a prospective first-observed Hacker News official-API collector as the bounded community leg, and preserve the 302 SEC current-report candidates as hidden auxiliary evaluation anchors only. Historical HN current-state snapshots are not authorized as causal replay; score/rank/descendant fields are prohibited detector inputs. Stocktwits is not selected because new API registrations are closed; Bluesky Jetstream is deferred as a larger fallback acquisition surface. No further open-ended social-source search is authorized for v3.
**Decision:** Freeze a 28-day prospective epoch after an excluded 24-hour shakedown: development days 1–10, tuning 11–18, holdout 19–28, with no post-hoc date replacement or extension. Freeze the 12 causal features, IGNORE/WATCH/ROUTE outputs, Code CUSUM/HGB/Code-Strong, connectome-constrained FLY-BIO, LLM-everything, Code→LLM, and Fly→LLM comparators.
**Decision:** Freeze independent reference construction over every entity-day (280 review units) using two blind high-reasoning GPT-5.6 Sol passes plus adjudication on defined disagreements. Detector outputs, SEC anchors, and market prices/returns are hidden from reference judges. Holdout reference labels remain unavailable to training/tuning.
**Decision:** Freeze Cost-Time-Quality metrics, source-integrity/sufficiency gates, operating-point selection, continuation thresholds, and kill/inconclusive rules in Protocol v3. S20 authorizes implementation/acquisition only; no training, tuning, benchmark, holdout performance inspection, or FlyBrain verdict.
**Checkpoint repair:** Startup found six untracked Protocol-v2 outputs written after the D-035 checkpoint. No v2 process remained active. Their hashes/timestamps were recorded and the files were moved without deletion to ignored local quarantine `artifacts/local/quarantine/post-d035-v2-artifacts-2026-10-02`. They are non-authoritative and were not used to design or evaluate Protocol v3.
**Reason:** D-035 requires a stream-first test of attention allocation rather than an answer-key-conditioned SEC detector. Protocol v3 now freezes the field of view, source roles, blind reference, competitors, causality, fairness, and numeric business gates before any new experiment implementation.


## D-037 — Freeze Protocol v3 S20 implementation contract and collection harness
**Date:** 2026-10-02
**Decision:** Freeze `experiments/LAB-001-market-loom/IMPLEMENTATION_SPEC_V3.md` and `implementation_config_v3.json` before any Protocol-v3 scientific collection. They pin the prospective HN baseline/cursor semantics, immutable first-observed SQLite schema, D-014-compatible HN issuer association, Protocol-v3 GDELT sidecars, exact-dedup/content versus provenance feature views, 24-hour/96-bin feature warm-up, blind-reference firewall, shakedown gates, and S20 CLI boundary.
**Decision:** Implement `stream_v3.py`, `hn_v3.py`, `reference_v3.py`, `poc_pipeline_v3.py`, and `poc_cli_v3.py`. The S20 CLI exposes collection/integrity commands only and deliberately contains no training, tuning, threshold-selection, benchmark, or holdout-performance command.
**Decision:** Preserve two causal feature views. The content view exact-deduplicates canonical text for mention/growth/news/community counts and near-duplicate clustering. The provenance view retains every causal matched record for unique-origin breadth, cross-leg presence, active-tick status, and silence-bin status. This prevents verbatim reposts from inflating content volume without erasing evidence that a new source/platform observed the story.
**Decision:** The HN store must initialize at current `maxitem` with zero historical backfill. A poll fetches every newly allocated id up to the new max, fails closed if a single gap exceeds 5,000 ids, retries null holes for 10 minutes, never persists score/descendants/rank as causal fields, and never overwrites a first-observed payload. Scientific/shakedown collection has not started at this checkpoint; no HN cursor has been initialized.
**Decision:** Feature calculation requires 96 prior 15-minute bins because Protocol v3 includes novelty/silence over 24 hours. The excluded 24-hour shakedown may seed the first scientific feature state, but shakedown ticks/labels/results are not scientific evidence. Scaling remains unauthorized in S20.
**Evidence:** Unit suite passes 150/150 after the implementation work. `poc_cli_v3 check-integrity` passes with protocol/config pins intact and no HN scientific store initialized. A live non-persistent HN probe returned an available current item with only the frozen sanitized causal keys, and a cached historical GDELT one-bin smoke successfully built/read the v3 sidecar and returned matched records. No training/tuning/benchmark/holdout performance inspection occurred.
**Reason:** D-036 froze the scientific question; D-037 makes the collection/replay implementation deterministic before any prospective scientific stream begins, while preserving the no-label/no-future-information boundary.


## D-038 — Add resume-safe foreground shakedown supervisor before prospective start
**Date:** 2026-10-02
**Decision:** Add an operational wrapper for the already-frozen D-037 S20 collector without changing Protocol-v3 scientific semantics. The wrapper is foreground-only, never daemonizes, never freezes T0, and never resets the HN cursor or shakedown start marker on resume.
**Decision:** `src/labflybain/shakedown_supervisor_v3.py` anchors the 24-hour shakedown start to the immutable HN initialization timestamp, persists local ignored state under `artifacts/local/stream-v3/shakedown-state.json`, resumes the same start/target after process interruption, keeps HN polling and GDELT refresh accounting, and runs the existing D-037 shakedown gate only after the original 24-hour target is reached.
**Decision:** `scripts/run_protocol_v3_shakedown.ps1` is the canonical manual foreground launcher. It requires a clean working tree, `local HEAD == origin/main`, and D-037 before it may initialize the zero-backfill HN cursor. If interrupted, rerunning the same launcher resumes rather than restarting the scientific clock.
**Evidence:** Full unittest suite passes 154/154 after adding supervisor coverage. No HN cursor, shakedown marker, or collection epoch was created while implementing D-038.
**Reason:** The frozen gate allows at most 60 consecutive minutes without successful HN polling. A resume-safe foreground wrapper reduces accidental restart/reset risk while respecting the requirement that ChatGPT itself not claim asynchronous/background execution.


## D-039 — Stop prospective HN from blocking the first LAB-001 result
**Date:** 2026-10-02
**Decision:** Owner directs LAB-001 to prioritize getting a real experimental result now using historical news. The prospective Hacker News/social leg, 24-hour shakedown, and 28-day live epoch are deferred to Phase B and must not block the core Fly-vs-Code POC.
**Decision:** Return the active scientific contract from S20 to S10 because removing the mandatory community leg and replacing prospective chronology with historical replay materially changes source mix, chronology, feature schema, and evaluation scope.
**Reason:** The project has spent too long preparing infrastructure without producing a FlyBrain experimental result. Historical GDELT already supports causal 15-minute replay and is sufficient to test the core cheap-attention hypothesis first.

## D-040 — Freeze Protocol v3.1 historical-core POC and return to S20
**Date:** 2026-10-02
**Decision:** Freeze `PROTOCOL_V3_1_HISTORICAL_CORE.md` and `frozen_config_v3_1_historical_core.json` as the active LAB-001 contract and return to S20 immediately.
**Decision:** Use GDELT only for Phase A, the fixed ten issuers, and three 8-hour UTC replay windows selected solely by existing cache coverage before inspecting news content, editorial labels, or detector outputs: 2018-10-17 development, 2019-08-21 tuning, and 2020-02-18 holdout. Each split contains 32 unconditional 15-minute ticks per issuer, 320 entity-ticks, and uses eight 15-minute warm-up bins.
**Decision:** Freeze the six already-tested causal temporal features from Protocol v2, blind issuer-window editorial reference labels, Code/Fly/LLM-everything/Code→LLM/Fly→LLM comparators, simplified POC gates, and strict no-SEC/no-future/no-posthoc-window-selection rules.
**Decision:** Hacker News/social validation is Phase B only and does not block this historical core POC.
**Reason:** This is the smallest credible stream-first test that can begin immediately with old news while still answering the business question: can Fly cheaply find where expensive editorial attention should go better than strong code?


## D-041 — Historical core dataset passes S20 gate; advance to S30
**Date:** 2026-10-02
**Decision:** Protocol v3.1 historical-core data construction completed with all 120 frozen GDELT source bins available, 30 feature files, 960 unconditional issuer×15-minute feature rows, a development-only scaler, and 30 detector-independent reference bundles.
**Evidence:** `historical-core-v3-1-dataset.json` validates with 0 errors: 120 source bins, 30 feature files, 960 feature rows, and 30 reference units. No detector output, SEC selection, market outcome, model training, or benchmark result was used in construction.
**Decision:** Transition LAB-001 from S20 — EXPERIMENT_LOCKED to S30 — DATA_READY. S30 work is blind reference labeling and split/label integrity validation only. Detector outputs remain unopened until reference labeling is frozen.
**Reason:** The reproducible historical dataset/schema required by the S20 exit gate now exists, so continuing to call this preparation would delay the actual experiment without adding scientific value.


## D-042 — Freeze blind historical reference labels and advance to S40
**Date:** 2026-10-02
**Decision:** Freeze `historical-core-v3-1-reference-labels.json` as the detector-independent editorial reference for Protocol v3.1. All 30 issuer-window units are covered, including zero-story units.
**Evidence:** Blind review produced 12 development stories across 4 issuers, 17 tuning stories across 7 issuers, and 13 holdout stories across 7 issuers. Holdout sufficiency passes the frozen >=6 stories / >=3 issuers gate. Label validation reports zero schema/chronology/leakage errors.
**Decision:** Transition LAB-001 from S30 — DATA_READY to S40 — BASELINES_READY work. Strong Code may now be trained on development and selected/tuned on tuning. Holdout detector performance remains unopened.
**Reason:** Dataset, chronology, blind labels, split coverage, and holdout sufficiency are now frozen before detector outcomes, satisfying the S30 exit gate.


## D-043 — Freeze strong Code baseline and FlyWire v783 LPLC2→GF manifest; advance to S50
**Date:** 2026-10-02
**Decision:** Freeze `historical-core-v3-1-code-baseline.json` as the Protocol-v3.1 strong classical baseline selected using development/tuning only. Holdout rows were not loaded or inspected.
**Evidence:** CODE-CUSUM and CODE-HGB both achieved 1.00 tuning reference-story recall on 17 stories. CODE-CUSUM was selected as CODE-STRONG because it required only 80/320 routed ticks (25.0%) versus HGB 172/320 (53.75%) at the same recall. CODE-CUSUM tuning active-route fraction was 0.3587 with 9 reference-negative routes; measured p95 local decision latency was ~0.00095 ms/tick in the local timing loop.
**Decision:** Freeze `flywire-v783-lplc2-gf.json` before Fly tuning. The pinned FlyWire FAFB v783 derivative contains 210 LPLC2 neurons, 127 with direct DNp01/Giant-Fiber edges, 127 direct edges, and 1,177 signed synapses; all direct edges are excitatory. The two DNp01 targets receive 495 and 682 synapses (relative fractions 0.4205607477 and 0.5794392523). The source reference repo commit and binary SHA-256 hashes are pinned in the manifest.
**Decision:** Transition LAB-001 from S40 — BASELINES_READY to S50 — FLY_READY work. Fly implementation/tuning may use development/tuning only; topology and per-neuron connectivity are not learned from market labels.
**Reason:** A serious classical baseline and reproducible biological topology constraint now exist before any Fly fitting, satisfying the S40 exit gate.


## D-044 — Freeze FLY-BIO tuning operating point; advance to S60
**Date:** 2026-10-02
**Decision:** Freeze `FLY_SPEC_V3_1.md`, the pinned FlyWire v783 LPLC2→DNp01 topology manifest, and `historical-core-v3-1-fly-freeze.json` before holdout access.
**Evidence:** On tuning only, FLY-BIO achieved 1.00 reference-story recall on all 17 stories and routed 59/320 ticks (18.4375%; active-route fraction 0.2646), versus frozen CODE-STRONG's 80/320 ticks (25.0%; active-route fraction 0.3587) at the same 1.00 story recall. FLY-BIO had 13 reference-negative routes versus Code's 9. Measured local p95 decision latency was ~0.0050 ms/tick versus Code ~0.00095 ms/tick. Holdout rows were not loaded.
**Decision:** Freeze global Fly parameters: excitatory gain 0.5, inhibitory gain 2.0, state decay 0.0, normalization constant 0.5, ROUTE threshold 0.5, WATCH threshold 0.25. No per-issuer parameters and no market-trained topology.
**Decision:** Transition LAB-001 from S50 — FLY_READY to S60 — BENCHMARK_READY work. S60 may validate equivalent inputs/instrumentation only; holdout performance remains unopened until S70.
**Reason:** The Fly path is reproducible, biologically constrained, globally tuned on tuning only, and frozen before holdout.


## D-045 — Benchmark fairness gate passes; advance to S70
**Date:** 2026-10-02
**Decision:** Freeze `BENCHMARK_SPEC_V3_1.md` and `historical-core-v3-1-benchmark-ready.json` after a tuning-only dry run. Dataset, blind labels, CODE-STRONG, and FLY-BIO hashes exactly match their frozen pins.
**Evidence:** Both systems consume 320 tuning rows across the same 10 issuers, six scaled causal features, identical tick timestamps/active gating, and each produces a 320-row route mask. The dry run reports zero errors and explicitly records `holdout_loaded=false` and `holdout_performance_inspected=false`.
**Decision:** Transition LAB-001 from S60 — BENCHMARK_READY to S70 — RUNNING. The frozen local cheap-detector holdout tranche may now execute exactly once without retuning.
**Boundary:** This local tranche compares CODE-STRONG and FLY-BIO only. Semantic LLM-everything / Code→LLM / Fly→LLM remains pending; therefore the local tranche cannot by itself authorize the final FlyBrain business verdict.


## D-046 — First real LAB-001 holdout result: local cheap-detector tranche complete
**Date:** 2026-10-02
**Decision:** Preserve `results/historical-core-v3-1-local-holdout.json` as the first frozen holdout execution of Protocol v3.1. No Code/Fly parameter changed after holdout access.
**Measured holdout evidence:** 320 issuer×ticks, 218 active ticks, 13 frozen reference stories across 10 issuers. CODE-STRONG recalled 12/13 stories (0.9231) and 8/9 WRITE stories (0.8889), routing 88 ticks (27.5% of all ticks; 40.37% of active ticks) with 38 reference-negative routes. FLY-BIO recalled 13/13 stories and 9/9 WRITE stories, routing 67 ticks (20.94% of all ticks; 30.73% of active ticks) with 27 reference-negative routes.
**Measured tradeoff:** FLY-BIO used 21 fewer routes than CODE-STRONG, a 23.86% route reduction, while holdout story recall was +7.69 percentage points. FLY-BIO p95 local decision latency was ~0.00197 ms/tick versus Code ~0.00040 ms/tick (~4.95× slower), so Code remains materially faster in local compute even though both are tiny in absolute latency.
**Gate:** The frozen local Fly quality floor passes (Fly recall >=0.70 and recall loss versus Code <=0.10).
**Boundary:** This is a cheap-detector tranche only. Semantic LLM-everything / Code→LLM / Fly→LLM has not run, so no final Cost-Time-Quality/FlyBrain continue-or-kill verdict is authorized. LAB-001 remains S70 RUNNING.


## D-047 — Freeze equivalent semantic input packages; remain S70
**Date:** 2026-10-02
**Decision:** Freeze `historical-core-v3-1-semantic-packages.json` as the causal holdout input manifest for the semantic tranche. Every active holdout tick has one canonical package, and the same package bytes are reused by LLM-everything, Code→LLM, and Fly→LLM whenever that path calls the editor.
**Evidence:** Holdout has 218 active packages. LLM-everything would call the semantic editor 218 times, CODE-STRONG→LLM on 88 frozen Code routes, and FLY-BIO→LLM on 67 frozen Fly routes. Packages contain only same-issuer GDELT evidence causally available in the trailing 60 minutes; they contain no blind reference labels, SEC anchors, or market outcomes.
**Decision:** Remain in S70 — RUNNING. The semantic editor has not been executed, so final hybrid quality, LLM-token/cost savings, and the LAB-001 continue/kill decision remain pending. No local Code/Fly parameter may be changed.
**Reason:** The first cheap-detector holdout tranche is complete, and equivalent semantic inputs are now frozen before any semantic-model result or cost is observed.


## D-048 — Repair skipped S40 LLM-baseline gate without discarding measured cheap-detector evidence
**Date:** 2026-10-02
**Audit finding:** After D-047, a state-machine audit found that the S40 exit gate in `STATE_MACHINE.md` requires both strong classical Code and an LLM baseline to be reproducible/frozen before S50. The historical fast path froze Code and advanced through Fly/fairness before the semantic LLM baseline was implemented. This is a process-order deviation and must not be hidden or retroactively rewritten.
**Decision:** Preserve D-046 as real measured pairwise CODE-STRONG-vs-FLY-BIO holdout evidence because neither detector used semantic outputs and no detector parameter changed after holdout. However, D-046 is preliminary pairwise evidence only and cannot be treated as the final LAB-001 benchmark/decision.
**Decision:** Stop further holdout semantic execution and return the active state to S40 to repair the missing semantic baseline gate. Code parameters, Fly topology/parameters, windows, labels, and the already observed cheap-detector holdout result are immutable during this repair.
**Decision:** Select the semantic baseline by a predeclared environment rule independent of holdout outcomes: use the largest installed standard general-purpose instruction model, excluding custom roleplay/domain/translation/embedding models. The installed standard candidates include Gemma 4 11.9B and Qwen3 8.2B; this rule selects `gemma4:12b-it-qat`.
**Pinned local semantic model:** Ollama 0.32.9, model `gemma4:12b-it-qat`, listed model ID `38044be4f923`, architecture gemma4, 11.9B parameters, Q4_0, context length 262144. Run locally with temperature 0 and no web/tools. Billed API cost is $0; local wall/CPU/token counts must be measured.
**Reason:** This repairs the state-machine gate using a free reproducible local semantic baseline, consistent with the owner's priority to start/finish the experiment rather than wait for paid API setup, while keeping the earlier holdout exposure explicitly documented.


## D-049 — Owner resets LAB-001 to a raw-news autonomous signal arena
**Date:** 2026-10-02
**Owner correction:** The referee must stop manufacturing signal intelligence for the competitors. The final LAB-001 comparison must give CODE-STRONG-v4, FLY-BIO-v4, and Luna High the same chronological raw historical news and require each system to discover its own relations/matrices, baseline/normality, WATCH states, and SIGNAL decisions.
**Decision:** Return LAB-001 from S40 to S10. This is a material protocol redesign. Protocol v3.1, D-046 pairwise holdout evidence, and all related artifacts remain preserved as exploratory/audit evidence only and cannot count as the final v4 holdout result or select/tune v4 windows.
**Decision:** Shared referee inputs may contain only transport/integrity fields such as stable record id, causal observed-at timestamp, source identity, headline/title if available, URL, and the same reproducibly available raw text/snippet. The referee must not provide matrix candidates, topic clusters, embeddings, N/S/B, VolumeLift, SourceFactor, SignalScore, novelty/growth/acceleration, precomputed WATCH/SIGNAL/ROUTE states, SEC anchors, market outcomes, or future data.
**Decision:** If Code wants N/S/B or the owner's simple SignalScore formula, Code must derive those internally from raw news. If Fly wants baselines/relations, Fly must derive them through its own deterministic sensory front-end plus connectome-constrained temporal circuit. Luna High must likewise infer structure itself from the raw news history.
**Decision:** The required semantic competitor is Luna with High reasoning. D-048's local Ollama/Gemma direction is superseded for active execution. Local Gemma/Qwen/Ollama may remain audit/runtime history but is not an authorized substitute for Luna High in v4.
**Decision:** v4 requires NEW development/tuning/holdout windows untouched by v3.1. Windows must be selected by source availability/coverage only before story-content inspection, reference construction, tuning, or holdout execution.
**Decision:** Hidden gold exists only for evaluation and is never supplied to contestants. Gold must be independent of all three competitors; Luna High may not be its own sole judge.
**Decision:** Primary discovery scoring ties quantity and quality: Recall measures coverage, Precision measures noise, MatrixMatchQuality measures relation/entity/evidence correctness, F2 weights recall more than precision, and DiscoveryScore = 100 × F2 × MatrixMatchQuality. Owner-facing composite is planned as 70% DiscoveryScore, 15% TimeScore, 15% CostScore, with Time/Cost transforms frozen before holdout and raw metrics always reported.
**Decision:** WATCH is first-class in FLY-BIO-v4. Fly-v4 must not be tuned to minimize routes merely because recall ties; its objective is broad but accurate and early signal discovery.
**Durable design:** `S10_RAW_NEWS_SIGNAL_ARENA_V4.md`, `raw_news_signal_arena_plan_v4.json`, and `CODEX_HANDOFF_V4.md`.
**Execution ownership:** This Rex session performs redesign/checkpoint only. Codex owns remaining S10 technical freeze and all implementation/execution because it can run Luna High.

## D-050 — Owner pins GPT-6 Luna High; S10 technical checkpoint remains gated
**Date:** 2026-10-02
**Owner selection:** Use `gpt-6-luna` with High reasoning for the mandatory v4 semantic contestant. This supersedes the D-009 model version/effort for active v4; no GPT-5.6 or local-model substitution is authorized.
**Evidence:** Startup fetched origin and verified clean local main == origin/main at `226a6511e5c35cb34ce97d5dfcb6341c7179761b`; the existing suite passed 170/170. The local catalog advertises GPT-6 Luna High, and an offline synthetic request capture confirms requested model `gpt-6-luna` and reasoning `high`. This is request-configuration evidence only, not an actual inference or benchmark.
**Decision:** Record the technical protocol, exact Code/Fly algorithm proposal, gold/matching prompts, output schema, and scoring/resource transforms as an S10 proposal. Do not call it frozen or advance to S20 until strict runtime isolation/tool-off attestation and synthetic real-Luna feasibility pass.
**Decision:** Conservatively exclude every startup cached GDELT date (331 prefixes) and the full previously traversed FNSPID 2018–2023 range. Proposed untouched selection uses historical 2024 development, 2025 tuning, and completed 2026 days through September 30 for holdout, ranked deterministically and qualified by archive HEAD availability only. No new story may be inspected before timestamps/protocol are pinned.
**Boundary:** The initial isolated CLI still exposed request_user_input and apply_patch tool definitions. No new news, gold, tuning or holdout inference has run. All prior v3.1 evidence remains audit only. This is a partial technical checkpoint, not a scientific state transition.
**Audit addendum:** Later capture removed tool definitions but still inherited TopTeam/skills/environment instructions. Two actual synthetic calls produced valid causal outputs, but the original runtime attestation's passed claim and hard-coded latency are rejected for scientific qualification. Preserve the corrected preflight metadata and remain S10 until clean request isolation and reproducible actual-runtime evidence pass. This does not change the historical-news strategy or authorize any news/holdout access.


## D-051 — Owner simplifies Luna runtime; retire custom transport guard
**Date:** 2026-10-02
**Owner direction:** Make the execution simple and stop overengineering.
**Decision:** Retire the custom native header-removal guard/proxy proposal. Preserve its mocks, corrected failed-attempt accounting and inconclusive endpoint evidence as audit only. Do not keep reverse-engineering endpoint paths or rebuilding transport machinery.
**Decision:** Use the installed native app-server directly, default endpoint/provider, a dedicated clean CODEX_HOME, supported native login, explicit tools/web off, replacement scientific instructions and exact state replay. Existing owner authentication/configuration remains unchanged; no credentials are copied. The clean profile has been prepared and reports Not logged in; native login is the remaining owner action.
**Gate:** Reuse the existing clean offline request-isolation check after login, then two fresh synthetic native ticks with total input/output usage, causal output validation and actual monotonic timing. Native client-effective settings and optional provider-reported fields are distinct; unknown remote fields/billing remain null, never fabricated. No real call has been performed in this recovery block.
**Boundary:** This changes an unfrozen S10 runtime proposal only. D-049/D-050, identical historical raw-news inputs, WATCH, Code/Fly independence, dates, scoring and sequential scientific gates remain binding. S10 does not freeze or advance. The next full S10 exit decision must use a new decision id.


## D-052 — Qualify ordinary native Luna and freeze the v4 arena; enter S20
**Date:** 2026-10-02
**Owner authorization:** Proceed with the simple plan; owner completed supported native login in the dedicated clean profile. D-049/D-050/D-051 remain binding.
**Measured evidence:** Post-login offline isolation passes 15/15. Direct native gpt-6-luna/high completes both synthetic ticks with causal/schema/byte/date validation, exact private-state replay, no inherited instruction sources, and total input/output usage. Tick walls are 13.624062 s and 14.2968122 s. Usage is 932/402 and 1064/538 input/output tokens respectively (reasoning included in output). Independent read-only review qualifies the D-051 gate. Provider-reported model/effort and billed USD are unknown/null; client-effective model/effort are attested separately.
**Failure retained:** The first local launcher exited during configuration because it attempted to override reserved built-in provider `openai`. No turn/start was sent and no model call occurred. Remove only those invalid overrides, validate local startup exit 0, and preserve the failed report. Standard native transport policy applies; no custom provider, relay or endpoint override. The corrected run performs two actual invocations without host retries.
**Decision:** Freeze the full scientific envelope in `manifests/raw-news-v4-s10-freeze.json` before reading selected archive content. Freeze development 2024-01-26, tuning 2025-12-26 and holdout 2026-06-23, all exact 40 tick ends per split, contamination ledger, protocol, algorithm/gold/Luna prompts, schema, config, raw parser, biological topology and direct runtime evidence. Enter S20 EXPERIMENT_LOCKED for acquisition/harness only.
**Simple execution:** Plain local files and one serial replay loop. S20 acquisition/schema → S30 blind gold → S40 Code and actual Luna → S50 independent Fly → S60 fairness → S70 untouched holdout once → S80 analysis → S90 decision. No database/service/scheduler, new endpoint investigation, local model substitution, date replacement or holdout tuning/rerun. See SIMPLE_PLAN_V4.md.
**Boundary:** Synthetic runtime qualification is not a news benchmark. No v4 gold or contestant result exists. Existing cached/previously inspected dates remain contamination exclusions; acquire only the frozen untouched dates. Holdout details remain outside tuning access.


## D-053 — Preserve strict S20 failure; prepare a narrow data-reader amendment
**Date:** 2026-10-02
**Evidence:** All 120 fixed archives downloaded once and passed ZIP CRC. Strict development and tuning materialized 686 and 916 records, 40 chronological ticks each. Holdout strict materialization stopped with `archive_utf8_invalid`; no active holdout feed was written. Among structurally complete physical rows, a dedicated byte-only diagnostic reports invalid UTF-8 in column 26 extras and no invalid UTF-8 in the permitted news fields. Malformed physical rows exist and were outside that field check. Root sees only technical booleans/hashes, never holdout text, entities, IDs or gold.
**Decision:** Stay S20. Follow the frozen protocol's invalid-decoding/malformed-row abort and no-window-replacement rules. Do not run gold, contestants or holdout, silently repair bytes, or treat the incomplete dataset as a valid benchmark.
**Prepared amendment, NOT active:** A small field-only reader decodes provider ID/source/URL/PAGE_TITLE strictly as UTF-8, treats unused fields as opaque bytes and quarantines invalid required fields/structure by archive/line hash. It does not guess encodings or rewrite news. It preserves frozen ID/guard/order/chunking, checks freeze/acquisition/member/CRC, retains accepted raw-line provenance, and produces the same development/tuning feed bytes. Candidate holdout remains private, non-authoritative and separate from the failed original. Three synthetic fixtures pass. Explicit owner choice is pending before this material data-policy exception can replace the frozen strict gate.
**Harness:** Plain standard-library raw transport plus one direct native invocation API and strict reference/matching schemas/validators; no new service/database/scheduler or custom provider/proxy. Offline Astra tool/instruction isolation passes 15/15, not an actual gold call. Full existing/new integrity suite passes 199/199. Native input/output totals are mandatory; optional remote identity and token details/billing remain null when unavailable.
**Next:** If the owner approves the field-reader policy, document the S10/S20 amendment and freeze its parser/eligibility/provenance before any gold/contestant inference, preserving dates and technical-exposure disclosure. Otherwise record the fixed dataset inconclusive and preserve artifacts. This decision does not fabricate owner approval or advance to S30.

## D-054 — Owner authorizes required-field decoding and explicit quarantine
**Date:** 2026-10-02
**Authorization:** The owner answered “ทำดิ” after the prepared field-only/quarantine policy was presented. The pending policy choice is resolved; do not request it again.
**Decision:** Perform a documented S20 → S10 amendment → S20 refreeze before gold/contestant inference. Adopt RAW_READER_AMENDMENT_V4.md: strict UTF-8 for required raw fields, opaque unused extras, explicit hash-logged invalid-row quarantine and original-byte provenance. Missing/corrupt/changed archives, wrong members and conflicting valid provider payloads remain fatal. All three contestants use the same accepted feed.
**Boundary:** Preserve original D-052 envelope, D-053 failure, all 120 acquired archives, fixed dates, eligibility guards, algorithms, prompts, scoring and sufficiency thresholds. Disclose technical materialization/diagnostic exposure before amendment; root has not read holdout stories, IDs, entities or gold. No gold or contestant outputs informed this change. Do not replace a date or claim a winner before complete scientific gates.

## D-055 — Preserve incomplete first blind-gold attempt and repeatable native failure
**Date:** 2026-10-02
**Measured evidence:** After D-054 validated all 120 archives and reference mechanics were frozen, the first development Review A request was sent and its native turn started. It ended `native_turn_incomplete` after 13.1015124 seconds with no usable answer or usage. A distinct, synthetic-only request with the same frozen Astra model/config/schema also ended `native_turn_incomplete` after 12.4892698 seconds. The synthetic request was not a gold/news rerun. Safe diagnostics contain no established model/entitlement/schema/authentication/quota cause; do not invent one.
**Decision:** Preserve the exclusive first-attempt marker, input hash and native failure report. Remain S30 with incomplete gold; no retry of the uncertain news attempt, no contestant/tuning/holdout execution, no winner or zero-cost claim. Token usage and billed USD are unknown/null. Reference-sufficiency has not been tested. See manifests/raw-news-v4-s30-gold-incomplete.json and the D-054/S30 journal.
**Recovery boundary:** Two evidence-producing attempts reproduce the native turn failure. Update external handoff and request fresh Astra-medium RECOVERY under the TopTeam anti-stall agreement. This is a recovery request, not an achieved benchmark or permission to rerun uncertain gold. Keep D-051's guard/proxy retirement, supported native route, fixed dates and sealed holdout boundaries. Diagnosis may use existing safe evidence; any future scientific reset must be explicit and documented.


## D-056 — Bounded native exec recovery and explicit technical gold restart
**Date:** 2026-10-02
**Owner direction:** Handle the blocker and start the arena simply; the owner completed supported re-login. Routine local runtime recovery remains authorized.
**Evidence:** App-server account/read still fails `workspace routing discovery failed` after successful native re-login; news is ready. Similar first-hand issue49827 on openai/codex reports app-server0.159.2 failure with exec success; this is a candidate route, not proof of our fix.
**Decision:** Apply NATIVE_EXEC_RECOVERY_V4.md. Qualify the same installed native binary through supported codex exec with unchanged scientific body/schema/model/high effort, native default route, tools off and isolated context. Exactly one separate synthetic diagnostic is permitted after passing offline isolation; it is a bounded documented recovery exception, not an uncertain-news retry. No host retries or another model.
**Conditional restart:** Only after successful usage/output/timing qualification and independent review, pin the amended runtime before a fresh independent gold run in a new output directory/marker, restarting at page1. Preserve the original attempt as incomplete/unknown completion. No extra login, semantic repair, date change, holdout tuning, silent resume or benchmark claim. S30 and all later exit gates remain mandatory.

## D-057 — Owner chooses a normal Luna High session and a repository arena
**Date:** 2026-10-02
**Owner direction:** Prepare the task and arena in the repository, open a new Luna High session, and let that session read the task and compete. Stop spending the critical path on native transport recovery.
**Decision:** Run a separate development session trial using actual `gpt-6-luna` with High reasoning. `LUNA_SESSION_BRIEF.md` supplies the task; `session_arena.py` releases the existing development feed one chronological round at a time and validates submissions. The session itself performs the analysis. File-handoff tools are allowed; web, other models, analytical helper scripts, future news, tuning, holdout, gold and other contestants' answers are prohibited. Results and run state stay in the existing external artifacts workspace.
**Scope:** This owner-directed trial may start before completion of the frozen v4 gold gate. Preserve the original incomplete gold and all native failed attempts. Frozen v4 remains S30; this trial is not a qualified S40 baseline or a three-way benchmark. Conversation context persists between rounds, model-only timing and token/billing data may be unavailable, and no formal score or winner is claimed. Holdout remains sealed. No additional login, native probe, proxy or model substitution is part of this route.
**Arena:** Forty development rounds, feed SHA256 `9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7`; unchanged raw-news fields and contestant analysis prompt/schema. Each next round requires an accepted previous submission. Validate schema, byte limits, ordering, exact private-state replay, stable first-detection times and prefix-only evidence. Preserve rejected submissions and stop the trial without repair/retry.
**Development handoff correction:** The new session actually read round 1 and submitted an answer, but its evidence hashes lost characters during manual copying. Preserve that answer and rejection. For this ordinary session trial only, allow mechanical copying corrections of malformed evidence IDs from the already released current-round records, with the analysis unchanged and every rejected attempt retained. No new round is released until validation passes; unknown/future well-formed evidence and other violations still stop the run. File serialization may copy IDs by current-record position; it may not generate analysis. This narrowly replaces the initial blanket stop rule; frozen v4 remains unchanged and receives no output from this trial.
**Serialization follow-up:** The evidence-copy correction then exposed that the contestant's private_state was plain text instead of a serialized JSON string. Preserve this second rejection too. Permit mechanical JSON wrapping of that exact memory text as `{"memory": <unchanged text>}`, without adding analysis. The root may perform this file-encoding correction and submit the same analysis; disclose this assistance and retain hashes. The session receives an explicit serialization example for later rounds. This is an interactive development trial with recorded formatting feedback, not an unassisted frozen-v4 benchmark.

## D-058 — Owner authorizes monitoring and coaching to finish all 40 session rounds
**Date:** 2026-10-02
**Owner direction:** Monitor and encourage the Luna session until all 40 rounds finish, then report tokens used, time used and the quality of the work. This explicitly authorizes follow-up messages to the existing contestant task and a thread heartbeat.
**Decision:** Continue the D-057 development session trial, preserve submissions/receipts/rejections, and coach file serialization without generating the contestant's analysis. Evidence array copying failures caused by shell interpolation may be corrected from the already released round; validators still require nonempty valid prefix evidence before advancing. Prefer literal Python file serialization over PowerShell interpolation. Semantic/causal violations are not accepted. No native login, extra model substitution, new dates, gold or holdout access.
**Reporting:** Use actual session rollout token_count events for reported usage where present; distinguish full session inference usage (including setup/tools/retries) from unavailable news-only inference usage. Report elapsed wall time and active turn time separately, and per-round handoff latency from receipts as a workflow metric. Assess accepted development outputs, supporting raw headlines and discoverable coverage without claiming unseen gold precision/recall or a formal v4 winner. Unknown metrics remain null. Stop/pause monitoring when the requested report is complete.
**Development feedback loop:** Round10 stopped on a new discovery backdated to round1. To finish the requested interactive trial simply, remove the permanent stop marker for response validation errors. Preserve each rejected answer/reason, hold the same pending round, and let the contestant correct its own response until it passes unchanged validators. Never advance or accept future/unknown evidence, invalid schema, byte overflow or backdated first emission. Timestamp serialization may copy the contestant's own prior first_dates metadata; new IDs receive the current observed_at timestamp. Root supplies no news interpretation or reference/gold feedback. All retry usage/time stays in the report. This supersedes the trial's earlier fatal-response-error rule; frozen v4 remains untouched.
**Completed result, 2026-10-03:** Session ended after40 accepted rounds/686 records.53 IDs,141 emissions; reported21,837,686 total tokens (21,296,896 cached-input subset),59m51s elapsed/47m41s active task. Rounds13/18 silently accepted preceding answer files after build failures, confirmed by hashes and contestant admission; all original artifacts remain. Do not retroactively repair after future exposure or present this as clean/unassisted benchmark. Manual20-item review finds meaningful headline relations with a bad extra evidence citation and timing/causal uncertainty. Report is LUNA_SESSION_REPORT_V1.md. Heartbeat paused. Added answer-file freshness validation after the run plus an eighth synthetic check; this prevents that failure in future trials without changing the recorded result. Frozen v4 remains S30.
## D-059 — Owner designates round 1 and adds untuned Code/Fly development runs
**Date:** 2026-10-03
**Owner direction:** Treat the completed Luna session as round 1, run Code and Fly on the same news without tuning, collect reports, then use round-1 errors to plan tuning and round 2. Use a new clean LLM session in round 2.
**Decision:** Preserve all original D-058 Luna outputs and disclosed faults. Authorize two separate, fresh-state, local subprocess replays of the pinned 686-record/40-tick development feed before blind gold, as an owner-directed exploratory round 1. This is an explicit extension of D-057, not a formal v4 gate transition. S30/gold-incomplete and the sealed holdout remain unchanged. No gold, tuning feed, grid search, native repair or additional LLM inference is authorized by this work block.
**Pre-result defaults:** Code uses the existing preparatory default: fixed-creation Jaccard .5, lift family, SIGNAL 2, WATCH ratio .5. Fly uses the frozen v4 equations with EG 4, IG 1, decay .5, normalization 1, SIGNAL .05 and WATCH ratio .5. These are neutral grid/default choices fixed before running either news replay, not selected from outcome quality. Implementational fixes against the specification may precede the first run; preserve any failed news run and do not silently retune/replay after inspecting results.
**Measurement:** Save inputs, outputs, receipts, source/config/feed/topology hashes and per-contestant wall/CPU/RSS evidence. Report zero inference tokens for Code/Fly while retaining their nonzero compute cost. Count IDs/emissions without calling them deduplicated events or gold precision/recall. Luna workflow time and local subprocess time have different scopes; do not infer a pure algorithm speedup.
**Next round:** Only plan tuning now. Later tuning must explicitly log changes and freeze before a round-2 replay, use fresh state for every competitor, and a newly created Luna High chat with no previous conversation/results. New chat does not prove a provider cache miss. Record actual input/cached/uncached/output tokens and distinguish measured usage/billing from a hypothetical all-input-at-uncached-rate estimate.

## D-060 — ยก 1 เปรียบเทียบไม่ได้; จูนทั้งสามตัวเพื่อสร้างประเด็นข่าวเดียวกัน
**วันที่:** 2026-10-03
**คำสั่งเจ้าของงาน:** ยก 1 ล้มเหลวเพราะคนละกีฬา ยก 2 ต้องหา signal และจับสัมพันธ์ข่าวดิบให้ได้มุมที่ส่งให้ บก./นักเขียนทำต่อได้ จากข่าวเดิมอาจเพิ่มประเด็น2–4เท่าหรือมากกว่า และ “เริ่มจูนนักกีฬาทั้ง3”
**การตัดสินใจ:** รีเซ็ตโจทย์จาก S30 ของ v4 มาที่ S10 สำหรับสัญญา news-angle v2; ไม่ลบหรือย้อนแก้ผลเดิม ไม่ถือว่าผ่าน blind-gold ของ v4 เจ้าของอนุญาตการพัฒนา/จูนเชิงสำรวจบน development ที่เคยเปิดแล้วก่อนประเมินแบบแช่แข็ง ตามข้อยกเว้นการลงสนามแบบธรรมดา D-057 ไม่ใช่การข้าม gate แล้วอ้างผลวิทยาศาสตร์ คง holdout ปิดและหยุดเส้นทาง native recovery
**หน่วยร่วม:** ANGLE_CONTRACT_V2.md + angle_output_schema_v2.json หนึ่งชิ้นเป็นมุมข่าวเชื่อมอย่างน้อยสองเหตุการณ์ มีข้อเท็จจริงทั้งสองด้าน พาดหัว/ID ตรงข่าว ความสัมพันธ์ เหตุผลที่น่าเขียน และคำถามให้ผู้เขียนตรวจต่อ กรองข่าวซ้ำ/คู่คำ/คู่ข่าวที่ไร้ความหมาย ไม่สรุปเหตุเป็นผลจากจำนวนข่าว ให้ WATCH กับสมมุติฐานที่ยังไม่พิสูจน์ เพดาน128ชิ้น/256000ไบต์ต่อ tick ไม่ใช่เป้าผลผลิต
**การดำเนินการ:** เปลี่ยน frontend/การสร้างมุมของ Code และ Fly อย่างเปิดเผย ไม่ใช้ LLM เติมความหมายให้สองตัวนี้ Fly คงวงจร127เซลล์/1177เส้นเดิมและเปิดเผยกฎภาษาที่ต้องใช้ Luna ใช้ prompt ใหม่และ session ใหม่สะอาดสำหรับทดลองจูน เก็บการแก้/ผลทดลอง/ต้นทุนทุกครั้ง แยกจากการแข่งขันยก2เต็ม40รอบที่ต้องตรึงก่อนเริ่ม ไม่ใช้ผลจูนเป็นคะแนนแข่งขัน
**การวัด:** เป้าขยาย2–4เท่าเป็นสมมุติฐาน ตรวจจำนวนมุมที่ บก. ยอมรับและฐานประเด็นตั้งต้นก่อนอ้างผลสำเร็จ รายงานข่าวดิบ/มุมเสนอ/มุมผ่าน/ซ้ำแยกกัน ต้นทุนแข่งขันแยกต้นทุนจูน/ประสานงาน cached/uncached ตามที่วัดจริง ไม่อ้างค่าเงินเมื่อไม่มีหลักฐาน

**คำแก้ของเจ้าของระหว่างจูน:** สองคือขั้นต่ำ ไม่ใช่จำนวนตายตัว ประเด็นเชื่อม3/4/5/nข่าวได้เมื่อเกี่ยวกันจริง ปรับ evidence_groups ให้เป็นจำนวนแปรผัน ทุกกลุ่มแยกข้อเท็จจริง/ID และอธิบายบทบาท ไม่ทำทุกชุดผสมเพื่อเพิ่มจำนวน ทดลองที่เริ่มก่อนคำแก้เก็บเป็นหลักฐานจูน ไม่ย้อนหลังอ้างว่าใช้สัญญาใหม่ตั้งแต่แรก

## D-061 — เจ้าของสั่งเริ่มยก 2 เต็ม 40 รอบ (2026-10-03)

คำสั่ง “เริ่มได้” หลังยืนยันโจทย์ร่วมอนุญาต full development comparison40/686 สถานะใหม่ทั้ง3 และ LunaHighแชตใหม่จริง ไม่รอการลดมุมซ้ำเพิ่ม: ข้อผิดพลาดนั้นเป็นผลที่ต้องตรวจในยกนี้ คงS10 exploratory development ไม่อ้างunseen/holdout/goldgateของv4

ตรึง ROUND2_FREEZE_V2.json/ROUND2_QUALITY_RULES_V2.md ก่อนรับข่าว โมดูล/schema/contract/config D060คงเดิม เปลี่ยนเฉพาะtransport --phase round2 และbrief40รอบ ผลซ้อม/ยก1ไม่แก้ ไม่จูนระหว่างแข่ง รอบนี้ต้องนับมุมบก.ผ่านหลังตรวจข้อเท็จจริง ความสัมพันธ์ คำถาม และมุมซ้ำ แยกจำนวนID/emissionsออก ไม่ฝืน2–4เท่า

เริ่ม LunaHigh fresh projectless chat01a0feb8-8d0b-7753-92d1-5fab8b527245 ไม่fork ไม่รับคำตอบ/stateเดิม Code/Fly freshprocessจบ40แล้ว เฝ้าLunaจน40 เก็บtoken/cached/uncached/output/reasoning subsetจากrolloutจริงและเวลา รายงานไทย external artifacts/round2-v2


### D-061 ผลปิดยก 2

40/686ครบทั้งสามและตรึงโจทย์ร่วมตามเดิม คุณภาพAIนิรนาม+rootconsistencycheck finalCode5/Fly2/Luna14มุมผ่านไม่ซ้ำจาก194/19/16ID ไม่ถือเป็นพร้อมเผยแพร่/humangold/formalprecisionrecall/winnerหรือเพิ่ม2–4เท่าที่พิสูจน์แล้ว เก็บทุกrevisionsและผลก่อนทวน การตีความSIGNALreportedrelationและsingle-event/bagตรวจตามกติกาเดิม ไม่แก้athlete/sourceหรือช่วยLunaขณะแข่ง

Lunaactual20,605,191tokens cache19,997,696 uncached451,818 output155,677 reason35,252subset เวลาactive54m7.638s fullinit54m28.277s Code/Fly1.468167/.808025s0inferenceต่างresource_scope บิล/totalR&Dunknown บันทึก177usageeventsซ้ำยอดสะสม1จึงนับ176 ไม่ใช้timestampduplicateรวมต้นทุนซ้ำ Freshnewchatไม่เท่ากับprovidercachemiss

ครบรายงานไทยROUND2_REPORT_V2.md/ROUND2_RESULTS_V2.jsonและcheckpointแล้วปิดheartbeatluna-40 คงS10 exploratorydevelopment/holdoutsealed ผลยก1/ซ้อมคงเดิม งานต่อคือเจ้าของทวนผล/ข้อผิดพลาดและฐานประเด็น ก่อนการจูนหรือทดลองชุดใหม่ ไม่เริ่มยก3อัตโนมัติ

## D-062 — พัก Luna จูนและทดสอบ Code/แมลงวันก่อน (2026-10-03)

เจ้าของสั่งให้พักการจูน/ทดสอบ Luna เพราะช้า ให้ Code และแมลงวันขยายมุมจาก development686 ให้มากกว่า686ก่อน เมื่อทั้งสองทำได้ค่อยจูน/ทดสอบ Luna เป้าต่อหนึ่งตัวคืออย่างน้อย687มุมที่ใช้ได้และไม่ซ้ำหลังตรวจความสัมพันธ์/หลักฐาน/คำถาม ไม่ใช้จำนวน ID หรือทุกชุดผสมแทนคุณภาพ คงเกณฑ์2ถึงnเหตุการณ์และ WATCH hypothesisตามสัญญาเดิม

อนุญาตจูนเชิงพัฒนาบนชุดที่เปิดแล้ว คงS10ตามD060 ไม่ใช่เริ่มแข่งยก3/เปิดholdout ใช้โมดูลv3และrunnerแยก เก็บv2/ผลเก่า byteเดิม ทุกtrialfreshprocessมีsource snapshot/hash/rawprefix/validate/เวลาCPU/RAM/เหตุผลคุณภาพ บันทึกจำนวนเสนอ/ผ่าน/ซ้ำ/ไม่ผ่านแยก ตัดสินเป้าจาก usable nonduplicateจริง ไม่ประกาศสำเร็จเพราะผ่านJSON Lunaและheartbeatเดิมพักไว้จนทั้งสองผ่านเงื่อนไขและพร้อมงานถัดไป

### D-062 เจ้าของเปลี่ยนวิธีเป็นโพย matrix ร่วมก่อนจับ signal

เจ้าของถามว่าได้ทำตารางmatrixเป็นโพยหรือยัง ยกตัวอย่างทอง–แม่บ้าน/รถ/ปูน และสั่งให้ตีมุมจาก686ข่าวแล้วพลอตตาราง ก่อนให้Code/แมลงวันสังเกตsignal จึงอนุญาต semantic prior ที่ผู้คุมจัดทำร่วมจาก developmentเดิมอย่างชัดเจน แทนข้อจำกัดให้แต่ละตัวค้นความหมายเองในแนวทางก่อนหน้า ทั้งสองใช้โพยเดียวกัน ไม่ย้อนอ้างว่าเป็นraw-onlyระบบเดิมหรือunseen/causalbenchmark ค่าเตรียมโพยต้องแยกจากreplay ไม่ถือรวมระบบเป็น0LLM

สร้างmatrix10กลุ่มเรื่อง×12ประเด็นผลกระทบ พร้อมพาดหัว/IDsรองรับภายนอกrepo และ22คำถามตั้งต้นที่ต้องตรวจ ให้ตัวนักกีฬาเฉพาะruntime-priorที่มีรูปแบบข้อเท็จจริง/คำถาม ไม่ให้fullfeed/พาดหัวหรือIDsอนาคต ต้องรอข้อเท็จจริงหลายส่วนปรากฏในข่าวที่ได้รับจริงก่อนส่งWATCH ทุกช่อง/คู่คำ/IDไม่ใช่มุมผ่านบก. กลุ่มตัวอย่างทอง–แม่บ้าน/รถ/ปูนไม่ถือว่าพบจริงหากไม่มีหลักฐาน ใช้developmentรู้จักทั้งชุดสร้างpriorจึงเปิดเผยว่าsemanticpriorเรียนจากชุดเดียวกัน

### D-062 เจ้าของสั่งพัฒนาโพยต่อ

ขยายsemanticcatalogร่วมก่อนทดสอบ Code/Flyเดิม ไม่ปรับโมดูล/วงจรรอบนี้ แยกtaxonomy coverageจากจำนวนมุมเสนอ/ความเห็นบก. ได้v11จัดหมวด668/686และ40seedquestions ทั้งสองfresh40/686ได้40WATCH/AI40PASSต่อหนึ่งตัว คงเป้า687ที่ยังไม่ผ่าน ไม่ใช้80รวมเป็นunique ไม่ใช้coverage684ผิดของv10 ผลรุ่นก่อน/ทุกfailure/sourcefreezeเก็บตามเดิม

ความเห็นAI v8ทุก80cardsใช้กับv11ได้หลังผู้ตรวจและrootยืนยันactualcardobjectsเหมือนทุกfield/ID/prefix ไม่อ้างเป็นsemanticreviewใหม่หรือgold ผลดีขึ้นคือชุดโพย+signal ไม่ใช่การพิสูจน์การคิดข่าวเองหรือunseenadvantage ค่าเตรียมโพยและreviewไม่รวมruntime0inference Lunaยังพัก อ่าน MATRIX_EXPANSION_REPORT_V2.md

## D-063 — ย้ายโพยเป็น training/regression และส่งต่อ Raw EventGraph V4 ให้ Codex (2026-10-03)

**คำสั่งเจ้าของ:** ผลแบบ matrix ที่เหลือหลักสิบผิดจากเป้าหมายธุรกิจ เจ้าของอนุญาต replan เต็มที่ และยืนยันว่าโพยเดิมมีไว้เพื่อช่วย “จูน” Code/Fly ไม่ได้ตั้งใจให้เป็นสมองตอน runtime. หลัง Rex ทดลองเส้นทาง raw V4 เจ้าของสั่งหยุดเพราะ workflow ของ session timeout บ่อย และให้บันทึกงานทั้งหมดลง Git เพื่อให้ Codex รับต่อ.

**Decision:** คง S10 development. เลิกใช้ news-matrix-v11 เป็น runtime input ของ Code/Fly ในเส้นทาง active; เก็บ v11, 40 PASS cards, DUP/REJECT เดิม และ reviewer reasons เป็น training/regression evidence เท่านั้น. นักกีฬาต้องรับ raw chronological news แล้วสร้าง event/relation/angle จาก implementation ของตัวเอง. Matrix route เดิมยังเก็บเพื่อ audit ไม่ลบผลเก่า.

**Measured raw-V4 development evidence:** บน development 40 ticks/686 records และไม่ใช้ matrix runtime, trial แรก Code/Fly สร้าง unique emitted angles 3,355/3,394 จาก EventGraph semantic candidates 6,204. หลังลด automatic lens inflation และปรับ semantic-key dedup, r3 ได้ Code 3,008 และ Fly 3,010 unique emitted angles; multi-event 227/221; ใช้ raw record 205/208; EventGraph 217 events, 3,150 edges, 3,188 semantic candidates. ตัวเลขทั้งหมดเป็น generation evidence ไม่ใช่ editor-accepted usable angles.

**Regression evidence:** เมื่อนำ 40 PASS จาก matrix-v11 มาใช้เป็นข้อสอบฝึกภายหลังโดยไม่ป้อน matrix เข้า runtime, Code r3 recover ชุด headline anchors ครบ 25/40 และ Fly 19/40; ทั้งคู่เห็นอย่างน้อยหนึ่ง anchor 39/40. จึงพิสูจน์ได้ว่าปริมาณไม่ใช่คอขวดแล้ว แต่ relation coverage/quality ยังต้องจูนต่อ.

**Known problem and unfinished change:** r3 ยังมี hub concentration; headline บางชิ้นถูก reuse ราว 80+ มุม. Rex เพิ่ม canonical one-lens-per-evidence/family, stable semantic-key dedup และทดลอง max_angles_per_event=24 diversity budget ทั้ง Code/Fly พร้อม runner instrumentation/event-index/candidate-index. Targeted tests ผ่าน แต่ **ยังไม่มี full 686 replay ที่รับรองหลัง diversity cap ล่าสุด**. ห้ามอ้าง cap24 เป็นผลสำเร็จหรืออ้างถึง 687 usable.

**Execution ownership:** Codex รับช่วงต่อ. ก่อนรันให้ตรวจ existing artifacts/code-fly-expansion-v4/*r4* เพราะชื่อ trial บางชื่อมีอยู่แล้วและ runner ตั้งใจไม่ overwrite. ใช้ชื่อใหม่เมื่อจำเป็นและรักษาทุก artifact เดิม. Luna/holdout ยังพัก. เป้าผ่านยังเป็นแต่ละ Code/Fly ≥687 usable nonduplicate angles หลัง editorial review ไม่ใช่จำนวน candidate/emission.

## D-064 — ตรวจคุณภาพ raw V4 และอนุมัติ AtomicFact ภายในโดยคง two-news contract (2026-10-04)

เจ้าของยืนยันให้ค้นความสัมพันธ์ที่ต่างกันจริงและคำถาม/กลไก/ผู้ได้รับผล/เหตุผลข่าวที่ต่างอย่างมีสาระ ไม่เพิ่มทุก combination หรือเปลี่ยน wording เพื่อเติม quota. แยก raw news → accepted events → relation candidates → emitted angles → semantic unique angles → editor PASS. ≥687 ต่อ Code/Fly ต้องเป็น usable nonduplicate หลัง review ทุกมุมที่นับ; 686 ชุดเดิมเป็น development corpus เท่านั้น.

**ขอบเขตนักกีฬา:** Code/Fly ใช้ EventGraphV4 semantic frontend ร่วมเป็น scaffold ใน development. ผลนี้เทียบ ranking/attention บน shared candidates ได้ในขอบเขตนั้น แต่ไม่พิสูจน์ independent relation discovery. ก่อนแข่งจริง owner ต้องเลือก experimental question และ freeze protocol; ยังไม่ได้ตัดสิน attention-vs-ranking หรือ independent discovery และไม่มีการเปลี่ยนความหมาย contestant เงียบ ๆ. Luna/holdout คงพัก.

**ผลตรวจ:** ตรวจ 1,762 artifact files เดิมก่อนรัน; trial เดิมถึง r8/current1/channel1 มี source snapshot ต่างจาก cd662d7 จึงรันชื่อใหม่ทั้งหมด. Baseline cap24 ได้ 1,692 emitted IDs ต่อระบบ. จูน generic actor-only bridge, comparison/conditional guide และ ownership parsing โดยไม่เพิ่ม generator/lens/cap. Latest atomic4 40/686: 218 title-events, 2,333 edges, 2,807 candidate keys และ 1,554/1,555 emitted IDs; ไม่มี matrix-runtime reads ที่ CPython audit ตรวจได้. เก็บผลทุก revision. ทั้ง semantic relationship count, semantic unique angles และ full editor PASS ยังไม่ทราบ.

Root AI sample opinion ล่าสุด 40 signatures/39 Code+40 Fly cards: Code 4 PASS/2 DUP/33 REJECT, Fly 4/2/34; stratified sample ไม่ extrapolate เป็น usable ทั้งชุดและไม่อ้าง quality improvement. Atomic scaffold ไม่เปลี่ยน actual card objects จึง reapply opinion หลังทวนทุก field; ไม่ใช่ independent/blind review ใหม่. Post-run 40-PASS headline-anchor regression Code 24/40, Fly 18/40 ไม่ใช่ mechanism/question recovery; miss ต้องแยก bug/intentional/unresolved ด้วยเหตุผล ไม่ทำ company/headline/ID exception เพื่อผ่านข้อสอบ.

**Owner-approved AtomicFact boundary:** หลังอ่านข้อเสนอ เจ้าของเลือก AtomicFact เป็นโครงสร้างภายใน. หนึ่ง headline แตกหลาย facts เพื่อแยก disclosure/forecast/reaction/identity ได้ แต่ทุก emitted/countable angle ต้องมีอย่างน้อย **2 distinct raw records / 2 distinct headlines** ตาม contract เดิม. หลาย facts จาก record เดียวแทนสองข่าวไม่ได้. หากพบ single-headline angle มีคุณค่าให้เก็บ diagnostic/ข้อเสนอแยก; ต้องออก decision ใหม่ก่อนเปลี่ยน contract. ไม่เปลี่ยน schema/validator หรือเพิ่ม quota ด้วย atomic facts.

**Implementation stage:** AtomicFactIndex บันทึก literal spans, bound metrics/predicates, source provenance, retained versions/catalyst annotations และ diagnostic clusters; ยังไม่ใช้แทน title-events ใน candidate discovery. Independent code reviewer พบ cross-clause actor binding, instrument collapse, global period binding และ evidence span ที่กลืนเหตุการณ์ถัดไป; แก้แบบ generic พร้อม synthetic tests และ final recheck ผ่าน. Latest 24 fact versions/18 diagnostic clusters จาก 24/686 records คือ foundation coverage แคบ ไม่ใช่ event-identity qualification. Availability-day proxy ไม่ใช่ verified market session; catalyst annotation ไม่ใช่ proven cause หรือครบ atomic catalyst graph.

**Next:** ขยาย extraction/identity แบบ generic → structured mechanism/verification fields → drop-one novelty → fresh audited replay/sample/false-positive/duplicate/hub diagnosis → post-run regression. Cap24 ยังเป็น hypothesis ไม่ freeze/จูนจากจำนวน. Full editorial review เมื่อคุณภาพเริ่มนิ่ง. Tests targeted 53 ผ่าน; frozen/history artifacts อยู่ครบ. รายละเอียดใน [journal D-064](journal/2026-10-04-d064-raw-v4-quality-checkpoint.md) และ [AtomicFact plan](experiments/LAB-001-market-loom/ATOMIC_FACT_PROPOSAL_V4.md).

## D-065 — ตรึง Atomic shadow qualification ก่อนเปิด semantic consumers (2026-10-04)

เจ้าของส่งผล GPT review 9d1f7fd: คง AtomicFact ใน shadow/diagnostic จนพิสูจน์ literal spans, field binding, distinct disclosure/forecast/reaction, rewrite identity พร้อม catalyst, subject+metric direction และ negative cases. ไม่ใช้ fact count เป็น optimization target. Mechanism/verification ต้องเป็น structured fields ก่อน render; triplet ต้องผ่าน structural drop-one signature ที่เปลี่ยนกลไก/party/decision/phase/contradictionจริง. Role/wording/ID เปลี่ยนอย่างเดียวไม่พอ. ไม่ full replay ทุกการแก้เล็ก ๆ.

เพิ่ม [qualification checklist](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_V4.md) และ raw-only shadow probe. ตรึง 46 distinct-title sample ใน 8 lexical strata ก่อนแก้ extractor; AI reviewer อ่าน raw แยกก่อนเห็น output, ไม่ใช่ blinded/human gold. AtomicFact เพิ่ม literal per-field bindings, object/scope/instrument/unknown session, strict subject/negative guards, bounded catalyst/contrast annotations และ generic financial secondary/comparison facts. Missing estimates เป็น BELOW comparison แต่ direction=0 ไม่ตีความเป็น earnings decline. Coordinated subjects abstain ไม่เลือกบริษัทท้ายรายการ. ไม่มี matrix/teacher exceptions หรือ candidate/ranking/contract edits.

Latest shadow4 diagnostic scan686: **17 fact versions/11 clusters/13 records**, sample7 factsจาก5/46 records. AI review actual17factsไม่พบ false subject/predicate/object/metric/instrument/period/direction; 15field-clean,1class caveat,1partial catalyst recall. Literal object equality รองรับการใช้ review3กับshadow4โดยเปิดเผย ไม่อ้าง reviewใหม่/precisionทั้งชุด. ไม่ใช่ usable angles หรือพิสูจน์ event identity/coverage. Tests targeted71ผ่าน. ทั้ง market session proxy, nonmarket rewrite identity และ absent/unsupported asserted classes ยัง unresolved; **ไม่ promote AtomicFact เข้า candidate discovery**.

**Cadence/next:** D-065ไม่มี full Code/Fly replayหรือ matrix regression ใหม่ เพราะ extractor/identityยังไม่qualifiedและ semantic frontendยังเดิม. ผล fullล่าสุด9d1f7fd atomic4เก็บเป็นผลของsourceเดิม ไม่รับรองsourceใหม่. แก้ miss categoriesด้วยgeneric syntheticsและ fixed real sampleก่อน; ค่อย structured mechanism_family/source_fact_ids/affected_party/decision_variable/verification_target/relation_status → structural novelty → coherent audited40/686 → editorial/hub/dedup → separate post-run regression. Cap24ไม่จูนเพื่อquota, Luna/holdoutพัก, formal competition questionยังต้องownerfreeze. ≥687usableต่อระบบยังไม่พิสูจน์. อ่าน [journal D-065](journal/2026-10-04-d065-atomic-shadow-qualification.md).

## D-066 — Qualification 4 ด้านและ freeze extractor ก่อน mechanism (2026-10-04)

เจ้าของส่ง GPT review 1be6959: คง SHADOW_ONLY และกำหนด gate ก่อนแก้ extractor ต่อ ไม่ใช้ fact count หรือ %coverage promote. บันทึก [gate v1](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_V4.md) และ [class/gate ledger](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_GATE_V4.json): A ทุก asserted field รวม quantity มี literal provenance/local binding และ subject+metric direction; B publisher rewrite/version/catalyst กับ class/session separation; C zero false facts ใน frozen adversarial cases พร้อม positive controls; D explicit SUPPORTED/PARTIAL/UNSUPPORTED พร้อมขอบเขต/evidence. Unsupported class ไม่จำเป็นต้องขยายให้ครบ แต่ห้ามเป็น semantic premise; future consumer ต้อง fail closed ต่อ unknown/partial/unsupported scopes.

Unknown session คง unknown ไม่ต้องสร้าง session เพื่อให้ผ่านgate และห้ามใช้ availability-day proxy เป็น definitive identity. Common-event link ต้องมี discriminating evidence ไม่ใช่ actor/metric/dateเท่ากัน. Per-quantity record และ supported scopeต้องมี literal bindings/case IDs/adjudication hashesตรวจกลับได้; unknown measurementห้ามเดาเพื่อให้ครบfield. Supplemental generic casebookต้องfreezeก่อนsourceeditถัดไป; labelsเป็นevaluationไม่ใช่runtimeinput.

เมื่อscopesที่เสนอผ่านA/B/CและDมีSUPPORTEDพร้อมallowlistจึง **freeze qualified extractor+source dependencies/configuration** ก่อน structured mechanism/verification. ห้ามจูน extractor กับ relation mechanismพร้อมกัน. พบextractordefectระหว่างmechanismให้หยุดmechanismกลับshadowqualification แล้วfreezeรุ่นใหม่ เก็บผลทุกversion. ตรึงgateD066ไม่เท่ากับfreeze/qualifyextractor.

BaselineassessmentของD065ภายใต้gateใหม่: A FAILเพราะquantityไม่มีbindingsรายตัว/measurementaudit, B/C UNRESOLVED, D PASSเฉพาะinventorypolicy (9PARTIAL/3UNSUPPORTED/0SUPPORTED). ไม่ใช่newsemanticreviewหรือquantityerrorที่เพิ่งวัด. D066แก้docs/ledgerเท่านั้นไม่แก้runtime/tests ไม่shadow/fullreplay/regressionใหม่. Rerunexistingatomic/probetests31ผ่านไม่เท่ากับgateผ่าน. S10/สองrawrecordsและพาดหัว/knowndevelopment/sharedscaffoldคงเดิม;687ยังไม่พิสูจน์, Luna/holdoutพัก. อ่าน [journal D-066](journal/2026-10-04-d066-atomic-four-dimension-gate.md).

## D-067 — Freeze two-sided casebooks ก่อนแก้ quantity provenance ใน shadow (2026-10-04)

เจ้าของส่ง GPT review86baef2: ทุกcaseต้องมีpermittedfacts+requiredabstentions ใช้minimal/near-misspairs พร้อมpositivecontrols, identityrewrite/separation, quantityหลายตัว/หลายclause; IDs/judgments/rationale/hashimmutableหลังfreeze. Expectedcorrection/extensionต้องเป็นversionใหม่พร้อมdatedrationaleก่อนsourceedit. Labels/caseIDsเป็นevaluationเท่านั้น. แก้Aquantity/localbindingก่อนBidentity/sessionและCnegativecontrols;ไม่ฝืนทุกclassSUPPORTED ไม่promoteจากcount/%coverage.

Freezev1จากclean86baef2ก่อนsourceedit:57cases/11families/11identitygroups/51quantityspans. เพิ่มlocalper-quantityfact/source/literal/variable/clause/normalization/unit/role/directionprovenance. V1closedchecks57PASSแต่realshadowพบbound `over10%` กับdenominator `$2.66/Month` หาย จึงสร้างและfreeze **v2ใหม่66cases/61quantityspans** พร้อมdatedrationaleก่อนfixต่อ เก็บv1/authorrevisions/resultsทุกไฟล์. V2เพิ่มexactqualifier/denominator/unit-normalizationrulesและlocalclauses;sourceแก้genericbound/priceunit/tickercolon/calendarperiod ไม่exceptionheadline/company/ID. Evaluationprobeแยกจากruntime ตรวจrequired/extraoutputsและliteralspanmatching ไม่จับquantityตามlistposition. Freezecasebook/source snapshotไม่ใช่freezequalifiedextractor.

ล่าสุด66/66closedchecksผ่าน;realshadow17facts/13records/11provisionalclusters/sample7factsจาก5of46recordsไม่ใช้เป็นtarget. Reviewerตรวจ8quantityrows/source/evaluatorไม่พบmaterialdefectในboundedreview แต่ไม่มีpopulationprecision/goldclaim. Targetedtests89ผ่าน ไม่ใช่fullsuiteหรือqualification. Identitydiagnostics7PASS/2FAIL/2UNRESOLVED (positivefinancialrewriteไม่merge,explicitdifferent-sessionถูกproxycollapse;unknown/common-sessionยังunresolved). CurrentAoverallUNRESOLVEDแม้quantitysubcheckผ่าน;BdiagnosticFAIL;CscopequalificationUNRESOLVEDแม้closedcasechecksผ่าน;DinventorypolicyPASS. คง9PARTIAL/3UNSUPPORTED/**0SUPPORTED**,emptyallowlist/ไม่มีconsumeractivation, **SHADOW_ONLYและextractorยังไม่qualified/frozen**.

ขั้นถัดไปB/Cและnarrowgrammar/identityscopeที่มีpositive/negative/rewrite/separation/frozenrealwitness/source-config-resulthashes/A-B-Cverdictsครบ. ก่อนmechanismต้องมีอย่างน้อยหนึ่งSUPPORTEDscope+testedfail-closedallowlist+qualifiedextractordependency/configbundlefreeze. ไม่จูนextractorกับmechanismพร้อมกัน;รอบนี้ไม่fullCodeFlyreplay/ไม่matrixregression. สองrawrecords/สองพาดหัว,shareddevelopmentscaffold,known686,ownerfreezeformalcontestquestion,Luna/holdoutพักและ687ยังไม่พิสูจน์คงเดิม. อ่าน [journal D-067](journal/2026-10-04-d067-atomic-casebook-quantity.md), [immutable registry](experiments/LAB-001-market-loom/ATOMIC_CASEBOOK_V4.md) และ [assessment ledger](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_GATE_V4.json).

## D-068 — Narrow workforce scope qualified; general AtomicFact remains shadow (2026-10-04)

เจ้าของ/GPTเลือก WORKFORCE direct reduction เป็น scopeแรกแทน global market identity. ไม่ใช้factcount/%coverage promote. Freeze v1ก่อนsourceและv2ใหม่ก่อนแก้false forecast-wrapper/modifying-tail/unlisted-dash โดยคง89judgmentsเดิมและpreservefailedruns. Latest120closedPASS/10identityPASS,29positivecontrols/91negatives;114targetedtestsผ่านและread-onlyreview4ตรวจactualfields/guard/witness. ไม่ใช่fullsuite/human gold/populationprecision.

**WORKFORCE_DIRECT_REDUCTION_V1 เป็น SUPPORTED เฉพาะ bounded finite/local grammar**: asserted workforce object/quantity/unit/bound/period literal, unknown occurrenceไม่merge; knownsignatureต้อง literalactor(case/whitespaceonly)+amount/unit/operator+explicitQ/year+restructuringround. Future/planned/conditional/rumor/ambiguoussubject/unsupportedtails/wrappers/units abstain. `to eliminate`เป็นnegativeตามfutureexclusion,finite`eliminates`เป็นpositive. Known686มีเพียง1realpositivewitness/9realcontrols; identitypositiveเป็นsyntheticexplicitround ไม่อ้างprecision/coverage. WholeWORKFORCEยังPARTIAL;9PARTIAL/3UNSUPPORTED,generalA/CunresolvedและBdiagnosticFAILคงเดิม.

Implemented fail-closed qualified API/explicitallowlistหนึ่งscope/version +2sourcehashes;unknown/PARTIAL/UNSUPPORTED/hashdrift/missingconfigไม่มีfallback. Labels/expectedoutputอยู่evaluationเท่านั้น. ActualqualifiedAPIผ่าน120cases10identityและrawoutputตรงdiagnostic. Freeze **isolated qualified dependency/config bundle** `atomic-shadow-v4/d068-workforce-qualified-bundle1`,manifestSHAe3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c,พร้อมcase/adjudication/result/review/test/interpreterpins. GeneralextractorยังunqualifiedSHADOW_ONLYและmaincandidateconsumerOFF;ไม่เริ่มmechanism/fullreplay. เปลี่ยนsource/configที่qualifyต้องหยุดconsumerกลับshadow/newbundle ห้ามจูนextractorกับmechanismพร้อมกัน.

ขั้นถัดไปverifyimmutablebundleแล้วใช้templateขยายscopeที่สองแยกfrozencontrols;ไม่แก้globalidentityให้ผ่านcount. ≥2distinctrawrecords/2headlinesต่อมุม,shareddevelopmentscaffold,known686,matrixpost-runonly,ownerfreezeformalcontestquestion,Luna/holdoutพักและ687usableยังไม่พิสูจน์คงเดิม. อ่าน [D-068 journal](journal/2026-10-04-d068-workforce-supported-scope.md), [scope](experiments/LAB-001-market-loom/WORKFORCE_SCOPE_V4.md), [ledger](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_GATE_V4.json).

## D-069 — Second isolated Product scope qualified; Workforce bundle remains immutable (2026-10-04)

Owner/GPT reviewed D-068/0eb895d, selected PRODUCT_CHANGE_DIRECT_RELEASE_V1, and explicitly prohibited changing frozen dependencies while treating Workforce as still qualified. Chosen route: separate package/config/probe/tests/local attributes, read-only AtomicFact/EvidenceSpan import; all ten Workforce-pinned repo files/root attributes and16evidence refs exact. Fresh original API120closed/10identityPASS, seven result files byte-identicalD068 qualified2. No requalification or hash roll-forward. Any future shared dependency change makes old bundles historical and requires EVERY supported scope requalify under a fresh bundle before semantic consumer.

Product casebookv1 froze141two-sided cases before source; finally binding fixed generically. Adversarial/independent review exposed capitalized-context/attribution false facts and root found bare for/in cannot prove entity types. FreezeNEWv2 before corrections:329cases47positive282negative,19identitycontrols. Exact reserved grammar tokens, true multi-token positives, explicit for platform/in region markers. Fourteen historical v1 identity judgments explicitly superseded with NEWIDs/raw typed-marker headlines, dated rationale and old judgment hashes; v1/failedruns preserved. V2 baseline151PASS178FAIL→329closedPASS19identityPASS. No headline/company/product/ID exceptions, no count/coverage optimization.

ScopeA/B/C/D PASS; finite release/launch/rollout/announcement/support actions with grounded literal category/object. Bare release verbs keep phaseunknown; ANNOUNCEMENT/SUPPORT_CHANGE grounded in predicate, GA requires explicit qualifier; preorder/expansion/discontinuation outside scope. Known identity requires every literal actor/object/category/version/platform/region/phase/calendar/episode discriminator; unknowns never definitively merge. Actual tested fail-closed exactscope/version/hash allowlist qualifiedAPI329PASS19identityPASS/raw-equal. Targeted134PASS; finalpolicy20Product testsPASS. Independent source/finalfreeze review passed.

Freeze isolated Product bundle atomic-shadow-v4/d069-product-qualified-bundle1 at2026-10-04T02:03:52.033531+00:00,manifestSHA9f3a476784120befe04aa6205223559548c271ae2014816306566ed45cd0af20;10source/config/test/attribute dependencies,65evidence refs/Python/adjudication/assessment/reviewpins. Policy bytes sealed externallySHAcb6770b43635e41156f8511aca82516c7c39d443944a139c0a13be49cf3beef2; verify exact manifest AND all pinned source/config/evidence/interpreter bytes before reuse. API hash checks supplement this seal. Original Workforce bundleSHAe3ff4ab15f73c3d8bf773ac8cb691eaf98f9cfb91bb9d54fcfc422f87d4a9f3c unchanged. Mutable ledger appends Product record and preserves original Workforce record.

Two narrow SUPPORTED scopes inside PARTIAL classes; generalAtomicFact remains SHADOW_ONLY/unqualified,global9PARTIAL/3UNSUPPORTED. Consumer/candidate/mechanism OFF. Product22frozenrealcontrols have onepositive; fullknown686 diagnostic onefact, identitypositives synthetic, no real known-episode rewrite. AIcontext-exposed judgments/review, not blind/human gold/population precision/unseen/coverage or usable angles. No newCodeFlyfullreplay/matrixregression/Luna/holdout. >=2distinctrawrecords AND2headlines per angle, matrixteacherpostrunonly, shareddevelopmentscaffold/ownerfreezeformalcontestquestion, known686development and687usableunproven remain unchanged.

Nextverifybothimmutablebundles; read-only reusablearchitecture/interface audit and boundedthird-scope proposal/controls before implementation. Owner wants2–3different scope natures before structuredmechanism/verification/drop-one layers. Do not grow generalextractor or tune mechanisms alongside extractor. Read [D-069 journal](journal/2026-10-04-d069-product-supported-scope.md), [Product scope](experiments/LAB-001-market-loom/PRODUCT_SCOPE_V4.md), [ledger](experiments/LAB-001-market-loom/ATOMIC_QUALIFICATION_GATE_V4.json) and [casebook registry](experiments/LAB-001-market-loom/ATOMIC_CASEBOOK_V4.md).

## D-070 — Freeze angle expansion; characterize Fly and test dedup/novelty (2026-10-04)

Owner decision: Code leading the current angle route is not a failure and a future
newsroom may use Code+Fly+Luna. The immediate research priority is to stop moving
the deterministic angle baseline and answer the earlier untested question: where,
if anywhere, does Fly provide measurable advantage or complementary value over
bounded strong Code?

Active D-070 arenas are (A) Fly Characterization — weak temporal accumulation,
attention budget, noise robustness, unseen combinations, habituation/re-novelty,
bounded memory, complementarity and local latency/throughput — and (B) newsroom
Dedup/Novelty — suppress paraphrase/syndicated repetitions without rigidly killing
same-event material updates or new stories.

D-070 uses Code vs Fly, with deterministic Code+Fly allowed for complementarity.
**Luna remains paused and is not a contestant in either arena.** EventGraph may not
hand contestants prebuilt candidate relations; both must receive the same minimal
structured online sensory stream. Raw-language understanding is outside this
characterization question.

D-063–D-069 angle-generation development is paused historical work. No third
AtomicFact scope, general extractor expansion, mechanism/drop-one work, or 686
angle replay is active. D-068 Workforce and D-069 Product bundles remain immutable
evidence. >=687 usable angles remains unresolved business history, not a D-070
metric.

During replan, untracked in-progress Supply-scope files from the previous D-069
next action were discovered. They were preserved, not deleted, on branch
archive/d069-supply-scope-wip-pre-d070, commit d65216c, and removed from active
main. Resume requires an explicit owner decision.

Stay S10 until the first characterization and dedup protocols freeze sensory
schemas, contestant definitions, dev/evaluation data, labels, resource budgets,
metrics and numeric go/no-go criteria. A Code baseline gets one declared
development/calibration cycle and is then frozen for paired evaluation; a stronger
later Code is a new version requiring a fresh paired run.

Read journal/2026-10-04-d070-characterization-dedup-replan.md,
experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md
and experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md.

## D-071 — Record an A5-Fly model proposal; no protocol freeze (2026-10-04)

Owner authorized research/protocol work after A5 R2, with implementation,
contestant edits, harness and benchmarks prohibited. Record coherent research
outcome A: propose `A5-Fly-AL2020`, Shen–Dasgupta–Navlakha's published 2020
antennal-lobe negative-image reduced model. Exact candidate, primary evidence,
paper/source audit, allowed engineering and remaining freeze gates are in
[A5 research proposal](experiments/LAB-001-fly-characterization/A5_FLY_CONTESTANT_RESEARCH_V1.md).

This records a proposal, not owner adoption, biological validation, reproduction,
comparative advantage or protocol approval. Model plasticity/recovery has an
independent published basis, but its exact law is a reduced modeling assumption;
sensory mapping, clock, readout/request and scheduler remain engineering.
Shared SensoryEventV1 is feasible in principle and remains unfrozen. Do not add
episode memory or task-specific adaptation and credit it as biological Fly.

Existing frozen LPLC2→DNp01 v3.1 has `state_decay=0.0`; its pinned topology does
not establish habituation/recovery. Preserve it as optional reference/negative
control. `A5-Engineered` remains separate and is not a silently added contestant.
If owner requires an actual pinned connectome rather than the proposed reduced
model, park A5 and propose A2 fixed attention budget with disclosed input mapping.

Stay S10. Owner review plus schema/model/readout/Code/budget/label/split/metric/
numeric freeze gates remain before execution. All prior A5 numbers are provisional.
No source/config, harness, tests, data or benchmark changed or ran. D-070 pauses
on Code/EventGraph angle development and Luna remain binding. Read
[D-071 journal](journal/2026-10-04-d071-a5-fly-model-research.md).

## D-072 — Accept AL2020 meaning in principle; propose A5 Protocol Candidate V1 (2026-10-04)

Owner/GPT approved `A5-Fly-AL2020` contestant meaning in principle after D-071:
published Drosophila circuit-derived reduced model, not FlyWire simulation, exact
biological LN1→PN validation, old LPLC2 v3.1 or semantic news dedup evidence.
This owner decision supersedes D-071's pending-meaning status, **not** its pending
protocol/implementation gate. A5-Engineered remains separate; no implicit third
contestant. Luna and angle route remain paused.

Record [A5 Protocol Candidate V1](experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md)
for final owner/GPT freeze review. It specifies exact byte-equivalent normalized
integer input/representation-loss audit; fixed bins and explicit silence/unknown
quarantine; PN24 published recurrence edition with .05/.01, binary64/order/reset,
engineering dev-only readout and KC OFF; strong two-sided adaptive Code with 32
predeclared configurations and one independent delivery-aware dev cycle; 13-family
deterministic split recipe; intrinsic/request/delivery metrics, 4/64 attention,
resource budgets and numeric safety/advantage/inconclusive gates. Decreases,
absolute/relative amplitude, overlap, gaps and interference are retained, not
discarded based on Fly behavior. No added Fly adaptation/episode memory.

Numbers/settings above are **proposed for freeze**, not approved protocol or
measured results. Stay S10. Remaining gate: exact candidate approval with explicit
A5-only scope of the first S20 transition; D-070 arena B Dedup/Novelty remains
unfrozen separately. No implementation/harness, contestant edits, stream generation,
model execution, tests, benchmarks or subagents this checkpoint. Future data/source/
runtime seals and conformance follow sequential states after approval. Read
[D-072 journal](journal/2026-10-04-d072-a5-protocol-candidate-v1.md).

## D-073 — Freeze exact A5 Protocol V1; sole-active S20 (2026-10-05)

Owner/GPT final review passed and explicitly approved the exact D-072 candidate
from commit `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884` as **A5 Protocol V1**.
[Freeze manifest](experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
pins Git blob `606ff3c418b1dd3bcb75d3cf348ae3c38352854d`, 34,270 UTF-8/LF bytes,
SHA-256 `797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739`.
The original content is unchanged; no algorithm/recipe/calibration/threshold/budget/
metric/gate is revised. D-073 supersedes its candidate/pending/S10 lifecycle metadata
only, without rewriting the frozen protocol.

Canonical transition **S10 -> S20 — EXPERIMENT_LOCKED**, scoped solely to
**A5 Habituation/Re-novelty**, the one active protocol/experiment. Dedup/Novelty B
is planned/deferred + unfrozen with no simultaneous active state. Reopening Dedup
requires owner selection and new canonical S10 protocol work. Other hypotheses
are backlog, not additional S20 permissions. This explicitly supersedes D-070's
combined-arena gate. Luna and angle route remain paused; A5-Engineered is not a
contestant, LPLC2 v3.1 is not main A5-Fly or an added third contestant.

Freeze is **not** a benchmark result; AL2020 local reproducibility is unproven;
no comparative advantage or semantic dedup claim. D-073 is documentation/state
only. No implementation/harness/generator/contestant/calibration/test/benchmark
work or subagents this session. Owner requires ending after coherent commit/push
and clean main==origin/main. Exact next in a **new Codex session**: S20 deterministic
generator/schema/harness per frozen protocol, no protocol choice changes, no
contestant implementation and no skipped states. Read
[D-073 journal](journal/2026-10-05-d073-a5-protocol-v1-freeze.md).

## D-074 — Seal reproducible A5 dataset/schema; remain S20 (2026-10-05)

Owner authorizes this new session's S20 generator/schema/acquisition/scaffolding
only, with all exact A5 Protocol V1 choices unchanged. Original D-072 commit/blob/
SHA-256/34,270 UTF-8/LF byte pins pass, startup clean main==origin/main at D-073.
Implement an isolated standard-library data package and independent SHA/recipe/
normalization oracle. Keep exact `v,k,kind,q` wire bytes separate from raw exposures,
arrivals, evaluator labels and family/split metadata; no replacement seeds,
overwrites, retries or silent protocol repair. Reference CPython 3.14.4 is pinned.

Two full builds pass and all 4,932 files/582,938,427 bytes regenerate identically:
312 dev/832 locked primary runs plus 24/64 jitter twins, 1,261,568 payload ticks,
frozen split registry, per-stream/per-payload hashes, source/config/schema/runtime
pins and seals. Focused tests 9/9 pass; independent allowed-prefix audit reports
zero conflicting primary targets across 1,080,796 unique histories; hash/rehash
leakage probes fail closed. Preserve an external probe-harness failure (stale
per-payload hashes) and its corrected v2 probe; data/protocol unchanged.

S20 reproducible dataset/schema exit evidence is available, but **no state
transition in this S20-only session**. S30 final labels/stable-context/splits remain
pending; technical constructor validation is not that completed gate. No contestant,
calibration, controller outputs/locked outcomes or benchmark. No Luna/angle/dedup/
A5-Engineered/subagents; no advantage/reproduction claim. All D-073 scope/pauses
remain. Next authorized state records S20 -> S30 before sequential S40/S50/S60/S70.
See [D-074 journal](journal/2026-10-05-d074-a5-s20-data-materialization.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s20-d074/checkpoint.json).


## D-075 — Independently audit D-074; advance A5 to S30 DATA_READY (2026-10-05)

Rex/GPT independently rechecked D-074 from the canonical repository and sealed
external bundles rather than accepting the Codex report. Frozen D-072 commit/blob/
SHA-256/34,270-byte identity remains exact; CPython 3.14.4 exists with the pinned
106,328-byte interpreter SHA-256. The ambient `python` command is 3.13.13, so
reference commands must use explicit 3.14; build/validation already fail closed
on runtime drift.

On CPython 3.14.4 the focused suite reruns **9/9 PASS**. Sealed build1 independently
revalidates all 1,232 streams / 1,261,568 ticks with exact recipe/normalization,
wire firewall, per-payload/stream hashes, jitter invariance and zero allowed-history
primary-target conflicts. Build1 and build2 compare byte-identical across all
4,932 files. The prefix audit reruns all 1,261,568 prefixes / 1,080,796 unique
histories with zero conflicts. Registry, manifest, validation, seal and audit-source
hashes match the D-074 checkpoint.
The dev accessor emits only stored `v,k,kind,q` bytes, preserves F11 jitter
equality and rejects a locked-range identity. The external bundle contains both
dev and locked trees, so this accessor is not proof of OS/process isolation; hard
locked-data isolation remains mandatory before calibration and later S60 runtime
conformance. No calibration exists yet, so this is not an S20 blocker.

No protocol drift, retry/seed replacement, contestant implementation, calibration,
controller output or benchmark was found. The S20 exit gate — reproducible
dataset/schema available — is satisfied. Canonical state transitions
**S20 -> S30 — DATA_READY** for A5 only.

S30 must now independently validate final labels, 128-known-OBS stable-context
eligibility, materiality/raw-loss accounting, UNKNOWN suffix rules,
family/gap/twin weighting, minimum evidence and dev/locked split integrity.
No Code/Fly implementation or tuning before the S30 gate passes. Any contradiction
with frozen V1 requires documented versioned rollback, never a silent repair.
Read [D-075 journal](journal/2026-10-05-d075-a5-s20-independent-audit-s30-transition.md).


## D-076 — Pass S30 data-quality gate; advance A5 to S40 BASELINES_READY (2026-10-05)

Rex/GPT independently validated the sealed D-074 data under frozen A5 Protocol V1
with new standard-library checker `tests/a5_v1/check_s30.py`, independent of the
generator/S20 validator/contestants/controllers. Final LF checker pin: 24,504 bytes,
SHA-256 `945662100ab995e25f0c2606682ab4859f921847368a7e1841a8d2589c14358e`.

Both D-074 builds produce byte-identical S30 outputs: 1,232-line final label
overlay, 1,213,296 bytes,
SHA-256 `a9a6f073373d3fc28118925e120f601c59a2cda4102cd11e5a7ec1a1da9c2fac`;
aggregate report 10,259 bytes,
SHA-256 `8aa579e14c037f465c56c20ab0aaf60aeb8c71c56e6f1ae9284472198c963f19`.
The report is committed under
`experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/`.

Final labels use stationary-regime D, preserve separate known-gap reappearance,
apply the 128-consecutive-known-OBS stable-context rule, quarantine UNKNOWN
suffixes, and independently recheck S20 transition/raw/representation evidence.
F09 reappearance final prototype D is 0; D-074 adjacent SILENCE-to-A D remains
construction evidence, not the final S30 regime-prototype D.
Locked material onset counts pass the >=32 gate: F02/F03/F04/F06/F07/F11=128,
F10=192. All F01-F12 stable denominators pass >=512; the smallest is F12=12,534.
F09 has exactly 16 locked regular runs in each gap 1/16/64/256. F05/F13 have zero
observable material onsets and 128 locked representation-loss transitions each;
F13 controller denominator is zero.

There are 175 exact whole-stream collisions, fully accounted for by 88 intended
F11 regular/jitter equal-byte pairs and 87 repeated F13 all-zero streams. The 64
cross-split exact collisions are all F13 representation-only; non-representation
cross-split collisions=0 and identical-stream controller-label conflicts=0.

Full per-run labels remain external. A dev-only label file (336 lines / 330,024
bytes, SHA-256 `07cfc3084468b62df33c0fb4cd397002ef0936aaa6102312b64d3c325d0be4df`)
is separated from a locked audit-only file (896 lines / 883,272 bytes, SHA-256
`a27995be11c762d7367b90a8c0f00770cb247031ce16291da06439c41f9913b2`).
Locked labels/streams must be inaccessible to S40 calibration; aggregate locked
validation counts may not become optimization feedback.

S30 exit `DATA_QUALITY_CHECKS_PASS`; canonical transition
**S30 -> S40 — BASELINES_READY**. S40 authorizes only frozen
A5-Code-Adaptive24-V1 dev implementation/calibration/freeze. Luna stays paused,
Fly remains prohibited until S50, and locked controller outcomes stay closed
until S70. Read [D-076 journal](journal/2026-10-05-d076-a5-s30-data-validation-s40-transition.md)
and [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s30-d076/checkpoint.json).


## D-077 — Freeze dev-only Code baseline; advance A5 to S50 FLY_READY (2026-10-05)

Exact A5-Code-Adaptive24-V1 completes one frozen dev calibration/selection cycle
inside separate AppContainer scorer/evaluator boundaries. All32 configs and336
streams are accepted with exact pins, native locked-data denial and zero numeric
violations. 3,824 candidates/568 qualified; selected config21 tuple
(0.05,0.10,0.05,0.90,0.50), theta 0x1.64b1e5e797e9ap+1,
CALIBRATION_QUALIFIED; dev macro R=1, L=0.9880952380952381, Q=0,
J=0.996031746031746. Code source/config/runtime/dev-input and all search evidence
are frozen. Two fresh-process selected replays match calibration scores and each
other's complete state/quality trace. Independent selected causal scheduler,
all24 jitter pairs, SILENCE/UNKNOWN, numeric and measured resource checks PASS.

S40 exit **Code baseline reproducible and frozen** PASS; canonical sole A5 state
transitions **S40 -> S50 — FLY_READY**. This S40-only session implements no Fly and
reads/runs no locked controller outcomes. No second tuning, protocol/label/budget
change or extra contestant. Timings are quantized local diagnostics, no comparative
advantage or S70 claim. Rex/GPT independent review precedes separate S50 work.
See [journal](journal/2026-10-05-d077-a5-s40-code-baseline-freeze.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077/checkpoint.json).


## D-078 — Independently accept D-077 Code freeze; remain S50 FLY_READY (2026-10-05)

Rex/GPT independently audited GitHub/local D-077 commit
`1fb9d81e273a133b555aae512edb999171e2d028`. Frozen A5 Protocol V1, D-074 and
D-076 artifacts are unchanged. Every D-077 committed-evidence pin and source/config
pin matches actual bytes. Fresh CPython 3.14.4 focused tests pass **14/14** and the
Code grid exactly equals the frozen 32 tuples.

Independent re-ranking of all committed objective evidence reproduces exactly
3,824 candidates / 568 qualified candidates and the frozen winner config21:
`(0.05,0.10,0.05,0.90,0.50)`, theta
`0x1.64b1e5e797e9ap+1` = 2.786679018099517,
CALIBRATION_QUALIFIED, dev R=1, L=0.9880952380952381, Q=0,
J=0.996031746031746. Post-freeze verification rederives all32 threshold pools,
scheduler objective and total tie order without new selection.
A new selected replay with suffix `rex-d078` runs through the original D-077
AppContainer broker only; no calibration is repeated. It is byte-identical to the
frozen config21 calibration scores (SHA-256
`7402aa842fc4872915499fcfce3f673a48bd2464a5c828a06ebe827c3ffd9c57`),
with intrinsic state hash
`47bacea0c1587bd7dbfcc9f95259e03f507db31ca603b23c3f35d75035c1cb44`
and full quality hash
`561e6944b8aec623c796680e514e209ef2a8f8b4da859d332bf3d67ee46e7fcd`.
The fresh process again reports AppContainer token, zero capabilities, no inherited
handles, one-process job, single-core affinity and 27/27 native ACCESS_DENIED=5
for forbidden locked/evaluator/label/repository paths; numeric violations=0.

Windows process CPU timing is quantized at 15.625 ms, so D-078 accepts S40
reproducibility/freeze but makes no speed/comparative claim; measurement validity
remains S60/S70 work.

**Decision:** no D-077 blocker. S40 exit stays PASS and canonical state remains
**S50 — FLY_READY**. Code config/theta is immutable. Next work is a new S50 session
implementing only A5-Fly-AL2020-PN24-V1 on dev; no second Code calibration and no
locked Code/Fly outcomes before S70. Read
[journal](journal/2026-10-05-d078-independent-d077-code-review.md) and
[review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s40-d077-review-d078/checkpoint.json).


## D-079 — Freeze dev-only PN24 Fly; advance A5 to S60 (2026-10-05)

Exact A5-Fly-AL2020-PN24-V1 alpha=.05, beta=.01,KC OFF completes one isolated
dev score/threshold cycle,110 candidates / 26 qualified. Theta
0x1.b27a5bdadee8fp-3=0.2121474434060144,CALIBRATION_QUALIFIED;
devR=1,L=0.9484126984126985,Q=0,J=0.9828042328042329.
Two selected fresh replay scores/state/full quality match;688,128 quality rows and
all candidate objectives independently verified.13 synthetic 3.14.4 tests,numeric,
SILENCE/UNKNOWN/24 jitter and measured resources PASS. Every actual process proves
locked/Code internal denials and bootstrap metadata revocation/host-owned release.
F10 delivery losses and short-gap misses retained; no comparative advantage claim.

S50 exit **Fly path reproducible and frozen** PASS; canonical
**S50 -> S60 — BENCHMARK_READY**. Code D077/D078 and protocol/data/labels/budgets
unchanged; no Code execution/calibration or second Fly tuning,KC/extra contestant.
No S60 work or S70 locked execution here. Rex/GPT independent D079 review precedes
new S60 dev-only conformance/fair-input/measurement work. Read
[journal](journal/2026-10-05-d079-a5-s50-fly-baseline-freeze.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079/checkpoint.json).


## D-080 — Independently accept D-079 Fly freeze; remain S60 BENCHMARK_READY (2026-10-05)

Rex/GPT independently audited GitHub/local D-079 commit
`33fbd00b6f57d2f5cea7c3560f1968fda5660c9c`. Frozen A5 Protocol V1, S20/S30,
D-077 Code and D-078 Code review are byte-unchanged. All D-079 committed-evidence,
Fly/source/config/protocol and immutable Code pins match actual bytes.

Fresh CPython 3.14.4 verification passes **13/13 Fly-specific** and **27/27 full
A5 tests**. PN24 matches the frozen old-weight/left-reduction/strict-threshold/
SILENCE/UNKNOWN recurrence with alpha=.05, beta=.01 and KC OFF.
Independent re-ranking reproduces M=325,105, 110 candidates, 26 qualified and
the exact selected theta `0x1.b27a5bdadee8fp-3` = 0.2121474434060144,
CALIBRATION_QUALIFIED, dev R=1, L=0.9484126984126985, Q=0,
J=0.9828042328042329. The post-freeze verifier independently recomputes all
candidate objectives/scheduler semantics and validates 688,128 full replay rows,
24/24 jitter pairs, SILENCE requests=0 and UNKNOWN violations=0.

A new frozen selected replay `rex-d080` runs through the original D-079
AppContainer broker without calibration or selection. It exactly reproduces
score SHA-256 `02ead86e7d8e25240be317757a5d361ada027d1b4ee026ad8e6243eb4253be98`,
state SHA-256 `2f42c346d80cc97e0a4976a6e54dc35e4049c6610e9850fc691d5d7328a18e76`
and quality SHA-256
`bb9addfc5757f0771813b2705ad29c0477be3090a41baad9f0be4d39de73d178`.
Fresh isolation again passes 36/36 ACCESS_DENIED=5 plus metadata/raw-proof/release
controls, zero capabilities, no inherited handles, one process and one core.

Windows CPU timing remains quantized at 15.625 ms, so no speed/cost/comparative
claim is accepted. F10's 26 delivery losses and F09 g=1 misses remain visible.

**Decision:** no D-079 blocker. S50 exit remains PASS; canonical state remains
**S60 — BENCHMARK_READY**. Both frozen baselines are immutable. Next work is a
new dev-only S60 harness/conformance/measurement session. No recalibration or
locked Code/Fly controller outcomes before S70. Read
[journal](journal/2026-10-05-d080-independent-d079-fly-review.md) and
[review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s50-d079-review-d080/checkpoint.json).


## D-081 — Hold S60 on local CPU measurement validity (2026-10-05)

Five fresh isolated synthetic probes on the complete D-079-pinned CPython3.14.4
runtime observe 15.625ms positive process CPU steps despite advertised100ns.
Raw p99=0 does not qualify per-tick p99<=10ms; CPU deltas exceed enclosing wall
intervals, preventing narrow update/request cost attribution. Independent offline
verification reconstructs 2,628,838 rows and170 native ACCESS_DENIED=5 probes.
Seven synthetic rejection tests pass. Source/isolation review accepts the final
diagnostic for a measurement blocker only; no controller ceiling failure inferred.

Decision: **S60 -> S70 BLOCKED; remain S60 — BENCHMARK_READY.** Exact V1 and
both D-077/D-079 baselines/configs/thetas stay immutable. No recalibration,
tuning, Code/Fly execution, dataset replay, locked contents/outcomes or comparative
claim. Final shared input/scheduler/logging/resources/warm-up/order/controller
conformance remains NOT_RUN/NOT_FROZEN. No timer substitution or versioned rollback
is silently enacted. Historical D-078/D-080 acceptance remains intact.

Next: Rex/GPT independently review D-081 evidence/source and resolve measurement
validity under unchanged Section8 before finishing the dev-only harness. If no
reference runtime supports it, seek an explicit versioned S10 protocol/runtime
decision. Do not start locked controllers. See
[journal](journal/2026-10-05-d081-a5-s60-timing-blocker.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081/checkpoint.json).


## D-082 — Validate D-081 timer diagnosis; S60 still fails on incomplete shared harness (2026-10-05)

Rex/GPT independently reviewed remote/local D-081 commit
`f0cb639ca971a103ddbf31e9b9b87e02df246321` after a clean fetch with
`main == origin/main`. Actual D-080 -> D-081 diff changes only lifecycle docs and
synthetic S60 timer-diagnostic infrastructure/evidence; frozen Protocol V1,
S20/S30 data/labels, D-077 Code source/config/theta, D-079 Fly source/config/theta,
metrics, budgets and gates are unchanged.

Committed D-081 evidence is independently reproducible: 7/7 timer rejection tests
pass and the offline verifier reconstructs 2,628,838 raw rows plus 170 native
ACCESS_DENIED=5 probes across five zero-capability/single-core processes. D-082
also performs a fresh synthetic-only recheck: 2,696,865 rows, 170 denials, and a
15,625,000ns positive process-CPU step/GCD in all five processes. No controller or
dataset is executed. The timer diagnosis is valid and is not a Code/Fly
quality/resource failure.

Frozen Protocol Section9 already classifies resolution-limited timing and
timer-limited denominators as INCONCLUSIVE. Therefore D-082 rejects D-081's timer
finding as a standalone S60 -> S70 execution blocker. Keep the frozen
`process_time_ns` method and raw logs; if S70 timing remains resolution-limited,
that cost/resource interpretation is INCONCLUSIVE and cannot support a speed/cost
advantage. Changing timer or batching would require explicit versioned protocol
work, but no such change is needed merely to finish the frozen harness.

Decision: **S60 exit FAIL; remain S60 — BENCHMARK_READY.** D-081 contains no final
shared Code/Fly input/decoder/guard/reset harness, paired byte proof, common
scheduler, deterministic logger, shared-harness frozen-output replay, controller
isolation, complete resource accounting or S70 warm-up/order/five-repetition
wiring; these remain NOT_RUN/NOT_FROZEN and are the actual S60 blockers. Preserve
both baselines and exact V1, finish those dev-only S60 gates, then perform a new
independent exit review. No recalibration or locked controller execution is
authorized before S70. Read
[journal](journal/2026-10-05-d082-independent-d081-s60-review.md) and
[review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d081-review-d082/checkpoint.json).


## D-083 — Owner replan: timer resolution does not stop S60/S70 path (2026-10-05)

Owner explicitly prioritizes practical latency over millisecond-resolution
measurement as a stop-work condition. Seconds-class full wall time remains
operationally interesting for the intended cheap pre-reasoning controller role.
Owner observations that current Luna High workflows can take far longer are
business context only; they are not A5 benchmark measurements and Luna remains
paused/out of frozen V1.

This decision does **not** amend A5 Protocol V1. The 10ms p99/100ms maximum,
`process_time_ns` method, Code/Fly algorithms/configs/thetas, dataset/labels,
attention budget, metrics and gates remain frozen. Resolution-limited CPU timing
must retain raw evidence and use the existing INCONCLUSIVE disposition; it cannot
support a speed/cost advantage. Full wall time remains separately reported as
already required by Section8 and may be used as operational business context.

Decision: timer resolution is no longer a prerequisite that halts S60 harness
work or forces an S10 rollback. Canonical state remains **S60 — BENCHMARK_READY**
because the actual shared Code/Fly fair-input/conformance/measurement harness is
unfinished. Next is a NEW Codex S60 completion session: build/prove shared bytes,
decoder/guard/reset, scheduler, logging, dev frozen-output replay, controller
isolation, resource accounting, F11/SILENCE/UNKNOWN conformance and complete
timing-order wiring. Then Rex/GPT performs an independent S60 exit review; only a
passing review opens S70 locked paired execution. Read
[journal](journal/2026-10-05-d083-owner-s60-business-priority-replan.md) and
[checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d083/checkpoint.json).

## D-084 — S60 shared harness completion (2026-10-05)

D-084 records completion of the dev-only shared Code/Fly harness under
unchanged A5 Protocol V1. The run covers 336 dev streams, five fresh
repetitions, and two frozen controllers: 3,360 fresh controller processes. It
counts 688,128 quality rows once and separately records 3,440,640 warm-up rows
discarded before quality scoring and 3,440,640 quality-verification rows. It
includes 240 F11 regular/jitter checks and 169,370 UNKNOWN-suffix rows across five repetitions with no
numeric update. Cached verification reports 688,128 frozen-replay rows with
zero mismatches and 3,440,640 quality rows with exact bytes. The six accepted
Code/Fly score, state, and quality hashes remain unchanged.

Strict current-host OS, CPU, interpreter, affinity, and timer attestation was
captured before launch. Isolation evidence is actual AppContainer native
`ACCESS_DENIED`; original protected files received no ACL changes. The first
partial stage stopped after 193 processes. Final2 stopped after 802 when
PowerShell interrupted the outer runtime. Completed child directories had been
revoked; a separate audited cleanup removed the remaining final2-owned SID
grants and exact temporary profile. The native ACL audit covered 16,761 paths
and passed: remaining owned-SID grants 0, `profile_deleted=true`,
`original_paths_modified=false`, and `icacls` return 0. Smoke3 passed ten
processes. Partial and smoke runs are mechanics evidence and are excluded from
the final counts.

Protocol V1, Code D-077/D-078, Fly D-079/D-080, the dataset, labels, budgets,
metrics, calibration history, and search pool remain unchanged. D-084 opens no
tuning, recalibration, threshold repair, locked input, locked controller
outcome, S70 execution, or winner claim. The frozen `process_time_ns` method
remains in force. Raw timing is retained; qualified timing values are null and
the timing/cost interpretation is INCONCLUSIVE. No speed or cost advantage is
claimed.

Structural numeric memory is distinct from measured aggregate RSS, which
includes common runtime, parser, guard, and logger overhead. An isolated
numeric RSS value cannot be derived by subtracting structural numeric bytes from
aggregate RSS.

Canonical state remains **S60 — BENCHMARK_READY**. The next required action is a
new independent Rex/GPT S60 exit review. Internal review and the verifier are
not that approval. S70 remains closed and no Code/Fly winner exists.

Evidence: [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/checkpoint.json),
[independent verification](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/independent-verification.json),
[source-risk review](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/source-risk-review.json),
[conformance](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/conformance.json),
[external artifact pins](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/external-artifact-pins.json),
and [execution source freeze](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084/execution-source-freeze.json).


## D-085 — Independent D-084 S60 exit FAIL on Final3 isolation clean-start ordering (2026-10-05)

Rex/GPT independently reviewed remote/local D-084 commit
`524f78fcfb70865661473f1aa03b8ac36d5bed37` after a clean fetch with
`main == origin/main` and divergence 0/0. D-083 -> D-084 changes no frozen
Protocol V1, dataset/labels, D-077 Code, D-079 Fly, selected thresholds, metrics,
budgets or gates. Twenty-seven frozen source/config/protocol pins rehash with
zero mismatches. Fresh CPython 3.14.4 conformance passes **54/54**.

Decision: **S60 exit FAIL; remain S60 — BENCHMARK_READY.** The blocker is the
partial-run cleanup chronology. D-084 records Final2 SID/profile cleanup before
Smoke3/Final3, but raw evidence shows Final3 first launch at 10:22:52 +07:00
while the cleanup script/log/receipt were created around 10:48, after at least
1,263 Final3 launches. The cleanup script requires the Final2 AppContainer
profile mapping to exist at invocation and deletes it only during that later
run. Current ACL/profile state is clean after the fact, but Final3 did not start
from the required demonstrably clean post-cleanup isolation state.

No locked controller was executed in D-085. S70 has not begun; no winner exists.
Timer resolution remains INCONCLUSIVE and is not the blocker. Preserve exact V1
and both frozen controllers without recalibration or repair. Next: prove/pin
absence of the stale Final2 SID/profile/grants before preflight, run a new
dev-only S60 final stage in a new external destination, rerun full verifier plus
54-test conformance, then request a new independent S60 exit review. Read the
[D-085 journal](journal/2026-10-05-d085-independent-d084-s60-exit-review.md) and
[review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d084-review-d085/checkpoint.json).


## D-086 — Owner lean S60-to-S90 replan (2026-10-06)

Owner directs that A5 stop accumulating optional S60 assurance work and move
as directly as possible toward the locked evidence needed for a business/research
decision. This is a process replan only; A5 Protocol V1, D-077 Code, D-079 Fly,
dataset, labels, thresholds, metrics, budgets and `process_time_ns` stay frozen.

D-085's blocker is treated narrowly: Final3 cannot certify S60 because Final2
SID/profile cleanup occurred after Final3 had begun. The replacement run must add
only the missing pre-launch proof: frozen pins match; Final2 profile/mapping is
absent; Final2 SID ACL grants are zero on its declared owned roots; no known
Final2 process is alive; the replacement destination is new; and one timestamped
clean-start receipt is completed and hash-pinned before controller process 1.

Then reuse the unchanged D-084 dev harness for 336 x 5 x 2 fresh processes, run
the existing full offline verifier and 54-test conformance suite, and request one
independent S60 exit review. A new S60 blocker is valid only if it comes from an
existing frozen requirement or a newly observed empirical violation; optional
new gates or a standalone replacement S60 framework are not authorized.

If the D-085 defect is closed and existing S60 requirements pass, transition to
S70. S70 executes the frozen locked benchmark; S80 analyzes only predeclared
Cost/Time/Quality gates; S90 applies the frozen stop rule. If Code matches or
dominates Fly on usable quality, time and resources, park A5 rather than retune
it. If Fly passes a declared non-dominated advantage gate, record only that
bounded regime. New hypotheses belong to later versioned protocols.

Read [D-086 journal](journal/2026-10-06-d086-owner-lean-s60-to-s90-replan.md).

## D-087 — Lean corrective S60 replacement complete; independent review pending (2026-10-06)

One replacement dev run under D-086 completes with the unchanged D-084 broker:
336 streams x 5 repetitions x 2 controllers = 3,360 fresh processes, exit 0.
The full existing offline verifier passes; CPython 3.14.4 conformance passes
54/54 with zero failures/errors/skips. All six accepted D-077/D-079 hashes
reproduce, and the complete execution source/runtime freeze is byte-identical
to D-084. No scientific artifact, threshold, metric, budget or timer changed.

The D-085 chronology defect now has pinned replacement proof. Final2 profile/
mapping is absent; native ACL inspection finds zero Final2 SID matches on
16,765 audited paths; no known Final2 process remains; the destination was new;
and the receipt hash and detached binding precede broker preflight and process 1.
Hash finalization precedes native process creation by 34.1236478 seconds.
No separate or Final2 cleanup ran during the certifying run; normal D-084
revocations/profile close are unchanged. The first evidence-query check failed
before any launch and is preserved; a fresh complete check resolved absent/
reused historical PIDs through CIM creation time. There was one controller run.

Decision: **remain S60 — BENCHMARK_READY, pending fresh Rex/GPT independent
exit review**. Codex does not approve S60 -> S70. D-084 Final3 remains rejected
certifying evidence under D-085. Root source reuse attestation is not independent
exit approval. Locked contents/outcomes stay closed and no winner exists.
Fine CPU timing/cost remains INCONCLUSIVE under unchanged process_time_ns.

Next review should answer D-086's three questions, without optional new gates:
chronology closure; existing full harness/verifier/conformance acceptance; and
frozen artifact/locked boundary integrity. Only a passing independent review
opens S70, followed by frozen S80/S90. Preserve a negative result and park A5
if Code matches/dominates Fly; do not retune to manufacture a Fly win.

Evidence: [D-087 journal](journal/2026-10-06-d087-lean-corrective-s60-replacement.md)
and [checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087/checkpoint.json).


## D-088 — Independent D-087 S60 exit PASS; open S70 (2026-10-06)

Rex/GPT independently reviewed D-087 commit
`6efd0f494f25d1d4055c42011ce9098ebe4c724b` under the D-086 lean review rule.
The D-085 clean-start chronology defect is closed: raw receipt/pin/preflight/
first-launch evidence proves the clean-start proof was pinned before controller
process 1 by 34.1236478 seconds. The passing receipt reports Final2 profile/
mapping absent, zero SID ACL grants across 16,765 paths, 802 historical identities
checked with zero live identity matches, and no cleanup during the certifying run.

D-088 independently reran the full D-084 verifier against the raw D-087 stage;
it returns PASS and reproduces the committed 316,789-byte SHA-256
`5c239d559d49c80d8fa722e604965d76f2f3e7610b69638cd70677a8e21ad4b2`.
Fresh CPython 3.14.4 conformance passes 54/54. D-086 -> D-087 changes no frozen
Protocol/Code/Fly/data/metric/harness source, and locked_contents_opened remains
false. Fine CPU timing/cost stays INCONCLUSIVE.

Decision: **S60 exit PASS; canonical S60 -> S70 — RUNNING.** D-087 is the
certifying S60 replacement; D-084 Final3 remains rejected historical mechanics
evidence. **S70 locked execution has NOT yet begun.** No winner exists.

Next: a new Codex S70 session executes only the frozen locked Code/Fly benchmark,
then hands complete raw results/run manifests to S80 analysis. No post-freeze
tuning or protocol extension is authorized.

Read [D-088 journal](journal/2026-10-06-d088-independent-d087-s60-exit-pass.md)
and [review checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s60-d087-review-d088/checkpoint.json).

## D-089 — Frozen S70 locked stage aborted; preserve partial evidence (2026-10-06)

The authorized frozen S70 execution began in a new external stage. Native Codex
filesystem/terminal/git tooling was used under the owner's tooling clarification.
Only host state/split/count/provenance bindings were applied externally to the
accepted harness. Original protocol, contestants/configs/thresholds, worker,
scheduler, metrics, `process_time_ns`, native launcher and runtime pins remain
unchanged. Warmup and frozen ordering/repetition rules are preserved.

The stage completed 5,039 successful process records of the required 8,960.
Fly entry 503, repetition 4, then exited 1 before controller import or warmup:
the frozen bootstrap could not read `control/probe-release.json`
(`PermissionError 13`). The broker aborted the entire stage, exit 1.
`complete.json` is absent; full structural verification and post-run conformance
were not invoked. No complete-run PASS or S70 exit is claimed.

The bounded read-only investigation establishes a mechanical metadata-read
availability failure, with unresolved transient cause. No leak is evidenced;
post-abort checks found no live broker/workers or matching inspected container
profile entries. Post-abort ACLs cannot establish the permission state at failure.
All raw files and ancillary receipts are retained and hash-pinned. Partial output
is excluded from accepted completed-run evidence and is not merged or resumed.

Decision: **remain S70 — RUNNING, aborted/incomplete**. S70 locked execution
began; no accepted complete locked evidence exists and S80 is not opened. No
winner, quality, CI, safety/advantage or timing/cost analysis occurred. D-087
remains accepted certifying S60 evidence; D-084 Final3 remains rejected.

The frozen broker defines whole-stage abort, without continuation/skipped
updates, and no documented automatic restart. The owner's requirement to follow
frozen failure/restart semantics does not supply an explicit fresh-run policy.
Codex therefore preserves the failure checkpoint and requests an owner/Rex
decision on an unchanged whole-stage restart, rather than silently adding retries
or starting another stage. No mechanical repair is authorized here. This is
an authorization boundary for this incident, not a new scientific assurance gate.

Evidence: [D-089 journal](journal/2026-10-06-d089-s70-locked-execution.md) and
[aborted checkpoint](experiments/LAB-001-fly-characterization/manifests/a5-s70-d089-aborted/checkpoint.json).


## D-090 — Authorize one fresh S70 whole-stage restart (2026-10-06)

Owner/Rex authorizes exactly one fresh S70 whole-stage restart after D-089's
mechanical bootstrap metadata-read abort. The restart decision is made without
quality/replay/timing/numeric/comparative outcome analysis from the partial stage.

D-089 remains preserved audit-only failure evidence. Its 5,039 successful partial
process records must not be resumed, merged, selected, scored, or used in S80
quality/time/cost/CI/advantage calculations.

The fresh stage must use a new external destination and rerun the full frozen
896 x 5 x 2 = 8,960-process schedule under unchanged Protocol V1, contestants,
thresholds, dataset, labels, ordering, scheduler, worker, launcher, runtime,
metrics, budgets and process_time_ns. No individual-child retry, skip, repair or
scientific change is authorized.

After a complete stage, run the existing S70 verifier/conformance and stop before
S80. If this one authorized restart also aborts, preserve it and return for a new
decision; do not launch a third stage automatically.

Read [D-090 journal](journal/2026-10-06-d090-owner-rex-s70-whole-stage-restart-authorization.md).

## D-091 — Complete fresh S70 restart; ready for S80 (2026-10-06)

D-091 completes D-090's exactly one authorized fresh whole-stage restart under
unchanged A5 Protocol V1: 896 locked streams (832 primary
plus 64 F11 twins), 5 repetitions, two controllers,
8960 fresh processes, and 4480 pair records. `complete.json`
exists; structural verification passes and conformance passes 54/54.

D-089 remains audit-only aborted evidence and is excluded from S80. No
comparative CTQ result, CI, advantage claim, or winner has been computed.
Timing/cost remains INCONCLUSIVE under frozen `process_time_ns`.

Decision: **S70 — RUNNING -> S80 — ANALYZING**, with
`S80_analysis_started=false`. Next is fresh Rex/GPT S80 analysis under frozen
Protocol V1, with F11 regular quality scored once, twins treated as invariance,
and frozen denominators/CI/safety/advantage gates. No tuning is authorized.

Evidence: [experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/checkpoint.json),
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/verification.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/verification.json),
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/conformance.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/conformance.json), and
[experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/external-artifact-pins.json](experiments/LAB-001-fly-characterization/manifests/a5-s70-d091/external-artifact-pins.json).


## D-092 — S80 locked analysis: no declared Fly advantage (2026-10-06)

D-092 completes reproducible Cost/Time/Quality analysis of D-091 only; D-089 is
excluded. Both controllers pass safety. Code and Fly each have 1.0000 material
onset recall and 0.0000 stable request rate, but deadline delivery is 0.995536
for Code and 0.933036 for Fly. Fly-minus-Code delivery difference is -0.0625,
95% CI [-0.072917,-0.050595]. Quality advantage FAILS and no subgroup advantage
passes.

The difference is concentrated in F10: both request 192/192 onsets, while Code
delivers 186/192 and Fly 102/192. Fly emits much more transient traffic
(62,688 primary requests versus 11,925 for Code overall), creating scheduler
denials under the common 4/64 budget.

Fly still passes the declared F01 habituation and F09 g=256 recovery dynamics
gates. Fine CPU cost is INCONCLUSIVE under D-083/frozen handling. Full-wall
median is descriptively 70.082 ms for Fly versus 154.183 ms for Code, and Fly
has smaller structural memory, but those observations cannot be promoted into a
formal cost/speed advantage.

Decision: analysis gate is complete and canonical state advances **S80 -> S90**.
D-092 recommendation is **park A5 without retuning** because no declared Fly
quality or cost advantage passed. A new latency/attention experiment, if desired,
must be a separately frozen protocol.

Read [D-092 journal](journal/2026-10-06-d092-s80-locked-analysis.md).


## D-093 — Archive A5 and open LAB-002 Social News Radar at S10 (2026-10-06)

**Decision:** Accept the D-092 S90 recommendation. Park A5 without retuning and
record **A5 S90 -> S99 — ARCHIVED**. Then open the separate
**LAB-002 Social News Radar** experiment at **S10 — LAB_READY** as the sole active
canonical experiment.

LAB-002's newsroom question is whether a cheap stream-first social radar can
reduce downstream LLM/editorial workload while preserving the stories worth
investigating. Its North Star is **minimize LLM workload while preserving story
recall**.

The intended path is social/community stream -> cheap shared normalization and
topic/cluster construction -> shared numeric signal -> Code/Fly/(optional frozen
Code+Fly) radar -> shortlist -> LLM/editor investigation and writing.

Fly is not a raw-language judge or writer. Route-All->LLM is a downstream
workload/cost reference, not a radar contestant.

The owner's $0 experimental acquisition/reproduction rule is carried into
LAB-002. Do not rely on paid APIs, trials, credits, historical add-ons or sales
evaluation access. Source availability/terms from earlier D-035/D-036 work must
be freshly verified before selection.

D-093 freezes the business direction only. LAB-002 Protocol V1 is **not frozen**.
S10 must still freeze the source, causal replay semantics, cheap cluster unit,
signal schema, contestants, blind reference labels, dev/locked split, Story
Recall vs LLM Workload metrics and numeric stop criteria.

**Reason:** A5 answered its bounded mechanism question and produced no declared
Fly advantage. Retuning it would contaminate the locked result. The owner's
actual business use case is earlier in the newsroom stack: cheaply watching
social attention and deciding when expensive LLM reasoning should wake up.

Read [D-093 journal](journal/2026-10-06-d093-archive-a5-open-lab002-social-news-radar.md)
and [LAB-002 S10 Plan V0](experiments/LAB-002-social-news-radar/S10_PLAN_V0.md).


## D-094 — LAB-002 S10 source choice and Protocol V1 draft (2026-10-06)

Fresh 2026 review selects **Bluesky Jetstream live** as the provisional source
for continued LAB-002 S10 development. This is not a Protocol V1 freeze.

Current official/provider documentation and a local no-auth live probe support a
$0 prospective first-observed path for posts and native reposts. Hacker News
remains the fallback. Reddit is rejected for this POC because current 2026
Developer/Data API terms restrict business/monetized use absent separate
permission/agreement; Stocktwits still does not accept new API registrations;
Mastodon is not selected because the visible public/federated surface and auth
requirements are instance-dependent.

A short 20.008-second mechanics probe observed 1,353 Jetstream messages: 743
post commits and 601 repost commits. A deliberately simple lexical feasibility
cluster over 277 declared-English post creates produced 272 clusters, with only
three multi-post clusters. This is not a clustering benchmark; it is sufficient
to reject an immediate lexical-only freeze and to elevate native repost/quote
target URI, exact text and canonical URL as strong anchors before bounded lexical
fallback.

Decision: keep canonical state **S10 — LAB_READY** and create a non-frozen
Protocol V1 draft. The proposed shared numeric signal stays small; Code and Fly
receive the same causal numeric sequence and maintain their own temporal state.
Current V1 recommendation is to omit Code+Fly unless a deterministic hybrid rule
is deliberately added before S20.

Proposed, not frozen, business gates are >=95% Story Recall within 30 minutes
with >=50% downstream workload reduction to justify continuation and >=70% for a
pilot-worthy result. Fly continues only for a declared non-dominated result
versus Code.

Before S20, run a bounded development-only Jetstream capture and pass source
continuity, strong-anchor plus lexical-fallback cluster audit, two-account
eligibility safety, reference-volume, split, tokenizer, calibration-budget and
owner numeric-gate review. No Code/Fly benchmark, locked data or newsroom
performance claim is opened by D-094.

Read
[the D-094 journal](journal/2026-10-06-d094-lab002-s10-source-cluster-protocol-draft.md),
[source review](experiments/LAB-002-social-news-radar/S10_SOURCE_FEASIBILITY_2026.md),
and
[Protocol V1 draft](experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md).


## D-095 — Keep LAB-002 in S10 after bounded development evidence (2026-10-06)

**Decision:** Retain **S10 / LAB_READY / UNFROZEN**. Do not freeze Protocol V1
or enter S20 from this checkpoint. D-094's numeric gates remain proposals and
are not relaxed.

The original 35-minute East primary/shadow capture supports bounded acquisition,
reconnect, causal folding and deterministic replay. Its 99.4996% connected wall
fraction and zero differential omissions do not establish upstream completeness.

Conservative stratified pair precision is 45.8955%, below the proposed 90%.
Global reference-story fragmentation and >=30 unique ROUTE-story sufficiency
remain unmeasured. The 6h+24h+24h split has storage scenarios but no established
full-duration memory/replay or reference-workload feasibility.

Seventeen of 32 financial-enriched, fully-followed single-account snapshots are
ROUTE under the investigation rubric. This conditional internal same-model
evidence is not verified scoop prevalence, but it prevents treating the hard
two-account rule as a demonstrated safe reference boundary. Preserve potentially
material single-source cases in the reference universe. Test the existing
account-count signal as supporting evidence rather than silently excluding such
truth cases to improve recall; no replacement rule is frozen here.

Prioritize a separate bounded S10 repair/probe of broad URL and short-text
anchors, observed causal quote context, bounded state/replay and explicit
business/reference scope. Fresh Rex/GPT must independently review this checkpoint
and pinned external cases before any freeze decision. No Code/Fly tuning,
locked evaluation, paid acquisition/embedding or A5 retuning is opened.

Read [D-095 report](experiments/LAB-002-social-news-radar/S10_DEVELOPMENT_FEASIBILITY_D095.md)
and [D-095 journal](journal/2026-10-06-d095-lab002-s10-development-feasibility.md).


## D-096 — Independent D-095 review; keep LAB-002 S10 unfrozen (2026-10-06)

Fresh Rex/GPT independently accepts D-095 as **bounded S10 development evidence**
but rejects any Protocol V1 freeze or S10 exit.

Fresh validation passes: 37/37 social-radar tests, all 15 committed artifact pins,
and a rerun of the exact pinned external live validator against the original East
primary/shadow evidence. The new external validator receipt exits 0/status ok and
reconfirms 170,639/169,240 captured events, 45,346 accepted assignments, 6,080
valid native reposts, 8 updates, 578 deletes, zero invalid accepted reposts and
the exact D-095 assignment hash.

Independent reconstruction of saved blind labels exactly reproduces conservative
pair precision 0.45895497899894994. Even counting every UNCERTAIN pair as SAME
would give only 0.727196906720336, so the unchanged 0.90 clustering proposal
fails robustly. Do not lower the gate.

The reported 17/32 ROUTE labels in the financial-enriched single-account sample
also reconstruct exactly, but D-096 spot review finds several final ROUTE cases
are commentary/opinion rather than clean new-event observations. Therefore this
sample is only a qualitative warning that a hard two-account reference exclusion
is not demonstrated safe; it is not a prevalence or recall estimate. Preserve
potentially material single-source cases in the reference universe and tighten
the independent reference rubric/process before freeze.

D-096 also identifies a source/time contract repair. D-095's numbered legacy
`jetstream2.us-east.bsky.network/subscribe` evidence carries no cursor/seq and
uses timestamp overlap. A fresh probe of the canonical unnumbered
`jetstream.us-east.bsky.network/subscribe` v1-compatible JSON path returns a
monotonic cursor. Current Jetstream documentation distinguishes the monotonic
sequence/witnessed time from display/indexed `time_us`. The current development
Clusterer uses `time_us` for lexical recency, rolling eligibility and decision
buckets. Before freeze, declare a first-observed causal decision clock and use
sequence cursor for resume/order where available; retain `time_us` as metadata
rather than the sole causal window clock.

Repair broad/root/profile URL anchors, short/generic exact-text anchors, and
blind audit context for already-observed quote targets. The 2,926–5,852
two-pass judge-hour scenario also means the full active-unit reference design is
not practical; S10 must define a bounded contestant-independent business/reference
universe before locked acquisition.

Decision: **remain S10 / LAB_READY / UNFROZEN**. Next is one separate bounded
repair/probe, then another independent freeze-readiness review. No Code/Fly
tuning, locked evaluation, gate weakening, paid preprocessing or A5 retuning.

Read [D-096 journal](journal/2026-10-06-d096-independent-d095-review.md) and
[D-096 checkpoint](experiments/LAB-002-social-news-radar/manifests/d096-independent-d095-review/checkpoint.json).


## D-097 — Bounded repair is reproducible; source/cluster/reference exit remains open (2026-10-07)

LAB-002 remains **S10 / LAB_READY / UNFROZEN**; A5 stays S99. This authorized
development block does not implement/tune Code/Fly, capture locked data, benchmark
contestants, freeze the split/protocol or weaken numeric gates.

Use the canonical unnumbered Jetstream v1-compatible JSON development path.
Cursor is inclusive same-instance resume/order/comparator metadata; captured
local receive nanoseconds drive recency, account windows, activity buckets and
causal route-time basis. Keep provider time_us as metadata. No automatic v2
migration. Strict cursor/domain/version/operation checks and causal quote packet
transport are tested; source cross-review issues were fixed before new labels.

Corrected 210-second primary/continuous-shadow capture observes 20,661/20,655
events and 20,544 common-range unique commits each, missing 0/0. Three primary
reconnects redeliver and catch up deterministically. The primary 97.4758%
connected-wall fraction **fails unchanged 99% proposal**. Upstream shared loss
and v1 below-floor clamping remain unknown; flushing is not crash durability.

Guarded URL/text and deterministic lexical repair has fresh blind conservative
pair precision **0.7649602900552486**; all UNCERTAIN as SAME reaches only
**0.7878409875690607**. The **0.90** proposal fails robustly and stays unchanged.
Exact: 26 SAME/3 DIFFERENT/3 UNCERTAIN; URL: 16/16/0; other: 28/4/0, each n=32.
Seven disagreements are explicitly adjudicated. No post-label tuning or
score-based replacement/resampling. Recurring URL/hashtag surfaces, opaque links,
generic lexical grouping and inherited quote grouping remain repair targets.

Canonical and larger immutable D-095 local-clock diagnostic replays each have
identical assignments/documents/packets/maps twice. The larger repaired run has
38,680 original cards, 37,147 clusters and 97.9191% singleton clusters; hidden
account-count exclusions = 0. Cross retrieval 7 SAME/52 DIFFERENT/5 UNCERTAIN
of 64 shows sampled fragmentation; global story fragmentation/recall remains
unmeasured. Root tests 62/62 pass. This same-model audit/cross-author review does
not constitute independent Rex/GPT or freeze approval.

Recommend complete all-member social review in a predeclared issuer DID/domain
corporate beat, retaining singles, no-link issuer posts and causal revisions.
Semantic event descriptors define story IDs independently of predicted clusters;
earliest causal ROUTE sets local route time. Optional registry cross-check
cannot introduce unobserved social stories. Wider residual card sampling is
diagnostic, not weighted unique-story recall; waste samples shared causal units
before contestant outputs.

The label-free ten-domain probe finds 28 exact-deduplicated create cards/35min,
projected 1,152/day above illustrative complete-review cap 400. Actual DID/domain
cohort, no-link/revision workload, unique positive story count and judging
performance remain unknown. The 880-unit scenario assumes 14.7–29.3 two-pass
hours plus adjudication. Observed replay RAM about 314 MB / 210s and
2.04–2.16 GB / 35min does not prove full-duration capacity. Minimum 30 stories
and 6h + 24h + 24h stay open.

Next: fresh Rex/GPT independent review of D097 development pins/method/results,
then a separate declared S10 repair/reference-volume feasibility block. No
Protocol V1, locked acquisition or S20 until all exit items are explicit and
independently approved.

Read [D-097 report](experiments/LAB-002-social-news-radar/S10_REPAIR_PROBE_D097.md),
[reference plan](experiments/LAB-002-social-news-radar/S10_REFERENCE_DESIGN_D097.md),
[journal](journal/2026-10-07-d097-lab002-s10-repair-probe.md) and
[checkpoint](experiments/LAB-002-social-news-radar/manifests/d097-s10-repair/checkpoint.json).


## D-098 — Independent D-097 review; keep LAB-002 S10 unfrozen (2026-10-07)

Fresh Rex/GPT independently accepts D-097 as reproducible bounded S10 repair
evidence, but rejects Protocol V1 freeze and S10 exit.

Fresh checks pass: 62/62 social-radar tests, 43/43 committed D-097 artifact pins,
306/306 external catalog pins, and a new end-to-end replay from the canonical
D-097 primary/shadow archives. The new replay reproduces D-097's assignments,
documents, blind packets and hidden map byte-for-byte.

Independent label reconstruction reproduces conservative pair precision
0.7649602900552486; even treating every UNCERTAIN as SAME gives only
0.7878409875690607. The unchanged 0.90 proposal therefore still fails robustly.
The repair is directionally credible and was predeclared, but singleton-cluster
fraction rises to 97.9191%, so merge precision alone cannot establish better
clustering while global story fragmentation remains unknown.

D-098 finds one concrete remaining URL-normalization defect: 14 of the 16 final
URL-stratum DIFFERENT pairs share one or more `bsky.app/hashtag/...` navigation
URLs, which are still treated as decisive specific URLs. Recurring live/stream
surfaces also create false merges. Fix these only in a separately declared
development block and validate on a new blind sample; do not rescore D-097.

D-097's primary connected fraction 97.4758% is largely caused by the deliberately
forced reconnect stress configuration: about 1.268 seconds initial handshake plus
3.987 seconds across three forced reconnect gaps explain essentially all local
downtime. The continuous shadow is 99.3858%. Keep the 99% standard but separate
steady-state availability from forced-resume correctness; upstream completeness
remains UNKNOWN.
D-098 also finds that D-097's proposed complete corporate reference surface is
not yet business-valid when root-domain links from arbitrary authors are unioned
with official issuer accounts. In the fixed ten-domain probe, 27 of 28 matches
are amazon.com links from four authors; a bounded raw spot check shows affiliate/
product promotion rather than Amazon corporate disclosure. The probe also scans
literal text URLs only and does not establish facets/embed, issuer-DID, no-link or
revision volume.

Keep D-097's useful reference principles—contestant-independent enumeration,
single-source preservation, cluster-independent story IDs, first local ROUTE time
and scoped recall—but separate an **issuer-owned primary lane** (official DIDs and
vetted issuer-owned disclosure endpoints) from arbitrary third-party domain-link
material, which remains residual/discovery evidence unless a separate
deterministic inclusion rule is justified.

Decision: **remain S10 / LAB_READY / UNFROZEN**. Do not run another
pair-precision-only tuning loop. First establish a practical label-free issuer
reference surface, then make one declared URL/navigation repair and use a new
development interval to measure both cluster precision and reference-story
fragmentation/coverage together. A longer steady-state canonical source lane,
actual judging workload and >=30 unique ROUTE-story plausibility must be known
before choosing the fixed split or freezing Protocol V1.

No Code/Fly tuning, locked acquisition, paid preprocessing, gate weakening,
source expansion or A5 retuning is opened.

Read [D-098 journal](journal/2026-10-07-d098-independent-d097-review.md) and
[D-098 checkpoint](experiments/LAB-002-social-news-radar/manifests/d098-independent-d097-review/checkpoint.json).


## D-099 — 2026-10-07 — empty issuer frame blocks joint-quality readiness

Completed a separately declared fresh 1,200-second reference-volume/joint-quality
development block. Canonical no-forced capture: 107,867 events, archive checks
pass; full-wall connected coverage 98.97363659%
fails unchanged >=99%. Two metadata-verified issuer DIDs yield zero scored primary
cards and zero ROUTE stories, so primary precision/coverage/fragmentation remain
null and >=30-story plausibility is unestablished. Global create pair precision
10.52940324% is diagnostic and does not establish issuer-story joint quality.
24 residual cards audited; actual timing/disagreement/adjudication recorded.
89 tests pass and all ten fresh replay/reference/joint outputs reproduce exactly.

The prelabel structural URL repair and scope remain sealed; no tuning on fresh
labels. Primary membership excludes arbitrary third-party domain links. Exact
prelaunch metadata bodies are only 20/28 retained after an accidental refresh;
eight originals are unavailable, including issuer DNS/corporate-root bodies.
Fixed roster snapshot/checks retained; later replacements cannot repair original
evidence loss. This is a provenance audit limitation, not a successful pin check.

Stay **S10 / LAB_READY / UNFROZEN**. A5 S99 unchanged. Next: independent Rex/GPT
review of this evidence and limitations, then separately predeclare useful issuer
supply/workload and >=30-story plausibility and steady-state availability work.
No freeze, S20, locked acquisition, Code/Fly, relaxed thresholds or source expansion.

Evidence: `experiments/LAB-002-social-news-radar/S10_REFERENCE_QUALITY_D099.md`,
`manifests/d099-reference-quality/checkpoint.json` under that experiment and
`journal/2026-10-07-d099-lab002-reference-quality.md`.

## D-100 — fresh source rerun remains S10 (2026-10-07)

D-100 retained 1 source-only capture attempt(s) and selected
`attempt-1`. Full-wall source coverage is 0.9982217133146059; pooled
coverage is 0.9982217133146059. A retry-conditioned no-drop result is not an
unbiased provider-availability estimate, and no whole-host outage is proven.

The scored 1080.0-second window contains 28757
declared-English cards; primary cards/ROUTE stories are 0/
0, so primary coverage/fragmentation remain null where the
denominator is empty. Full-capture singleton fraction 0.9828861119183699
is a separately scoped descriptive quantity. Internal label instability,
clustering/reference results, and source availability remain distinct evidence.

Proposals .90/.20/.99 are unchanged. Optional all-UNCERTAIN-as-SAME sensitivity
is point-estimate only with an empty-population guard. Automated judging timing is
not human judge-hours; same-model contexts are not Rex approval. The fixed
source/rubric/legacy seeds are unchanged, prelaunch/prejudge receipts recorded labels_opened=false before judging, and D099's
lost originals remain unrecovered. Stay S10 / LAB_READY / UNFROZEN; request
Rex review after the coherent commit/push.

Accepted finalizer wall time is 634.2760694 seconds;
preserved operational-invalid attempts add 275.8005555 seconds
under `operational-invalid-passes.json`, with quality-based selection false. Total
automated judging wall time including those attempts is 910.0766249 seconds.

## D-101 — Rex independent D100 review: source passes, freeze blocked (2026-10-07)

Independently accept D100 commit c2918800121bb2c92dce222f4521f77f54209ffa as
reproducible bounded S10 evidence and the requested no-drop source interval.
Seven committed artifact pins,159 external pins,28 source seals, all raw frame
hashes/chain/cursors/order,28 retained metadata bodies and the unchanged2-DID
roster pass. Source/test implementation is unchanged from D099; fresh89 tests
pass and an independent raw replay/reference/joint build reproduces10 content
outputs exactly. Strict saved-label/adjudication validation and finalization
reproduce the complete aggregate/label-map.

One connection/no error/retry/drop and .9982217133146059 full-wall coverage pass
the unchanged.99 proposal for this bounded interval. D099 proves a WebSocket
disconnect, not a whole-host outage or a causal explanation of quality failures.
Upstream completeness and fsync/crash durability remain unclaimed.

Freeze is **NO**. Conservative global pair precision .8413685602720745 and
all-UNCERTAIN-as-SAME .8655529663685603 both fail.90. Common form/radio URLs
remain decisive anchors in inspected distinct-event merges. Primary cards and
ROUTE stories are0; independent full-raw author scan confirms no sealed issuer
events. Primary precision/coverage/fragmentation remain null. Residual2 ROUTE
cannot fill primary; >=30 unique primary ROUTE supply/duration is unestablished.
Accepted-pass disagreements77/120 prevent treating reproducibility as human gold.

The invalid firstB is actually rejected for one missing/non-string reason; all3
pins are retained and whole-pass replacement on identical packet/rubric was
predeclared. Accepted pass-wall sum634.2760694s plus invalid275.8005555s totals
910.0766249s; elapsed workflow903.287392s is separate and neither is human hours.
MetadataD100 is a complete prelaunch retained later-refresh snapshot, not
recovery of D099's8 lost original bodies. Fresh context isolation is declared,
not fully technically attested by saved judgment JSON.

Remain **LAB-002 S10 / LAB_READY / UNFROZEN**, A5S99 unchanged. Next is a
separately predeclared useful issuer supply/reference workload/duration plan
and joint-quality repair on nonempty reference, not another blind short rerun
or pair-only tuning loop. Do not lower.90/.20/.99, open S20/freeze/CodeFly/locked
acquisition/source expansion, change D100 labels/results, or retune A5.

Read [D101 report](experiments/LAB-002-social-news-radar/S10_REVIEW_D101.md),
[journal](journal/2026-10-07-d101-rex-d100-review.md) and
[checkpoint](experiments/LAB-002-social-news-radar/manifests/d101-rex-review/checkpoint.json).


## D-102 — Replan LAB-002 around causal historical replay (2026-10-07)

**Decision:** keep **LAB-002 / S10 / LAB_READY / UNFROZEN**, preserve D-094
through D-101 as historical development evidence, and change the default
scientific execution strategy from prospective-live-first to
**historical-replay-first**.

D-101 proves one bounded live source-health interval can meet the local >=0.99
connected-coverage proposal and replay reproducibly, but its sealed two-issuer
primary frame contains zero cards and zero ROUTE stories. Waiting for useful
future posts is therefore not a necessary or efficient prerequisite for the
scientific test.

Fresh 2026 official Jetstream documentation confirms a full-network sealed archive,
monotonic sequence numbers, witness timestamps, bounded archive planning and
snapshot-only replay. Historical replay is causal when sequence order is preserved
and state at sequence N uses no evidence from later sequences.

Separate the source roles:

- **Live = transport/source health:** availability, reconnect/resume, durability
  boundaries and optional archive-to-live seam.
- **Historical sealed replay = scientific quality arena:** clustering,
  reference-story construction, later Code/Fly development and locked evaluation.

For historical replay, use Jetstream sequence as ordering identity and archived
witnessedAt as the first-observed causal story clock. Provider/display time remains
metadata; local download/replay wall time measures compute only.

The first D-102 feasibility dataset will be one deterministic recent **fully sealed
48-hour** historical window. Its sealed tip, witness-time bounds, sequence bounds,
filters and planner evidence must be pinned before semantic labels. No searching
multiple windows for favorable news density or scores. Once opened, this window
is permanently development-only.

Before labels, compare predeclared business/reference surfaces using deterministic
metadata/workload only. ROUTE labels, story quality, cluster scores, contestant
output and future outcomes cannot select the surface.

D-101's clustering failure remains binding: conservative precision
0.8413685602720745 is below the unchanged 0.90 proposal. The historical block
must measure pair precision and independent reference-story fragmentation/coverage
together; precision obtained by excessive singleton splitting is not sufficient.

Before S20, freeze a deterministic **disjoint historical development/locked
window rule**. Locked bounds must be sealed before locked labels or contestant
outcomes. If a locked interval is underpowered, report inconclusive rather than
extending/replacing it after outcomes.

No Code/Fly tuning, benchmark, locked evaluation, gate weakening, paid historical
source, source expansion or A5 retuning is opened by D-102.

Read
[D-102 plan](experiments/LAB-002-social-news-radar/S10_HISTORICAL_REPLAY_PLAN_D102.md)
and
[D-102 journal](journal/2026-10-07-d102-historical-replay-first-replan.md).

## D-103 — News Value is hidden truth, not a pre-radar semantic oracle (2026-10-07)

Owner corrected a planning drift in LAB-002. The intended product is a cheap
radar that decides which social stories deserve expensive LLM/editor attention.
A design that first asks an LLM/semantic model for News Value, impact, relevance,
or importance and then lets Code/Fly threshold that answer does not test the
target product.

**Decision:** keep **LAB-002 / S10 / LAB_READY / UNFROZEN** and retain D-102's
historical-replay-first strategy, but make the pre-radar boundary binding.

Before Code/Fly emits a radar decision:
- no LLM may classify, summarize, or score the stream;
- no pretrained semantic embedding/reranker may supply an answer-like shortcut;
- no News Value/impact/importance/authority/market-relevance scalar may be
  supplied as contestant input;
- no hidden labels, later outcomes, future hydration, or answer-derived keyword
  rules may leak into the shared evidence.

Code and Fly receive the same bounded, deterministic, causal evidence-only
representation. Candidate evidence includes temporal activity plus deterministic
sparse representations of observed source identity, normalized text tokens,
URL host/path structure, and native repost/quote/anchor relations.
The exact encoding dimension and resource bound remain S10 work and must freeze
before S20.

News Value theory remains important on the hidden teacher/evaluator side. It
guides ROUTE/WATCH/IGNORE/UNCERTAIN judgment and may produce hidden reason tags:
material change, trader consequence/materiality, magnitude, novelty, timeliness,
prominence/relevance, and evidence credibility. Neither the tags nor a derived
score are contestant inputs.

The prior EWMA/CUSUM-only Code candidate is reopened as an S10 protocol question:
the strong Code baseline must be capable of learning from the same evidence-only
representation rather than being structurally limited to activity spikes. Fly
receives identical evidence and retains its candidate temporal
habituation/re-novelty role. No Code/Fly tuning is opened by this decision.

Do not create an answer-assisted News Value contestant. Use the single
production-like locked comparison and report diagnostic slices for socially loud
low-value suppression and quieter high-value capture alongside Story Recall vs
LLM Workload.

D-102 archive access, deterministic replay, anti-cherry-pick 48h development
window, label-free supply sizing, clustering repair, and joint
precision/fragmentation work remain the exact prerequisite path. Before opening
semantic labels, also pin the evidence-only encoder candidate and News Value
judge rubric.

Read experiments/LAB-002-social-news-radar/S10_NEWS_VALUE_NO_ORACLE_REPLAN_D103.md
and journal/2026-10-07-d103-news-value-no-oracle-replan.md.

## D-104 — Unauthenticated archive access blocked; entitlement/history unverified (2026-10-07)

Keep **LAB-002 S10 / LAB_READY / UNFROZEN**, A5 S99 unchanged. Execute the
owner's archive-feasibility stop rule after the first bounded D102/D103 access
attempt: POST planSnapshot for seq (0,4096] and GET listSegments?limit=1 each
return HTTP401 `invalid bearer credential` on both documented public v2 hosts.
Declaration/source/method/filter/time/body hashes are retained externally. No
historical event payload, replay proof, 48h declaration, supply sizing or labels.

The official archive endpoints require a key and meter bytes. The documented
key variable is absent in Process/User scopes. A qualifying zero-dollar archive
allowance remains UNVERIFIED; authentication/metering is not evidence of a paid
service. No signup, paid trial/credits, key generation, alternative source or
live-tail substitution is performed.

Pinned upstream design also documents latest-record retention and compaction
removing superseded create/update payloads. Inference: an earlier sequence bound
cannot restore a historical payload removed because of a later event. Stable
seq/witness envelopes and local hashes alone do not prove strict-prefix history.
Actual public archive watermarks/generations are NOT_OBSERVED because access
failed; do not overclaim an empirical full-network history loss result.

D102 strategy/D103 no-oracle contract remain the requested plan. Return the
blocker checkpoint for independent Rex/GPT prerequisite review. Before resuming,
establish qualifying zero-dollar archive credentials/allowance AND retained
historical-generation coverage despite compaction. Then prove a small bounded
download/deterministic seq-witness replay before pinning the deterministic
recent fully sealed 48h development-only window. If those conditions cannot be
met, seek an explicit owner strategy decision; never silently accept a
current-state snapshot or semantic/source shortcut. No gates are lowered and
no Code/Fly, locked data, freeze or S20 opens.

Read [D104 report](experiments/LAB-002-social-news-radar/S10_ARCHIVE_FEASIBILITY_D104.md),
[journal](journal/2026-10-07-d104-archive-feasibility-blocker.md) and
[checkpoint](experiments/LAB-002-social-news-radar/manifests/d104-archive-feasibility/checkpoint.json).

## D-105 — Accept D-104 blocker; hosted strict-prefix history not established (2026-10-07)

Independent review accepts D-104 as a correctly bounded S10 blocker checkpoint.
The four unauthenticated hosted archive requests returning HTTP 401 are consistent
with the published hosted replay contract requiring an API key. This proves only
that unauthenticated archive access is rejected. It does not prove a paid service:
the pinned/current upstream Jetstream design describes the hosted service as free.
A zero-dollar key plus actual quota/allowance still requires operational proof.

The scientific issue is stronger. Upstream states that Jetstream stores only the
latest record version, does not store full record history, and physically removes
superseded create/update rows during compaction; steady-state compaction defaults
to 4h. Sequence/witness envelopes and current-generation ETags cannot recreate
payloads already removed because of later events. Public replay endpoints reviewed
in D-105 expose the current segment generation; no documented consumer selector
for a pre-compaction generation was found. Backup retention notes are operator
disaster-recovery design, not a public replay-history contract.

**Decision:** remain **LAB-002 S10 / LAB_READY / UNFROZEN**. Do not resume 48h
download/replay merely after obtaining a key. First resolve the retained-history
contract. Unless a public/provider guarantee exposes complete pre-compaction event
history or selectable retained generations, classify Bluesky-hosted Jetstream v2
as incompatible with D-102's exact strict-prefix first-observed 48h arena.

Next work is a bounded contract/source survey, not implementation: verify free-key
quota/terms, seek an explicit retained-history contract, and if absent compare at
most two zero-dollar alternate historical sources against immutable payload,
causal order/time, deterministic 48h pinning and reproducibility requirements.
Return an owner decision matrix. Do not silently substitute a compacted
current-state history, switch source, open labels, tune Code/Fly, freeze V1 or
enter S20.

Read experiments/LAB-002-social-news-radar/S10_REVIEW_D105.md and
journal/2026-10-07-d105-rex-d104-review.md.


## D-106 — Hosted historical contract fails; source survey returned for owner decision (2026-10-07)

Completed the owner-authorized bounded official/provider contract research.
Classify Bluesky-hosted Jetstream v2 **INCOMPATIBLE with D102 exact strict-prefix
48h historical replay**: current/pinned upstream stores latest versions and
physically removes superseded create/update payloads; reviewed consumer plan/
list/segment/block schemas/handlers provide no retained pre-compaction generation
or full-history access guarantee. Seq/witness envelopes, validators, Range and
operator backups are insufficient. No archive request/download followed.

Official OAuth account UI/source documents key creation; hosted service is
described as free. Numeric byte allowance/refill rate and explicit no-payment/
no-trial/no-promotional-credit eligibility remain UNKNOWN. No key was created or
tested; D104401 is authentication evidence, not paid-service evidence.

Exactly two alternate candidate families were surveyed without semantic data:
GH Archive hourly event files (original observation time/order/full-version
contract unestablished) and HN Firebase/Algolia (mutable current items/index with
creation-date filters). Neither qualifies for exact historical prefixes.

**Remain LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 unchanged.** D102/D103 canonical
strategy/causal/no-oracle rules are unchanged; no source switch, capture, labels,
Code/Fly, locked evaluation, freeze or S20. Recommendation only: owner/Rex
consider prospective append-only first-observed capture on the existing live
source, with explicit observation-clock/window/gap/durability plan and at least
48 elapsed hours after a future declared start. This requires a separate owner
strategy decision, not an autonomous downgrade of the history requirement.

Next: independent Rex/GPT and owner review of the D106 decision matrix and
source evidence; an explicit strategy decision before any acquisition.
Read experiments/LAB-002-social-news-radar/S10_CONTRACT_SOURCE_RESOLUTION_D106.md,
manifests/d106-contract-source-resolution/checkpoint.json under that experiment,
and journal/2026-10-07-d106-contract-source-resolution.md.

## D-107 — Reframe LAB-002 as Fly-driven Browser Scout (2026-10-07)

Owner explicitly selects a new active LAB-002 strategy after reviewing D-106.

The intended production system must not spend expensive LLM reasoning to browse
and semantically pre-read the web before Fly participates. The chosen architecture
is:

browser/social surface -> deterministic browser/HTTP mechanics -> bounded causal
BrowserObservation -> Code/Fly attention-navigation policy -> logical
BrowserAction -> ROUTE shortlist -> LLM/editor.

**Decision:** keep LAB-002 **S10 / LAB_READY / UNFROZEN** and reframe it from a
prepared-stream Social Radar into a staged Fly-driven Browser Scout experiment.

Browser automation is the body, not the intelligence. Playwright/Selenium/HTTP
may perform navigation, scrolling, DOM/HTTP extraction, session mechanics where
authorized, retries, stable IDs and evidence recording. They may not perform
semantic news selection.

D-103 remains binding: before ROUTE there is no LLM, pretrained semantic
embedding/reranker, answer-like News Value score, hidden label or future outcome.

V1 uses logical actions rather than arbitrary raw mouse/pixel motor learning.
Candidate actions are NEXT_FEED, OPEN_ITEM, EXPAND_THREAD, BACK, SKIP and ROUTE.
Code and Fly must receive equivalent observations and identical explicit
attention/action budgets. The strong Code baseline remains mandatory. If Code
dominates Fly during the first attention-selection stage, stop the Fly path
before investing in a more complex autonomous browser agent.

The research path is staged:
- Stage 0: one-source browser environment/mechanics feasibility;
- Stage 1: attention selection on identical observations;
- Stage 2: bounded active navigation only after Stage 1 continuation;
- Stage 3: multi-source scout only after Stage 2 business value.

D-107 supersedes D-102 historical-replay-first as the active required strategy.
The exact historical 48h archive is no longer a prerequisite. D-102 through
D-106 remain valid negative/development evidence explaining this change.

Primary evidence becomes prospective first-observed browser episodes with
append-only observation/action records and disjoint development/locked episodes.

The existing $0 acquisition rule remains binding until explicitly amended by the
owner. If a production-relevant source requires paid/restricted access, return an
owner decision rather than evading controls or substituting a weaker scientific
question.

Next work is D-108 Browser Environment Feasibility only: review at most three
production-relevant browser/social surfaces, choose one POC, define versioned
BrowserObservation/BrowserAction schemas and equal preliminary budgets, then
build a tiny mechanics-only adapter proof with deterministic first-observed
observation-tape replay. No labels, Code/Fly tuning, benchmark, multi-source
expansion, Protocol freeze or S20.

Read experiments/LAB-002-social-news-radar/S10_BROWSER_SCOUT_REPLAN_D107.md and
journal/2026-10-07-d107-browser-scout-replan.md.


## D-108 — Bounded Reuters browser/HTTP environment mechanics proof (2026-10-07)

Complete the owner-directed D107 Stage 0 block on one predeclared source:
Bluesky public AppView author feed for domain-bound Reuters DID
did:plc:jbvnehrrdqoulco4rf5gxg5r. Exactly three candidate platforms were reviewed
(Bluesky, X, Reddit). No source was selected by post content or useful outcomes.
X official reads require paid credits, so X production access requires owner
amendment of the $0 rule. Reddit commercial entitlement remains unqualified.
Free authorized credentials are not categorically forbidden; this proof uses none.

Preliminary d108-http-v0.1 observation/action schemas and equal future contestant
ceilings are recorded, not frozen. Fixed position-based logical actions exercise
feed/open/thread/back/next/skip/route mechanics, with no controller or semantic
intelligence. Runtime schema checks, exact source allowlist and terminal failed
attempt tape boundaries were added before capture after internal technical review.

One capture observes 4 HTTP 200 responses, 8 observations, 7 public actions,
20 stable IDs, 22 acquired presentations and 1 local mechanical ROUTE. No errors or
retries. Loop wall 2.878327s, CPU 0.15625s, peak working set 40,390,656B; raw response
53,704B and tape 60,102B. Two fresh replays reproduce exact observation/chain hashes,
and a transport-forbidden audit confirms causal first-observed and BACK snapshots.
Thread expansion returned root only; nonempty live reply extraction is unproved.

This establishes bounded mechanics/recorded-path replay only. It does not establish
news recall/supply, provider completeness, sustained health, branchable alternate
navigation, commercial republication rights or Code/Fly superiority. Raw social
evidence stays outside Git; no pre-ROUTE LLM/embedding/semantic label/score was used.

Decision: remain **LAB-002 S10 / LAB_READY / UNFROZEN**, A5 S99 unchanged.
Return report, journal, checkpoint and pins for fresh independent Rex/GPT review.
No Stage 1/controller calibration, Protocol freeze, S20, locked evaluation or A5 retuning
is opened by internal technical review or this mechanics result. If accepted,
next authorize a separate S10 Stage 1 protocol-design/supply/fairness block.

Read experiments/LAB-002-social-news-radar/S10_BROWSER_ENVIRONMENT_FEASIBILITY_D108.md,
browser-environment-plan-d108.json, manifests/d108-browser-environment/checkpoint.json,
and journal/2026-10-07-d108-browser-environment-feasibility.md.

## D-109 — Accept bounded D-108 Stage-0 mechanics; Stage-1 design only (2026-10-08)

Independent Rex/GPT review of D-108 commit
b3f432c459c28460f5486d754788b5f0b4cb5d57 verifies a limited HTTP
browser-body mechanics proof for the predeclared public Bluesky Reuters
author feed.

Fresh offline replay reproduces 8 observations, 8 tape events, exact
observation/tape/chain hashes and zero replay network requests. The 13 new
mechanics tests and 89 existing social radar tests pass. Repository pins
13/13 and external artifact pins 52/52 pass independent size/hash checks.
Four request receipts match the recorded tape; causal receive ordering,
first-observed clocks and cached BACK snapshots pass.

D-108's corrected source catalog X-document hash matches retained bytes while
the original erroneous hash does not. The source correction remains explicitly
disclosed; it does not affect Reuters capture/tape integrity.

**Decision:** accept D-108 as Stage-0 HTTP mechanics evidence only; remain
LAB-002 S10 / LAB_READY / UNFROZEN and A5 S99.
The bounded script is neither a rendered browser/DOM attestation nor a
branchable counterfactual environment. The thread response contained only
the root, sustained coverage and real editorial supply remain unknown, and
the publisher-only Reuters feed is not a representative mixed social
discovery frame for scientific newsworthiness evaluation.

D-109 authorizes a separate D-110 **S10 Stage-1 protocol-design** block only.
D-110 must define a business-valid, predeclared mixed observation/reference
frame; equivalent causal input exposure to Code/Fly; replayable Stage-1
SKIP/ROUTE action scope, without treating recorded OPEN/EXPAND branches as
counterfactual; hidden labels/reference story IDs including singletons;
prospective dev/locked separation, equal budgets, workload accounting,
continue/kill and underpower gates.

The D-103 no-oracle boundary remains binding. No LLM/semantic score before
ROUTE, no Code/Fly implementation or tuning, no semantic labels/benchmark,
no locked execution, Stage-2 branching, multi-source implementation,
Protocol V1 freeze, S20 or A5 retuning is authorized.

Read experiments/LAB-002-social-news-radar/S10_REVIEW_D109.md and
journal/2026-10-08-d109-rex-d108-review.md.


## D-110 — Stage-1 Attention Selection design proposal, execution closed (2026-10-09)

Owner-authorized D109 follow-on design delivered on accepted base
b1b89c6793244ca9e1968572f8a238ec4610941a. Remain LAB-002 S10 / LAB_READY /
UNFROZEN; A5 S99 unchanged. This is a proposal pending independent Rex/GPT
and owner decisions, not protocol acceptance or Stage-1 execution approval.

Propose one-platform MIXED-BSKY-AUTHOR24: publisher, professional, official
and general-community lanes selected from pinned identity directories before
feed content/labels. Reuters is one publisher slot, not the social universe.
The same getAuthorFeed method can serve a roster; D108's Reuters allowlist and
one-body mechanics remain unchanged and require later roster revalidation.

Stage1 actions are SKIP/ROUTE on identical causal tape rows; no counterfactual
OPEN/EXPAND/NEXT/BACK. Shared sparse evidence has no semantic oracle. Strong
Code gets lexical/source/temporal learning under equal bounds. Hidden human
News Value reference covers singles, independent event/phase story IDs,
prefix-only earliest ROUTE, uncertainty sensitivity and blind adjudication.
LLM consumes only ROUTE queues. Gross repeated burdens and common-cache net
dispatch/input-token accounting prevent reference-ID dedup savings.

Proposed future dev7d / embargo7d / locked28d, equal route fraction.35 and
95% recall lower bound /50% savings (70% pilot-worthy) remain owner-review
proposals. The one Fly comparative path requires10pp workload improvement,
1pp recall noninferiority and resource/latency limits; power planning needs
1,600 effective ROUTE stories, not merely the300 estimation floor. Underpower
never opens replacement/extension or Stage2. No historic gates are lowered.

Unresolved: roster/remit/coverage, rights/deletion and sustained $0 public
access/rate, authorized metadata/mechanics prerequisites, judge-hours/power,
budgets, exact Code/Fly/schema/encoder/tokenizer pins, independent acceptance.
If existing Bluesky frame cannot qualify, return owner source/method/$0 choices
without substitution. No capture, labels, implementation/tuning, benchmark,
locked evaluation, Stage2, multi-source adapter, freeze/S20 or A5 work.

Exact next: independent Rex/GPT review pushed D110 SHA/report/proposal/plan/
journal/checkpoint; only afterward seek separate metadata-only prerequisite
authorization. See experiments/LAB-002-social-news-radar/S10_STAGE1_PROTOCOL_DESIGN_D110.md
and STAGE1_ATTENTION_PROTOCOL_D110.md under that experiment.

## D-111 — Accept D110 Stage-1 design only; experiment readiness blocked (2026-10-09)

Independent Rex/GPT review of D110 commit
7678545b64962a1d9718a32037ac57a268358c5a accepts the S10
Stage-1 attention-selection design as a coherent proposal, NOT as protocol
freeze, capture authorization, benchmark or S20 readiness.

D110's 24-author N/R/O/C watchlist is proposed but no final 24-DID roster,
owner/editor directories, rights/rate allowance, mixed-lane mechanics,
human-judging budget, story supply or contestant/payload pins have qualified.
D110's SKIP/ROUTE on byte-identical causal tape, strong Code baseline,
D103 no-oracle reference boundary and development/locked isolation are
scientifically appropriate at the design level.

Independent D111 verification checks D110 ZIP CRC and exact tracked bytes,
9/9 repository artifact hashes and the pinned external source-report hash.
D110 code/protocol is unchanged and no Stage-1 runtime result exists.

Major G4 risk: max69,120 presentations/day and seven dev plus28 locked days
allow up to2,419,200 eligible presentations; independent human reference
cost is unmeasured. The proposed3,200 observed ROUTE stories over28 locked
days requires approximately114 distinct ROUTE stories/day, not yet established
by any data. A metadata-only feasibility run cannot prove ROUTE prevalence.
The 35% ROUTE-attempt ceiling itself ensures approximately >=65% gross route
reduction versus uncapped Route-All, so gross-call savings alone do not
demonstrate learned news value. Recall, net dispatch, both input-token metrics
and conservative Code-paired inference/resource gates remain binding.

**Decision:** remain LAB-002 S10 / LAB_READY / UNFROZEN, A5 S99.
D111 provides independent design-level review for G6; G1-G5 and separate
owner/readiness/freeze/lifecycle gates remain OPEN.

Authorize only a separately scoped D112 S10 metadata/rights/synthetic
feasibility block: prepare directory/roster candidates without feed content,
review public-AppView rights/rate/deletion/$0 conditions, test synthetic
multi-lane scheduler/actor/reposter/duplicate/empty-gap handling, and prepare
storage/judge-hour/power feasibility bounds with explicit unknowns.

If feasibility cannot credibly support the source/frame, staffing or primary
power, stop before any long capture and request an owner source/scope/power
decision. Do not select a better window/source by labels, silently relax
the historical gates, start full capture, open labels, implement/tune Code/Fly,
run benchmark, open locked evaluation, freeze V1, enter S20, start Stage2 or
retune A5.

See experiments/LAB-002-social-news-radar/S10_REVIEW_D111.md and
journal/2026-10-09-d111-rex-d110-review.md.
## D-112 — Owner replan: retrospective backtest FIRST, small Fly-vs-Code screen (2026-10-09)

Owner rejects making LAB-002 wait on an unproven 24-author/42-day prospective
capture before testing whether Fly's attention selection is useful versus strong
Code. The immediate experimental path is now a **small retrospective
backtest-first screening POC** on reproducible real social evidence.

**Canonical state remains LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 archived.**
No protocol freeze, new labels, contestant calibration, locked benchmark, S20
or reactivation of A5 is opened by this planning decision.

D-112 supersedes the pending D111 -> D112 metadata-only 24-lane/rights/synthetic
capture-prerequisite path for the INITIAL exploratory screen. D110's proposed
7d development/7d embargo/28d locked acquisition, 24-author roster and
3,200 observed/1,600 effective ROUTE power requirement remain valid as
unfrozen historical larger CONFIRMATORY design considerations, NOT as mandatory
requirements for a separate small directional screening trial.

The first proof asks whether Fly creates an interesting non-dominated
Story Recall versus downstream workload/resource point on exactly the same
recorded evidence and route budget as strong bounded Code. The final D107
business product remains Fly-driven browser automation; static retrospective
SKIP/ROUTE screening does NOT validate active navigation.

Source evidence MUST be classified before labels:
- A = contemporaneous first-observed event tape with valid local receive clock;
- B = contemporaneously retained snapshot with documented acquisition clock
  and known gaps;
- C = retrospectively obtained older/current item snapshot with missing
  first-observed/version history; STATIC TRIAGE ONLY, never early news latency;
- REJECT = insufficient provenance/rights/usable payload or uncontrolled
  hindsight leakage.

No future engagement/replies/revisions/market outcomes, hidden News Value score,
LLM summarization or pretrained semantic embedding before ROUTE. Unverifiable
historical mutable evidence is masked identically for Code and Fly. D103 no-oracle
remains binding.

First inventory D099-D101 retained contemporaneous data and D108 development
mechanics. D101's 101,583 events/28,757 English cards produced ZERO primary
issuer ROUTE stories; the prior contaminated/judged data may be development
evidence only and must not be asserted to provide a blind sample. If necessary
inspect at most TWO external zero-dollar archival source candidates; do not
repeat D102-D106's perfect historical archive archaeology.

Draft a small natural representative retrospective frame (candidate around
500-2,000 observed presentations; aim for >=20-30 distinct definite ROUTE
stories and >=200 non-ROUTE presentations if naturally present), with an
independent blind holdout, story/source/time leakage controls and human
reference. These are not observed/frozen or statistically powered quantities:
no 95% lower-bound recall, 1pp Fly noninferiority or production-ready inference
from this small pilot. Missing supply is INCONCLUSIVE/NO_GO, not permission to
select a favorable period.

Continue only for a reproducible directional Fly advantage against strong Code
at matched recall/route budget and total resource cost; distinguish promising
screening signal, Code domination, inconclusive and invalid. A Grade-C static
loss cannot invalidate Fly's causal temporal/browser-navigation hypothesis,
only the tested static triage role. Route ceilings
alone imply gross-call savings and are not evidence of intelligence.

Next is **D113 S10 bounded historical evidence feasibility plus minimal
screening-specific Protocol V0 proposal**, then independent freeze-readiness
review before S20. All later S20-S90 lifecycle states remain sequential.
No 42-day acquisition, semantic locked labels, Code/Fly tuning/benchmark,
source evasion or A5 retuning is authorized.

Read experiments/LAB-002-social-news-radar/S10_BACKTEST_FIRST_REPLAN_D112.md
and journal/2026-10-09-d112-backtest-first-replan.md.

## D-113 — Retrospective evidence feasibility and static-screen protocol proposal (2026-10-09)

Status: S10 feasibility complete; proposed source verdict NO_GO for experimental start. This is not an owner-approved protocol freeze.

Decision: Keep LAB-002 at S10 / LAB_READY / UNFROZEN and A5 at S99 archived. Retained D099/D100 tapes are A-grade only for bounded locally observed prefixes and remain development-only because they were previously judged/reviewed and the primary cohort had zero cards/ROUTE stories. D108 remains B-grade mechanics-only background. Two external C-grade snapshot candidates were screened; neither clears source-rights, collection-provenance, natural-sampling/completeness, and fresh blind readiness together. Do not start S20 or default to a 42-day capture.

Reason: Raw volume does not establish useful route supply. D100's 101,583 events coexisted with zero primary issuer cards/stories. The Hugging Face 101,040-row Dec-2025 Bluesky dataset has an uploader CC-BY-4.0 claim but underlying post rights/completeness/sampling are not established. The Zenodo 235M-post archive has coarsened timestamps, a blank visible license field, and opt-out obligations. FlyWire v783/Shiu whole-brain LIF is a real candidate mechanism, but local documentation lists CC BY-NC-SA 4.0 and a news-text transduction is not established; commercial rights remain open.

Protocol: S10 static C-grade SKIP/ROUTE Protocol V0 is proposed for independent Rex/GPT and owner review only. It permits no 15-minute/first-observed/temporal/browser claim, no LLM/embedding/News Value before ROUTE, and requires field-level future-leakage masks, deterministic pre-label frame/split, hidden human reference including singleton stories, strong sparse Code, named Fly provenance, matched budgets, and uncertainty/stop rules.

Evidence: `experiments/LAB-002-social-news-radar/S10_RETROSPECTIVE_FEASIBILITY_D113.md`; `experiments/LAB-002-social-news-radar/S10_SCREENING_PROTOCOL_V0_D113.md`; `experiments/LAB-002-social-news-radar/manifests/d113-retrospective-feasibility/evidence.json`; journal `journal/2026-10-09-d113-retrospective-feasibility.md`.

Next: Commit/push and submit D113 artifacts for independent Rex/GPT review. Owner may then stop or specifically authorize renewed S10 source-rights/sampling work. No S20 until separate protocol freeze acceptance.
## D-114 — Independent D113 NO_GO review; separate development engineering from blind claims (2026-10-09)

Independent Rex/GPT review ACCEPTS D113 as a valid NO_GO for S20 and formal
blind retrospective evaluation. Existing contemporaneous D099/D100 tapes are
development/history only; D108 is narrow mechanics data; C-grade public
archives have unresolved rights, provenance and no witnessed causal history.
No previous experimental claim or source license is retroactively upgraded.

D101's zero PRIMARY ROUTE finding applies to its frozen two-issuer author
frame, not the entire residual social corpus. An absence of eligible primary
author posts is not proof the complete stream contains zero newsworthy items.
Unreviewed raw rows may be suitable for scoped development engineering, but
they are not automatically independent locked material.

D113's proposed whole-brain LIF reset every post is a STATIC text selector,
not a direct test of D107's stateful temporal habituation/re-novelty or browser
navigation hypothesis. The proposed text-to-neuron mapping and FlyWire
commercial rights remain unresolved. Do not treat static Code dominance as
a universal Fly or active-navigation loss.

**Decision:** keep LAB-002 S10 / LAB_READY / UNFROZEN, A5 S99. D113's Protocol
V0 remains a draft and is NOT accepted for freeze. D114 authorizes no new
acquisition/labels/runtime tuning/benchmark, S20 or A5 changes.

Recommended D115 only after a separate scoped authorization: a bounded
development-only engineering/conformance smoke over previously retained A-grade
first-observed data, subject to internal-use/deletion and Fly source license
checks. Prove causal stateful sensory input, Code/Fly equivalent observations,
budgeted SKIP/ROUTE, deterministic replay, resources and trace diagnostics
without editorial-reference or advantage claims. State resets between episodes,
not between posts. If it cannot proceed lawfully, return one specific owner
choice; do not retry archive archaeology or default to 42-day capture.

Read experiments/LAB-002-social-news-radar/S10_REVIEW_D114.md and
journal/2026-10-09-d114-rex-d113-review.md.

## D-115 — Stop before D099/D100 content access at rights gate (2026-10-09)

**Decision:** Keep LAB-002 at S10 / LAB_READY / UNFROZEN and A5 at S99 archived.
Do not open D099/D100 raw post content or implement/run the D115 causal
engineering smoke until project-specific internal processing rights and a
workable retention/deletion procedure are documented. Do not use FlyWire v783
under the currently documented non-commercial license for this commercial
newsroom project. A separately authored Fly-inspired mechanism with no
connectome/source dependency may be proposed after the data gate is cleared.

**Reason:** D113/D114 identify rights as unresolved and explicitly condition
D115 on internal-use, deletion, and Fly-source qualification. The reviewed
Bluesky Terms grant a limited content license to Bluesky and acknowledge
limits on downstream deletion; they do not establish a project-specific
processing grant. FlyWire's current v783 guidance says CC BY-NC 4.0, and D113
records CC BY-NC-SA 4.0 in local source documentation. The D115 rights gate
therefore fails closed before raw post content access. This is not a finding
that private processing is categorically prohibited and makes no claim about
Fly capability or news quality.

Evidence: `experiments/LAB-002-social-news-radar/S10_D115_RIGHTS_GATE_NO_GO.md`,
`experiments/LAB-002-social-news-radar/manifests/d115-dev-causal-engineering/`,
and `journal/2026-10-09-d115-dev-causal-engineering-smoke.md`.

## D-116 — Synthetic-first fast experiment replan (2026-10-09)

**Decision:** Keep LAB-002 at S10 / LAB_READY / UNFROZEN and A5 at S99 archived.
Advance toward a small synthetic-first Code-vs-Fly-inspired temporal-attention
experiment. Split the work into independent paths: (A) original deterministic
synthetic signals with an independently authored Fly-inspired mechanism; and
(B) a separate rights inquiry for real social data. Workstream B does not block
Workstream A.

The proposed arena uses a shared causal encoder and hidden evaluator, identical
evidence and ordering, SKIP/ROUTE decisions, a bounded strong Code family, and a
stateful Fly-inspired family with habituation, novelty/re-novelty, weak-signal
integration, and attention competition. It preserves state within episodes and
resets only at declared boundaries. Seven synthetic scenario families,
development/locked separation, an equal 8-per-256 ROUTE allowance, joint
quality/cost/time metrics, and practical stop/continue proposals are recorded
in Protocol V0 and the machine-readable plan.

The Fly-inspired candidate is independently authored and is **not a FlyWire
whole-brain connectome simulation**. D116 has no external data/code/weights,
social raw content, controller implementation/calibration, generated dataset,
locked evaluation, protocol freeze, S20 transition, or A5 changes. Synthetic
results may support only claims about the specified synthetic temporal-attention
task; no real-news or investment-news result may be claimed.

Workstream B separately tracks source access, internal analysis, storage/reuse,
deletion handling, publication/redistribution, and commercial use. D115's
unresolved evidence neither grants these rights nor establishes that all
internal analysis is prohibited. Do not open D099/D100 raw content before a
separate rights gate, do not resume archive search, and do not make a 42-day
capture the default.

**Next:** independent Rex/GPT review of D116 artifacts. Remain S10 / UNFROZEN
until review findings are resolved and explicit freeze authorization is given;
then enter S20 in a separate checkpoint. No controller implementation,
calibration, or locked benchmark before the corresponding lifecycle gates.

Evidence: `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_FIRST_REPLAN_D116.md`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D116.md`,
`experiments/LAB-002-social-news-radar/synthetic-attention-plan-d116.json`,
`experiments/LAB-002-social-news-radar/synthetic-generator-spec-d116.md`,
`experiments/LAB-002-social-news-radar/rights-dependency-matrix-d116.md`,
`STATE_MACHINE.md`,
and `journal/2026-10-09-d116-synthetic-first-replan.md`.
## D-117 — Accept D116 synthetic strategy; hold Protocol freeze (2026-10-09)

Independent Rex/GPT review of D116 commit
86afa4d75887fa94d61b57f67028354ccc2f2d4b accepts the
original synthetic-first temporal-attention Workstream A as a valid
dependency-free research direction. Workstream B's real-social rights,
retention/deletion and commercial-use issues remain separate and unresolved.
No FlyWire topology/code/weights or social raw-data dependency was introduced.
Synthetic results may support only narrow synthetic mechanism claims.

D116 is NOT a freeze-ready Protocol V0. Identified five mandatory corrections:
F1 shared encoder contains remaining ROUTE allowance even though that
action-dependent counter differs across Code/Fly; separate immutable shared
evidence from policy-local budgets/state.
F2 hidden target and causal-sufficiency evaluator rules, paired decoys,
first route opportunity and feature-label leakage controls are underspecified.
F3 exact Code/Fly update equations, search grids, tick/event semantics,
route attempt/deny/deliver accounting and resource measurement need pins.
F4 the new arena substantially overlaps archived A5 habituation/novelty
and attention-budget tasks: predeclare a falsifiable NEW estimand/difference,
and conservative inconclusive handling given 16 development targets per
family (112 locked positives only IF that prevalence is reused).
F5 explicitly map synthetic episode/event identity to legacy topic/cluster
and Story Recall freeze gates; pin split/seed custody and reproducible fixtures.

D116 artifact pins 9/9 pass independent verification; cumulative DECISIONS
remains append-only; unchanged mechanics tests 13/13 and social radar
regression tests 89/89 pass fresh. These are stability checks only,
not Code/Fly benchmark or synthetic validation.

**Decision:** LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99.
Authorize exactly one bounded D118 S10 protocol-hardening/freeze-readiness
block. Revised executable causal generator/evaluator, Code/Fly minimal
equations, shared-vs-local state, A5 distinction, paired metric/power and
fixtures must return for new independent review and explicit owner freeze
authorization. No S20, controller tuning, locked data, social content,
new archive search or A5 retuning is opened.

Read experiments/LAB-002-social-news-radar/S10_REVIEW_D117.md and
journal/2026-10-09-d117-rex-d116-review.md.

## D-118 — Synthetic Protocol V0 hardening; remain S10 (2026-10-09)

D118 revises the D116 synthetic temporal-attention protocol after the five
mandatory D117 findings. LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains
S99 archived and D092's locked result is unchanged. This is a freeze-readiness
proposal only.

The revised contract separates the immutable action-independent numeric tape
from each policy's private 8/256 route ledger. It specifies seven causal-prefix
target/decoy rules, earliest sufficient ticks, route-group success/deadlines,
unknown-field/leakage controls, Code-32 and independently authored
Fly-inspired-32 equations and fixed search grids, per-tick requested/denied/
delivered semantics, resource scopes, paired uncertainty/inconclusive rules,
locked-seed custody, and explicit synthetic equivalents for source/topic/
cluster/reference/workload S10 gates. A no-network static fixture checks
identical observation bytes under divergent actions and local quota accounting;
it is not an episode, controller, or performance result.

D092 remains the historical A5 answer: no declared Fly quality/cost advantage,
and transient Fly request overload reduced delivery under its frozen 4/64
scheduler. D118 asks a distinct experiment question and does not retune, revise,
or reinterpret A5. With 16 positives/family per 448-episode batch, one hit moves
family recall 6.25 pp and macro recall 0.893 pp; therefore results are directional
and INCONCLUSIVE whenever the paired interval does not clear the predeclared
practical threshold. Two locked batches are committed in advance; no top-up or
seed replacement follows outcomes.

No generator or synthetic/locked data was created. Two evaluator-held locked
seed masters were created in external escrow and their SHA-256 commitments are
pinned in the D118 protocol and plan; the seed bytes are not in the repository.
No Code/Fly implementation, calibration, benchmark, social raw content, FlyWire
dependency, A5 retuning, Protocol freeze, or S20 transition occurred.
Workstream B rights remain independent and unresolved.

**Decision:** return the D118 package for fresh independent Rex/GPT review.
Freeze and S20 remain closed until that review is accepted and the owner gives
separate explicit authorization. D118 does not transition state.

Evidence: `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_PROTOCOL_HARDENING_D118.md`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D118.md`,
`experiments/LAB-002-social-news-radar/synthetic-generator-spec-d118.md`,
`experiments/LAB-002-social-news-radar/synthetic-attention-plan-d118.json`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_FREEZE_READINESS_D118.md`,
`experiments/LAB-002-social-news-radar/manifests/d118-synthetic-protocol-hardening/checkpoint.json`,
and `journal/2026-10-09-d118-synthetic-protocol-hardening.md`.

## D-119 — Accept D118 S10 hardening; HOLD freeze for five exact contract gaps (2026-10-09)

Independent Rex/GPT review of D118 commit
6748f8191a766ea81a62c38623bb34fd12e9471c accepts the bounded
synthetic-first hardening evidence, NOT Protocol freeze/S20 readiness.
D118 pins 21/21 pass independent SHA/size verification; fresh fixture
tests 3/3, mechanics 13/13 and social radar 89/89 pass. Existing
cumulative decisions remain append-only; no synthetic controller or
dataset/locked benchmark was run.

Remaining F1: machine plan observation fields omit the literal schema
field that the Protocol/spec/fixture include; the static fixture is not
an independent two-consumer adapter byte-parity proof.
F2: SplitMix64 recipe draw/placement/drop/overflow generation is not a
single executable deterministic procedure; in F6 a three-of-six drop
limit does not ensure two intensity-matched qualifying rows. F5/F7
matched marginals and balanced leakage-audit population also need
clear definitions.

F3: false_requests_per_1000 numerator/denominator and locked matched
route-fraction/recall operating point are unpinned; development-only
selection and NOT_MATCHED behavior need one algorithm.
F4: pooled versus per-batch bootstrap/replication and final decision
for two precommitted locked batches need one exact rule.
F5: the stated S10 pre-freeze requirement for runtime/evaluator source
hashes and PRNG vectors conflicts with S20 implementation plans;
separate frozen design/expected vectors from S20 verified executable
hashes. Replace locked eight-byte seed commitments with new high-
entropy domain-separated evaluator-owned commitments.

**Decision:** LAB-002 stays S10 / LAB_READY / UNFROZEN; A5 S99.
D116 synthetic-first strategy and D118 hardening progress are accepted;
D118 Protocol V0 must NOT be frozen in its current form.
Authorize ONE consolidated D120 S10 contract-completion checkpoint
with static no-network validation examples, synchronized protocol/spec/
JSON/fixture/freeze rules and an explicit binary next readiness decision.

No data source expansion, social raw content, FlyWire rights workaround,
Code/Fly calibration, locked dataset, benchmark, protocol freeze, S20
or A5 retuning is authorized by D119.

Read experiments/LAB-002-social-news-radar/S10_REVIEW_D119.md and
journal/2026-10-09-d119-rex-d118-review.md.

## D-120 — Final synthetic protocol contract completion (2026-10-09)

**Decision:** LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99
archived. D-120 returns a synchronized synthetic protocol package with a
**FREEZE_CANDIDATE** readiness verdict. This is not Protocol freeze approval,
an S20 transition, or authorization to create experiment or locked data.

D-120 resolves D-119's five contract findings at design level: one seven-field
wire schema including `schema` and canonical UTF-8/LF/hash rules; a no-network
two-consumer fixture with independent readers, divergent actions and private
quotas; addressed PRNG draws, exact recipes, pair-shared nuisance controls,
post-drop causal witnesses and fail-closed capacity; executable route scoring,
development-only matched operating points and `NOT_MATCHED`; and a pooled
two-batch inference decision rule. S10 design pins are separated from S20
executable hashes/runtime and conformance. Future locked seed custody requires
two independent >=32-byte secret seeds, separate salts and batch-specific
domain-separated commitments; D-118's 8-byte commitments are excluded.

Static no-network D-120 fixtures check PRNG, representative recipe and causal
prefix/decoy vectors, metric arithmetic, canonical wire bounds, two-consumer
byte/hash parity, divergent policy-local ledgers, and F5/F7 matched nuisance
marginals with intended co-occurrence differences. They are contract evidence,
not generated episodes, controller results, or scientific findings.

No controller implementation/calibration, synthetic episode or locked-data
generation, winner benchmark, social raw-content access, FlyWire dependency,
A5 retuning, protocol freeze, or S20 transition occurred. Workstream B rights
remain separate.

Evidence: `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D120.md`,
`synthetic-generator-spec-d120.md`, `synthetic-attention-plan-d120.json`,
`observation-schema-d120.json`, `S10_SYNTHETIC_FREEZE_READINESS_D120.md`,
`tests/synthetic_attention_d120/`, D-120 report, journal and checkpoint.

**Next:** fresh independent review of the D-120 package; then owner decides
whether to freeze the Protocol. Until both gates pass, remain S10 and do not
start S20. If review finds a concrete reproducibility/fairness contradiction,
return NO_GO with that specific contradiction.
## D-121 — Independent D120 review: TWO concrete blockers to freeze (2026-10-09)

Independent Rex/GPT reviewed committed D120
d18136cea7f9244d0694e02d712aeccc21cc6282. Validated 27/27
D120 current/inherited SHA-256+size pins against Git blobs, append-only
DECISIONS and diff-check. Fresh tests 9 D120 + 3 D118 + 13 D108 +
89 social radar all pass (114/114). These tests establish only the
currently asserted design/fixture contract, not synthetic performance.

**D120 readiness becomes HOLD FOR TWO NARROW FIXES.**

B1: Golden vector declares delivered=4, on_time_delivered_targets=2,
false_deliveries=1. D120 Protocol defines false delivery as a delivered
route not counted as a first on-time target success; conservation requires
false_deliveries=delivered-on_time_delivered_targets=2. The included
metric test does not assert this field; correct vector and regression
invariant, including denied/late/duplicate examples.

B2: D120 A/B DEV operating-point rules maximize Fly advantage over ALL
eligible Code/Fly grid pairs. This can choose a weaker Code tuple despite a
stronger Code tuple at the same ROUTE budget or recall, defeating the
project's required strong classical comparator. A proof uses Fly recall
.80, route .03 and Code variants (.90,.03),(.50,.03): current A
selects weak Code and reports Fly +.30 although Code .90 dominates.
At same recall .80, Fly route .04 and Code variants .02,.08:
current B selects .08 and reports savings despite Code .02 being better.
Protect a Code Pareto/strong comparator envelope in DEV-only matching,
lock both arms' tuples before S70 and keep NOT_MATCHED if no fair pair.
The independent best-objective policy selection and pair-selection
procedure must no longer conflict silently.

The D120 schema, deterministic generator/seed custody, S10/S20 pin split,
two precommitted locked batches and synthetic-only claim boundary remain
accepted as bounded DESIGN progress; no generator/policy/corpus evidence
or Fly win is inferred. A5 stays S99. Workstream B rights remain separate.

LAB-002 remains **S10 / LAB_READY / UNFROZEN**; Protocol freeze and S20
remain CLOSED. Recommend ONE strictly scoped D122 S10 repair of B1/B2,
synced protocol/spec/plan/golden/test/pins and independent re-review.
No A5 retune, real social content, locked generation, source search,
Code/Fly calibration, benchmark, or automatic owner freeze action.

Evidence: experiments/LAB-002-social-news-radar/S10_REVIEW_D121.md,
journal/2026-10-09-d121-rex-d120-review.md.


## D-122 — Targeted S10 correction closes scoring and comparator blockers (2026-10-09)

D122 addresses only D121's B1/B2 findings. The D120 history remains unchanged.

B1: false deliveries now equal delivered ROUTEs minus on-time delivered target
successes. The D120 example is corrected from 1 to 2 (`4 - 2 = 2`), and the
conservation identities `requested = delivered + denied` and
`false_deliveries = delivered - on_time_delivered_targets` are asserted in
static tests. False requests and false deliveries are separately defined and
tested with successful, denied, duplicate, late, premature, wrong-group and
false-delivery examples.

B2: condition A now uses, for each Fly DEV candidate, the highest-recall Code
configuration whose delivered ROUTE fraction is within the unchanged 0.005
tolerance. Condition B uses the lowest-ROUTE Code configuration whose recall
is within the unchanged 0.02 tolerance. Deterministic tie-breaks are explicit;
no qualifying Code comparator yields `NOT_MATCHED`. The independent per-policy
objective winners remain separate from condition-specific A/B comparisons
across the same once-evaluated 32-by-32 DEV grids. There is no extra search
budget. DEV-selected A/B tuples are frozen and reused without locked selection,
interpolation or rematching. Counterexample, tie, no-match and frozen-tuple
tests pass.

D122 tests: focused 16/16; D120 historical 9/9; D118 3/3; D108 13/13; social
radar 89/89; 130/130 total. D122 JSON/schema consistency, file pins and
`git diff --check` pass. No controller/generator implementation, synthetic
or locked-data generation, winner benchmark, social raw-content access,
FlyWire dependency, or A5 retuning occurred. A5 remains S99 archived.

Disposition: **FREEZE_CANDIDATE** pending fresh independent review and separate
owner freeze approval. LAB-002 remains S10 / LAB_READY / UNFROZEN; protocol
freeze and S20 remain closed. Workstream B rights stay independent and
unresolved.

Evidence: D122 protocol/spec/plan, D122 golden vectors/tests, freeze-readiness
matrix, correction report, journal and checkpoint manifest.
## D-123 — Independent D122 S10 review: hold freeze for three exact contradictions (2026-10-09)

Rex/GPT independently reviewed D122 commit
acfb615661a1b566c0dfa18e7e933494605103b3.
D122 closes D121's original scalar false-delivery arithmetic (4-2=2)
and the weak-Code choice WITHIN each matching band. The targeted design
improvements are ACCEPTED, but the exact D122 bytes are not freeze-ready.

Fresh regression tests: D122 16, D120 9, D118 3, D108 13, social-radar
89 = 130/130 PASS. Committed artifact/reference hashes and byte sizes:
11 current + 13 unchanged D120 + 5 historical D121 = 29/29 PASS.
Committed DECISIONS remains exact append-only; reviewed diff check passes.
No code/controller/dataset performance was measured.

Independent critical findings:

C1: D122 metric_action_trace is physically impossible: a quota-exhausted
denial with only 4 deliveries and 5 requests overall when the per-episode
delivery quota is 8. No other requests are recorded. Tick order in the
example is also nonmonotonic. Fixture assertions sum declared flags
instead of running the eight-token ledger; fix chronological executable
trace and test actual quota exhaustion, not just conservation counts.

C2: D122 matched-comparator selects best Code within ABSOLUTE matching
tolerances but can still exclude a globally Pareto-dominating Code at
strictly LOWER route fraction AND HIGHER recall. Demonstrated using
D122 select_a/select_b directly on Code(.90,.015625) vs Fly(.80,.03125)
and Code(.90,.0078125) vs Fly(.80,.0234375), with dominated in-band Code
alternatives. A/B can advertise Fly benefit against the weaker in-band
point despite stronger Code using fewer resources. Add a DEV-only
global Code Pareto dominance veto or equivalent one-sided resource/
recall envelope; freeze any comparator on DEV, no locked selection.

C3: D122 generator §A maps target i and decoy i+16 to the same addressed
slot for every stream, whereas stream 7 also generates opaque episode IDs.
Literal use yields 336 distinct IDs from 448 episode addresses
(112 target/decoy collisions) on the published dev master.
§E requires unique independently rekeyed IDs. Explicitly separate
pair-shared recipe draws from episode-unique ID draw addressing and add
uniqueness tests; evaluator sidecar joins must not alias targets/decoys.

**Decision:** LAB-002 stays S10 / LAB_READY / UNFROZEN, A5 stays S99.
D122 is useful S10 correction evidence but NO_GO for separate owner
Freeze or S20 on current bytes. Recommend ONE bounded D124 S10 repair of
C1/C2/C3 only, with re-review and explicit owner Freeze decision afterward.
Do not revisit social rights, A5, source search, synthetic families, seed
custody or prior passed design areas without new concrete evidence.
No controller tuning, locked data, benchmark or S20 work is authorized.

Evidence: experiments/LAB-002-social-news-radar/S10_REVIEW_D123.md,
journal/2026-10-09-d123-rex-d122-review.md.


## D-124 — Targeted S10 correction closes C1/C2/C3 (2026-10-09)

D124 addresses only the three concrete D123 findings. D122 files and prior
accepted evidence remain historical and unchanged.

C1: The metric example is now a chronological per-episode action input replayed
through a fresh eight-token ledger at each episode boundary. It derives all
request/delivery counts and false, late, duplicate, premature and wrong-group
classifications. The worked example yields requested=12, delivered=10,
denied=2; its first quota denial follows eight deliveries in that same episode.
A five-action claim of four deliveries plus one quota denial is rejected after
execution as DECLARED_LEDGER_MISMATCH. Ticks must strictly increase, one route
is allowed per tick, and outcome flags cannot be supplied by the vector.

C2: D124 computes the global Pareto frontier across all 32 DEV Code tuples and
vetoes every Fly tuple weakly dominated or metric-tied by any Code point before
matching, including dominators outside the existing symmetric tolerance.
Condition matches use only non-dominated frontier points and existing A/B
tolerances. All-vetoed gives NOT_COMPETITIVE; a surviving point without an
eligible frontier point gives NOT_MATCHED; otherwise MATCHED. Ties are
deterministic. Frontier, per-Fly dispositions and selected tuples freeze on
DEV; continuation and CODE_DOMINATES use only those same frozen tuples/statuses.
No additional DEV evaluations or tuning are added.

C3: Pair-shared recipe slots apply only to streams 1–6. The episode_identity_v1
namespace uses `(family_index, literal episode_index, stream=7, ordinal=0)`.
Static enumeration verifies 448/448 unique DEV identities. Collisions fail
closed without retry/rekey. Sidecars join on `(split_namespace, episode_id)`
and validate family/index addresses. D120 seed custody, locked batch IDs and
bootstrap design are retained.

Fresh suites: D124 21/21; D122 16/16; D120 9/9; D118 3/3; D108 13/13;
social radar 89/89; 151/151 total. JSON/schema and custody consistency, pins,
append-only DECISIONS, and `git diff --check` pass. No generator execution,
controller/calibration, synthetic/locked data, benchmark, social raw access,
FlyWire or A5 retune occurred. A5 remains S99 archived.

Disposition: **FREEZE_CANDIDATE** pending fresh independent review and a
separate owner Freeze decision. LAB-002 remains S10 / LAB_READY / UNFROZEN;
Protocol freeze and S20 remain closed.

Evidence: D124 protocol/spec/plan/vectors/tests, readiness matrix, correction
report, journal and checkpoint manifest.

### D-124 independent-review follow-up

The first review of commit `9b8783537300b83a620bf9e00acf874e9d14fb13`
returned NO_GO because the machine plan's generic `not_matched` wording could
overlap with the all-vetoed `NOT_COMPETITIVE` disposition. D124 follow-up
clarifies precedence in the plan and adds a regression binding the all-vetoed
case to `NOT_COMPETITIVE`; `NOT_MATCHED` now requires at least one surviving
Fly tuple and no eligible frontier comparator. This closes the wording
ambiguity without changing the frontier, grid, matching bands, or locked
selection. Focused D124 tests are now 22/22 and all inherited suites total
152/152 PASS. Verdict remains FREEZE_CANDIDATE pending a fresh independent
review of the follow-up commit; owner freeze remains separate.

### D-124 follow-up review disposition

Fresh independent review of follow-up commit
`54e64a30c4aadd2601de1a5e482d2a9938810356` returned **FREEZE_CANDIDATE**.
The reviewer confirmed the prior disposition-wording blocker is closed and
rechecked C1/C2/C3, all 152 regression tests, committed-byte pins, D122
preservation, append-only history, and preservation of unrelated untracked
assets. LAB-002 stays S10 / UNFROZEN. Owner freeze approval remains pending.
## D-125 — Owner approves D124 Protocol V1 freeze; LAB-002 S10 -> S20 (2026-10-09)

The owner explicitly authorized **Freeze D124 and proceed into S20**
in the 2026-10-09 conversation following the independent D124
FREEZE_CANDIDATE review. This fulfills the separate owner approval
reserved by D124. The accepted independent reviewer inspected commit
`54e64a30c4aadd2601de1a5e482d2a9938810356`; final
pre-freeze evidence commit is
`badde387b315dae7c9f3fed7f7829582e21cb2b6`.
D125 verified that the normative protocol/spec/plan and static
tests/vectors in these two commits are byte-identical. D124 baseline
checkpoint has 22/22 artifact/reference pins valid; 152/152 existing
regressions were passed at D124.

**Decision:** Freeze the EXACT existing D124 Synthetic Attention Protocol
V0 candidate Git blob bytes, without rewriting protocol text, under
immutable freeze ID `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`.
The authoritative D125 freeze manifest pins its source commit, Git
blob SHA-1, SHA-256 and byte size for normative Protocol, generator/
evaluator/mechanism specification, machine-readable plan, canonical
seven-field observation schema, D124 vectors/fixtures/tests, plus
supporting readiness and rights-boundary evidence. The D124 document
headings that call it an unfrozen S10 candidate are historical;
the D125 owner freeze and manifest supersede those status labels.

**Canonical transition:** sole active LAB-002 moves
S10/LAB_READY/UNFROZEN -> **S20/EXPERIMENT_LOCKED/FROZEN**.
A5 remains S99 ARCHIVED and unchanged. This is the experiment's
first owner-approved synthetic S20 entry, not a fresh benchmark.

S20 is limited to reproducing the approved synthetic generator,
shared causal encoder, evaluator-only hidden reference and harness.
Before generation of ANY experiment corpus, pin source/runtime versions
and pass frozen PRNG/recipe/wire/metric/static vectors, independent
byte-for-byte replay, action-independent Code/Fly consumer parity,
truth isolation, identity uniqueness and deterministic fail-closed
rules. Once qualified, acquire exactly the approved DEV address set;
locked data/secrets remain isolated and unused for contestant scoring.
S20 needs a separate reproducible dataset/schema acceptance before S30.

No Code/Fly contestant tuning/implementation (S40/S50), locked score
or winner (S70+), social raw content, FlyWire/connectome derivative
or A5 retune occurs in the D125 freeze block. A failed S20 conformance
requires STOP and versioned return to S10; do not patch frozen input,
rewrite golden expectations or choose favorable seeds.

Evidence:
- `experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json`
- `experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/checkpoint.json`
- `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_HANDOFF_D125.md`
- `journal/2026-10-09-d125-owner-freeze-open-s20.md`

## D-126 — Frozen Protocol V1 S20 implementation and DEV acquisition (2026-10-09)

D126 implements the owner-frozen D124 Protocol V1 under the existing LAB-002
S20 / EXPERIMENT_LOCKED state. The exact D125 frozen Git blobs were verified
10/10 before implementation. The addressed SplitMix64 generator, canonical
seven-field encoder, hidden evaluator/sidecar, scoring, and one-row causal
replay harness are pinned with CPython 3.14.4 and a standard-library-only
dependency inventory before DEV generation.

Gate 1: PASS. S20 executable tests 13/13; frozen D124 contract tests 22/22.
Gate 2: PASS. Exactly 448 DEVELOPMENT episodes (112 targets, 112 paired
decoys, 224 background negatives), each with 256 rows. All 448 IDs are unique;
112 target/decoy pairs pass nuisance checks; audited one-column nuisance
balanced accuracy is 0.50. A full regeneration matched all per-episode hashes
and both visible and evaluator-only output streams.

Contestant observations and evaluator truth are in separate local-only,
gitignored data/processed outputs with separate manifests and hashes. No
locked data/secrets, contestant policy, winner benchmark, social raw content,
FlyWire dependency, or A5 change was created.

Disposition: S20 EXIT CANDIDATE for independent Rex/GPT review. LAB-002
remains S20; S30 is not opened and A5 remains S99 ARCHIVED. See
experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D126.md,
journal/2026-10-09-d126-s20-implementation.md, and
experiments/LAB-002-social-news-radar/manifests/s20-implementation/checkpoint.json.
## D-127 — Independent D126 S20 review accepts DEV reproducibility, holds isolation exit (2026-10-09)

Reviewed D126 code commit 05c871600132df126395210d3a0f57a9a19ffb7a
and final checkpoint e279ba5ce22c8c797c744bd1bd23bf42a36fa7a4.
Frozen D125 LAB002 Synthetic Attention Protocol V1 and A5 S99 remain unchanged.

Fresh regressions 165/165 PASS. D125 frozen source pins 10/10 PASS;
fresh gate1 and verify-dev both PASS. All FOUR local generated files
(contestant tape and manifest; evaluator truth-sidecar and manifest)
match D126 SHA-256/byte pins. Independently verified 448/448 per-episode
tape hashes, exactly 114,688 rows, role counts 112 positives /
112 decoys / 224 background negatives and 448 unique evaluator IDs.
These are genuine synthetic mechanics/reproducibility results, NOT
Code/Fly contestant scores or real-news findings.

**Independent Gate 1 isolation finding R1:**
src/lab002_synthetic_s20.py::replay_two invokes contestant-like
callbacks in the SAME Python process and preloads the tape.
The full future observation JSONL and evaluator-only truth-sidecar
are readable through ordinary pathlib filesystem calls from a
consumer callback. A direct dynamic canary read both files in all
256 callback invocations while replay still claimed
byte_identical=True. The callback returned SKIP; no contestant
policy used an oracle. This demonstrates mechanical byte parity,
not enforced future/evaluator access control or a fresh-child
execution boundary. A separate evaluator/ subdirectory alone does
not meet the frozen D125 process/isolation requirement.

**Decision:** ACCEPT D126 Gate 2 DEV corpus fidelity/reproducibility,
HOLD S20 EXIT because full Gate 1 isolation proof is not met.
LAB-002 remains S20 / EXPERIMENT_LOCKED, Protocol V1 FROZEN;
S30 CLOSED; A5 S99 ARCHIVED unchanged.

One bounded D128 S20 implementation repair is authorized:
real fresh-child one-row-at-a-time mechanics replay with a
consumer-inaccessible evaluator and future-tape boundary, adversarial
negative access tests, and updated code/source/runtime pins.
Retain all D126 DEV hashes and frozen generator/evaluator algorithms.
No protocol rewrite, social raw data, FlyWire, Code/Fly policy
implementation/calibration, locked data generation, benchmark, A5
retuning or automatic S30 transition. After conformance, return for
independent S20 exit review and a separate owner decision.

Evidence: experiments/LAB-002-social-news-radar/S20_REVIEW_D127.md,
journal/2026-10-09-d127-rex-d126-s20-review.md,
and manifests/d127-rex-s20-review/checkpoint.json.

## D-128 — Windows AppContainer closes the S20 consumer isolation gap (2026-10-09)

D128 repairs only the D127 S20 implementation blocker. The frozen D124 Protocol
V1 source bytes, generator/evaluator algorithms and existing DEVELOPMENT corpus
remain unchanged.

The trusted harness now launches each scripted consumer in a fresh Windows
AppContainer process with a unique package SID, one-core affinity and one-process
job. It sends one challenged canonical observation row over IPC and waits for
the matching action before releasing the next row. The child receives only
standard IPC handles and a minimized environment. The supervisor retains the
future tape, truth and private quota. Consumer AppContainer state is cleared at
episode boundaries; per-episode eight-delivery quotas reset independently.
CPU and peak RSS enforcement retain the frozen 100 ms and 64 MiB limits.

Adversarial D128 tests pass 7/7: protected absolute, extended and traversal
paths are denied; parent truth/tape environment values are absent; a marked
inheritable sidecar handle fails as invalid in the child; cross-consumer state
cannot be read; early/extra or malformed actions fail closed; CPU/RSS excess
terminates; repeated fresh children preserve 256-row byte parity and private
quota resets. Runtime provenance is CPython 3.14.4 on Windows 11 build
10.0.26200. Temporary package-SID ACLs on the Python runtime were removed after
verification; no elevated or machine-wide security change was made.

Gate 1 passes: frozen source pins 10/10, S20 tests 13/13, D128 tests 7/7 and
D124 tests 22/22. Full inherited regressions pass 165/165; total with D128 is
172/172. `verify-dev` passes with the exact D126 visible and truth hashes and
all four local payload/manifest pins unchanged. These are mechanics and data
reproducibility results only, not Code/Fly performance evidence.

**Disposition:** S20 EXIT CANDIDATE pending independent review and separate
owner exit decision. LAB-002 remains S20 / EXPERIMENT_LOCKED; S30 stays CLOSED;
A5 stays S99 archived. No Code/Fly policy, locked corpus, comparative
benchmark, social content or FlyWire work occurred.

Evidence: `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D128.md`,
`journal/2026-10-09-d128-s20-isolation-repair.md`, and
`experiments/LAB-002-social-news-radar/manifests/d128-s20-isolation-repair/checkpoint.json`.
## D-129 — Independent D128 S20 isolation accepted; exit held for two narrow reproducibility defects (2026-10-09)

Rex/GPT independently reviewed D128 at
ef313b29107a4dcf65dfef9dff8c206d6200a3d7, with D127 as baseline.
Fresh Windows tests: 7/7 adversarial D128 AppContainer, 13/13 S20
implementation, 22/22 D124, 16/16 D122, 9/9 D120, 3/3 D118,
13/13 D108, 89/89 social radar = **172/172 PASS**.
D125 frozen Git-blob pins 10/10, D128 implementation pins 5/5,
and local unchanged DEV corpus/manifest hashes 4/4 all PASS.
Fresh verify-dev proves 448 episodes and 114,688 observation rows
with identical evaluator-truth and observation SHA-256. A5 S99 preserved.

**D127 R1 is closed:** D128 actually launches new AppContainer child
processes, verifies their OS security identity, restricts filesystem/
inherited handles, and delivers challenged rows one at a time. The
adversarial tests deny future tape and evaluator-truth access; a
scripted consumer cannot rely on the former same-process oracle path.
No real Code/Fly contestants ran and no advantage is claimed.

**R2 — evidence SHA inconsistency:** D128 checkpoint claimed 10 committed
artifact pins, but independent exact Git-blob audit returned 8/10.
S20_IMPLEMENTATION_REPORT_D128.md is pinned as 6763 CRLF bytes but the
committed LF blob is 6635 bytes. D128 journal pinned as 3957 CRLF
bytes but committed LF blob is 3886 bytes. Both worktree hashes match
the incorrect pins; after CRLF->LF normalization, their bytes equal
the committed content. This is bookkeeping, not substantive drift.

**R3 — clean-build Gate 1 ordering:** scripts/lab002_s20.py::run_gate1()
now invokes the D128 adversarial suite, but two tests require the
local-only DEV observations/truth files before testing isolation.
No data/processed/lab002_s20_dev files are tracked in Git. A new
checkout consequently cannot pass Gate 1 before acquiring a corpus,
contradicting the frozen D125 Gate1-before-corpus reproducibility gate.
Use separate temporary protected adversarial canary files instead.

**Decision:** ACCEPT D128's AppContainer mechanism and the D126 corpus;
HOLD S20 EXIT pending ONE D130 bounded correction of R2/R3 only.
Preserve frozen Protocol V1, AppContainer mechanics, generator/encoder/
evaluator, exact DEVELOPMENT data bytes and hashes, and A5 S99.
Re-pin the two documentary artifacts from committed Git bytes and make
Gate1 isolation canaries independent of the corpus; refresh test
implementation hashes and prove clean-build sequence without changing
data. Then independent S20 exit review plus separate owner S30 approval.

LAB-002 remains S20 / EXPERIMENT_LOCKED / FROZEN. S30 remains CLOSED.
No Code/Fly policies, locked generation, benchmark, social raw content,
FlyWire source, A5 retune or automatic lifecycle transition.

Evidence: experiments/LAB-002-social-news-radar/S20_REVIEW_D129.md,
journal/2026-10-09-d129-rex-d128-s20-review.md, and
experiments/LAB-002-social-news-radar/manifests/d129-rex-s20-review/checkpoint.json.


## D-130 — D129 R2/R3 reproducibility repair (2026-10-09)

D130 resolves only D129's documentary Git-blob pin and clean-workspace Gate 1 findings. A versioned erratum audits all ten D128 artifact paths against exact committed Git blobs at D128 commit ef313b29107a4dcf65dfef9dff8c206d6200a3d7; it corrects only the report and journal SHA-256/byte entries and preserves the historical D128 checkpoint. The CRLF worktree files normalize byte-for-byte to those committed LF blobs.

D128 adversarial tests now create and parent-verify temporary synthetic protected canaries before starting AppContainer children, so Gate 1 does not depend on a local DEV corpus. Absolute, extended, traversal and inheritable-handle denials remain exercised; missing files cannot count as successful denials. A separate clean Git worktree at source commit 1ac4d80926e02941f804ad44fd3227abaffe779c passes the actual Gate 1 command and post-Gate-1 pin generation; generated pin bytes equal the committed blob.

Fresh verification passes 173/173 tests (172 inherited plus one D130 EOL regression), D125 source pins 10/10, Git-clean implementation pins with blob SHA-1s, verify-dev, and all four existing DEVELOPMENT file pins. Frozen Protocol V1, D128 isolation production code and accepted DEV bytes remain unchanged. Keep LAB-002 at S20 / EXPERIMENT_LOCKED and A5 S99 archived. **S20 EXIT CANDIDATE pending fresh independent Rex/GPT review and separate owner decision; S30 remains closed.**

Evidence: experiments/LAB-002-social-news-radar/S20_REPRODUCIBILITY_CORRECTION_D130.md, experiments/LAB-002-social-news-radar/manifests/d130-d128-pin-correction/d128-artifact-pin-erratum.json, experiments/LAB-002-social-news-radar/manifests/d130-s20-correction/checkpoint.json, and journal/2026-10-09-d130-s20-reproducibility-repair.md.
## D-131 — Independent acceptance of LAB-002 S20 Exit; owner transition pending (2026-10-09)

Rex/GPT independently reviewed D130 final commit
4463392e7063f7818f08c94719c0a21b484c445b after D129 had held
S20 Exit for R2 (incorrect two historical CRLF worktree pins) and
R3 (Gate 1's circular dependency on locally generated DEV corpus).

R2 independently CLOSED: D130's versioned erratum matches exact Git
blob bytes/size/SHA-256/object ID for all 10 historical D128 files.
Only the D128 report and journal pins were corrected (6635 and 3886
committed LF bytes); historical D128 checkpoint remains intact.

R3 independently CLOSED: created a temporary detached Git worktree
at FINAL D130 HEAD (not just its preceding source commit), with
no DEV corpus before or after. Ran actual Gate 1 successfully:
14 S20 conformance, 7 Windows AppContainer adversarial isolation,
22 frozen D124 contract tests and 10/10 D125 frozen source pins.
The real implementation pin writer/validator then produced
2247 bytes IDENTICAL to the exact committed implementation-pin blob.
Temporary worktree cleaned without touching the owner's DEV files.

Fresh inherited tests: D122 16, D120 9, D118 3, D108 13,
social radar 89 = 130 PASS. Combined unique tests 173/173 PASS.
D130's own committed artifact pins 10/10, implementation pins 5/5
and unchanged local DEV corpus/manifest hashes 4/4 all PASS. Fresh
verify-dev confirms 448 synthetic episodes/114688 observation rows
and identical contest-visible and evaluator-only hashes.

D128 OS AppContainer isolation remains accepted; frozen D125
Synthetic Attention Protocol V1 and D124 normative content unchanged.
These are engineering reproducibility/isolation findings, not Fly
vs Code performance evidence or real news-quality findings.

**Independent decision: ACCEPT S20 EXIT GATE SATISFIED.** D131 is
review-only and does NOT authorize or perform S20->S30.
LAB-002 remains S20/EXPERIMENT_LOCKED/FROZEN; A5 S99 archived,
S30 CLOSED; owner exit approval remains PENDING.

**Next:** ask owner for explicit acceptance of S20 exit and
authorization for a separate S30 transition checkpoint. Once approved,
S30 is only data validation (labels/splits/leakage/reference checks),
not Code/Fly implementation/tuning or locked evaluation.
No additional S20 patch required.

Evidence: experiments/LAB-002-social-news-radar/S20_REVIEW_D131.md,
journal/2026-10-09-d131-rex-d130-s20-exit-review.md, and
experiments/LAB-002-social-news-radar/manifests/d131-rex-s20-exit-review/checkpoint.json.
## D-132 — Owner APPROVES LAB-002 S20 exit and transition to S30 DATA_READY (2026-10-10)

After independent D131 ACCEPTED the S20 exit and explicitly reserved a
separate owner decision before S30, the owner approved ("โอเคอนุมัติ")
on 2026-10-10 (Asia/Bangkok). This is authorization to close S20 and
open ONLY S30. No other phase or benchmark was authorized.

**Decision:** Sole active LAB-002 transitions
**S20/EXPERIMENT_LOCKED -> S30/DATA_READY**. The synthetic experiment
Protocol V1 remains FROZEN from exact D125/D124 source bytes. The D131
independent S20 exit receipt (commit
5ee10b1ab58112937810b6848dbe4c77dd488a26) remains immutable
historical evidence; D132 adds the owner transition authority.

S20 exit basis: D131 independently accepted D130's R2 historical
Git-blob pin corrections and R3 clean-checkout Gate1-before-corpus
repair, verified 173/173 inherited+fresh tests, 10/10 frozen source
pins, 5/5 implementation pins, 4/4 DEV artifact pins, actual Windows
AppContainer isolation and exact causal DEV regeneration. D132 freshly
checked D131 committed-review pins 5/5 and ran verify-dev: 448
episodes/114688 rows with unchanged observation/truth SHA-256. These
prove engineering reproducibility and permission to validate data;
they do NOT establish Fly vs Code advantage.

**S30 scope:** Independently validate frozen DEVELOPMENT data schema,
provenance, evaluator-only target truth, causal-prefix sufficiency,
7-family role counts, 112 matched target/decoy pairs, nuisance
matching, split controls, label/data-leakage guardrails and
fail-closed behavior. Existing local-only DEV bytes remain pinned;
no reseeding, regeneration to improve quality, data correction or
unauthorized access to future locked batches. Workstream B social
rights remain unresolved independently.

S30 Exit is NOT yet met; S40, S50, S60, S70 and later phases remain
CLOSED. No Code/Fly contestant implementation or tuning, locked data,
scientific benchmark, FlyWire source, raw social posts or A5 retune
occurs in D132. A5 remains S99 archived.

Next action: run S30 QA in a fresh work block from
`experiments/LAB-002-social-news-radar/S30_DATA_VALIDATION_HANDOFF_D132.md`.
S30 worker must return versioned evidence and S30 EXIT CANDIDATE or
S30 BLOCKED. Independent S30 exit review and a separate owner
S30->S40 decision are required before baseline implementation.

Evidence:
- `experiments/LAB-002-social-news-radar/manifests/d132-owner-s20-exit-open-s30/checkpoint.json`
- `journal/2026-10-10-d132-owner-approve-s20-exit-open-s30.md`
- `experiments/LAB-002-social-news-radar/S30_DATA_VALIDATION_HANDOFF_D132.md`.

## D-134 — Owner authorizes bounded S30 -> S20 return for D133 repair (2026-10-13)

D133 independently blocked S30 because the pinned D126 DEVELOPMENT
corpus has 158 per-tick `missing_count` and `coverage_milli`
mismatches. The frozen mask indices refer to recipe records sorted by
opaque key, but D126 computes dropped ticks through original recipe order.

After this defect and the required lifecycle return were explained, the
owner explicitly replied `อนุมัติ`. **Decision:** canonical LAB-002
returns **S30 / DATA_READY -> S20 / EXPERIMENT_LOCKED** for one bounded
repair path. Protocol V1 remains frozen; D124 normative bytes, DEV seed,
split/address rules, role counts and AppContainer isolation requirements
are unchanged.

Authorized S20 work: correct only the mask-position-to-tick mapping, add
regression coverage, pass Gate 1, refresh implementation pins, preserve
the invalid D126 corpus as historical D133 evidence, and generate/verify
a deterministic replacement DEVELOPMENT corpus under the unchanged
frozen rules.

No S40, Code/Fly policy implementation/tuning, locked generation,
benchmark, real social content, FlyWire or A5 work is authorized.
After corrected S20 evidence is complete, stop for fresh independent S20
exit review and another owner decision before reopening S30.

Evidence: D133 validation; D134 journal/checkpoint; and
S20_MISSINGNESS_CORRECTION_HANDOFF_D134.md.


## D-136 — Independent acceptance of corrected LAB-002 S20 exit (2026-10-14)

D136 independently reviewed the D134-D135 missingness repair path without
accepting D135's report as proof. Fresh Gate 1 passed on both the canonical
tree and a clean detached D135 worktree with no DEV corpus: 15/15 S20
implementation, 7/7 AppContainer isolation, 22/22 D124 contract and 10/10
frozen-source pins. Fresh inherited regressions passed 130/130.

Fresh `verify-dev` and a separate temporary full regeneration reproduced
448 episodes / 114,688 rows with observations SHA-256
`2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
and truth SHA-256
`09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.
Reviewer-authored code outside the repository independently reconstructed the
frozen opaque-key mask mapping and found 0 mask/tick mismatches, 0 coverage
mismatches and no unexpected old/new field changes. A separate schema and
provenance pass found no wire/manifest errors.

**Decision:** ACCEPT the corrected S20 EXIT GATE as technically satisfied.
This is review-only and does not authorize or perform S20 -> S30. LAB-002
remains S20 / EXPERIMENT_LOCKED / Protocol V1 FROZEN; S30 and S40 remain
closed pending a separate explicit owner decision.

D136 also records two non-blocking findings. P1: candidate source fix
`38b5823` was developed on an isolated branch before D134 authorization while
canonical state was still S30; canonical main/pins/corpus were untouched until
after D134, so this is a process/lifecycle deviation rather than a D135 data
validity failure. Do not repeat the pattern. P2:
`tests/test_raw_news_signal_arena_v4.py` is a stale historical test asserting
D-049 in current state; retire or rewrite it separately rather than treating it
as a current LAB-002 gate.

Next: ask the owner for explicit acceptance of D136 and authorization for a
separate S20 -> S30 transition. If approved, rerun full independent S30 data
validation against the corrected D135 DEVELOPMENT corpus.

Evidence: `experiments/LAB-002-social-news-radar/S20_REVIEW_D136.md`,
`experiments/LAB-002-social-news-radar/manifests/d136-independent-s20-exit-review/checkpoint.json`,
and `journal/2026-10-14-d136-independent-s20-exit-review.md`.


## D-137 — Owner accepts D136 and reopens LAB-002 S30 DATA_READY (2026-10-14)

D136 independently accepted the corrected D135 S20 exit gate and explicitly
reserved the state transition for a separate owner decision. The owner now
replied `อนุมัติ เปิดเลย`.

**Decision:** accept D136 and transition the sole active LAB-002 experiment
**S20 / EXPERIMENT_LOCKED -> S30 / DATA_READY**. This authorization opens S30
only. Protocol V1 remains frozen; S40 and all later stages remain closed.

Fresh `verify-dev` immediately before the transition reproduced the corrected
D135 corpus: 448 episodes / 114,688 rows, observations SHA-256
`2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
and truth-sidecar SHA-256
`09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.
No source, implementation pin, seed/split rule or corpus byte changed in D137.

**S30 scope:** fresh independent DEVELOPMENT data-quality/reference validation
only. Validate schema/provenance/hashes, evaluator truth, causal prefixes and
deadlines, role/address identity, all 112 target/decoy pairs, nuisance/leakage
guards, corrected missingness/coverage and fail-closed behavior. Do not repair
or regenerate data during S30. Any material defect blocks S30.

No Code/Fly implementation or tuning, locked LAB-002 generation, benchmark,
real social raw-content processing, FlyWire work or A5 modification is
authorized. Even if S30 validation passes, S40 requires a fresh independent
S30 exit review and another separate owner transition decision.

Next: run one fresh full independent S30 validation work block against the
corrected D135 DEVELOPMENT corpus and return S30 EXIT CANDIDATE or S30 BLOCKED.

Evidence: `experiments/LAB-002-social-news-radar/manifests/d137-owner-accept-d136-open-s30/checkpoint.json`
and `journal/2026-10-14-d137-owner-accept-d136-open-s30.md`.


## D-141 — Independently ACCEPT LAB-002 S30 exit gate (2026-10-14)

D141 independently reviewed final D140 commit `7706a62` from a fresh detached
worktree. The committed corrected broad validator again returned S30 EXIT
CANDIDATE with zero failure reasons; EOL regression, truth/pair cross-check,
S30 unit tests 6/6 and the unchanged mask checker all passed.

Fresh D141 broad measurements, EOL results and truth/pair results are
semantically identical to the committed D140 clean-worktree evidence. An
adversarial temporary content mutation of a pinned source was correctly
rejected with `IMPLEMENTATION_WORKTREE_GIT_CLEAN_MISMATCH`, then restored.

Git scope review found no canonical `src/`, `scripts/`, `tests/` or
`data/` changes from D139 through final D140, and all canonical DEVELOPMENT
hashes remain unchanged.

**Decision:** ACCEPT S30 EXIT GATE SATISFIED.

This is review-only. LAB-002 remains **S30 / DATA_READY**; S40 remains CLOSED.
The next action is an explicit owner decision on whether to accept D141 and
authorize a separate **S30 -> S40 / BASELINES_READY** transition. No Code/Fly
implementation or tuning begins before that owner decision.

Evidence: `experiments/LAB-002-social-news-radar/S30_REVIEW_D141.md`,
`experiments/LAB-002-social-news-radar/manifests/d141-independent-s30-exit-review/checkpoint.json`,
and `journal/2026-10-14-d141-independent-s30-exit-review.md`.


## D-142 — Owner accepts D141 and opens LAB-002 S40 BASELINES_READY (2026-10-14)

D141 independently accepted the corrected LAB-002 S30 exit gate and reserved
the transition for a separate owner decision. The owner now replied
`อนุมัติ`.

**Decision:** accept D141 and transition the sole active LAB-002 experiment
**S30 / DATA_READY -> S40 / BASELINES_READY**.

Fresh `verify-dev` immediately before the transition passed with 448
DEVELOPMENT episodes / 114,688 rows and the unchanged D141-approved
observation/truth hashes. D142 changes state/documentation only.

**Authorized S40 scope:** implement, evaluate/calibrate and freeze the frozen
Code-32 baseline on DEVELOPMENT only. Evaluate all 32 frozen lexicographic
tuples exactly once, use the frozen DEV objective and lower-index tie rule, and
freeze the selected Code tuple, complete Code Pareto frontier and
source/config/runtime/input evidence. `Route-All -> LLM` remains the
downstream workload/cost reference; no separate LLM radar contestant is
required by LAB-002.

Fly-inspired-32 remains closed until S50. No locked LAB-002 batch generation
or inspection, benchmark/winner claim, S50+ transition, real social raw
content, FlyWire or A5 modification is authorized.

Next: run a separate S40 Code-32 work block and return reproducible S40
exit-candidate evidence or BLOCK. Fresh independent S40 exit review and a
separate owner S40 -> S50 decision are required before Fly implementation.

Evidence: `experiments/LAB-002-social-news-radar/manifests/d142-owner-accept-d141-open-s40/checkpoint.json`
and `journal/2026-10-14-d142-owner-accept-d141-open-s40.md`.


## D-151 — Independently ACCEPT LAB-002 S40 exit gate (2026-10-15)

D151 independently reviewed exact committed D150 checkpoint `ec68910` from a
fresh detached clean worktree. The committed D150 verifier passed with zero
errors and reproduced winner 17, exact-objective tie [17,19], Code Pareto
frontier [9,10,17], result hash and deterministic selection hash.

A separate stdlib-only reviewer that imports neither the S40 policy nor selector
replayed configs 9/10/17/19 over all 448 DEVELOPMENT episodes (458,752 policy
ticks), independently reconstructing frozen Code equations and route accounting
from DEV bytes/evaluator truth. Tuple identity, request accounting, exact
metrics/family scores, every per-episode action hash and combined digest matched
D150 with zero replay errors.

A separate protocol cross-check confirmed frozen grid/order/objective/tie/Pareto
constants and found no D149->D150 canonical src/scripts/tests/data change.
Hard resource ceilings remain satisfied; comparative CPU timing remains
unqualified and no speed advantage claim is made.

**Decision:** ACCEPT S40 EXIT GATE SATISFIED.

This is review-only. LAB-002 remains **S40 / BASELINES_READY** and S50 remains
CLOSED. The exact next action is an explicit owner decision on whether to accept
D151 and authorize a separate **S40 -> S50 / FLY_READY** transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S40_REVIEW_D151.md`
- `experiments/LAB-002-social-news-radar/manifests/d151-independent-s40-exit-review/checkpoint.json`
- `journal/2026-10-15-d151-independent-s40-exit-review.md`.


## D-152 — Owner accepts D151 and opens LAB-002 S50 FLY_READY (2026-10-15)

D151 independently accepted the LAB-002 S40 exit gate and reserved the
transition for a separate owner decision. The owner now replied
`เอาเลย s50`.

**Decision:** accept D151 and transition the sole active LAB-002 experiment
**S40 / BASELINES_READY -> S50 / FLY_READY**.

Fresh transition verification reran the committed D150 verifier with zero
errors, confirmed frozen Code winner config 17, Code Pareto frontier
`[9,10,17]`, exact result/selection hashes, and unchanged DEVELOPMENT
observation/truth hashes.

Code is immutable from S50 onward.

**Authorized S50 scope:** implement/evaluate/freeze Fly-inspired-32 on
DEVELOPMENT only using tuple order
`(eta,decay_milli,beta,novelty_weight,theta)` and the frozen 32-point grid.
Evaluate every Fly tuple exactly once on the same 448 DEV episodes and
eight-delivery episode quota, select with the frozen DEV objective/lower-index
tie rule, and freeze Fly source/config/runtime/input/result evidence. After all
Fly DEV points exist, freeze the Protocol V1 Code-grid dominance veto and A/B
DEV condition/comparator dispositions against the immutable Code frontier.

No locked data, S60/S70 transition, Code retuning/reselection, benchmark/winner
claim, real social raw content, FlyWire/connectome dependency or A5 change is
authorized.

Next: separate S50 implementation/conformance work, then a precommitted one-pass
Fly-32 DEV plan before any selection outcome is observed. Fresh independent S50
exit review and a separate owner S50 -> S60 decision are required afterward.

Evidence:
`experiments/LAB-002-social-news-radar/manifests/d152-owner-accept-d151-open-s50/checkpoint.json`
and `journal/2026-10-15-d152-owner-accept-d151-open-s50.md`.


## D-156 — Independently ACCEPT LAB-002 S50 exit gate (2026-10-15)

D156 independently reviewed exact committed D155 checkpoint `2581ae2` from a
fresh detached clean worktree. The committed D155 verifier passed with zero
errors and reproduced winner 18, exact-objective tie [18,26], A=MATCHED
Fly1/Code9, B=NOT_MATCHED, result hash and deterministic selection hash.

A separate stdlib-only reviewer that imports neither the S50 Fly policy nor
selector replayed Fly configs 1/18/26 over all 448 DEVELOPMENT episodes
(344,064 policy ticks), independently reconstructing frozen h/z/age equations
and route accounting from DEV bytes/evaluator truth. Tuple identity, request
accounting, exact metrics/family scores, every per-episode action hash and
combined digest matched D155 with zero replay errors.

A separate protocol/immutability cross-check confirmed the frozen Fly
grid/order/objective/tie, frozen comparator dispositions, no D154->D155
canonical src/scripts/tests/data change, and no change to frozen D150 Code
source/result. Hard resource ceilings remain satisfied; comparative CPU timing
remains unqualified and no speed advantage claim is made.

**Decision:** ACCEPT S50 EXIT GATE SATISFIED.

This is review-only. LAB-002 remains **S50 / FLY_READY** and S60 remains CLOSED.
The exact next action is an explicit owner decision on whether to accept D156
and authorize a separate **S50 -> S60 / BENCHMARK_READY** transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S50_REVIEW_D156.md`
- `experiments/LAB-002-social-news-radar/manifests/d156-independent-s50-exit-review/checkpoint.json`
- `journal/2026-10-15-d156-independent-s50-exit-review.md`.


## D-157 — Owner accepts D156 and opens LAB-002 S60 BENCHMARK_READY (2026-10-15)

D156 independently accepted the S50 exit gate and reserved the transition for a
separate owner decision. The owner now replied `ลุยต่อเลย`.

**Decision:** accept D156 and transition LAB-002
**S50 / FLY_READY -> S60 / BENCHMARK_READY**.

Fresh transition verification reran committed D150 Code and D155 Fly verifiers
with zero errors. Frozen Code config/frontier, frozen Fly config, DEV comparator
dispositions and result/selection hashes remain unchanged. Code and Fly are
immutable from S60 onward.

**Authorized S60 scope:** DEVELOPMENT-only shared input/runtime/isolation/
resource/measurement conformance. Prove identical canonical row bytes/causal
order, common runtime/parser/guard/logging boundaries, separate private policy
state, fresh-child one-core parity, hard CPU/RSS ceilings, measurement ordering
and timer qualification, then freeze S70-ready execution/logging pins.

No LAB-002 hybrid was frozen; S60 may not create one. No locked seeds/salts,
locked data, S70 execution, Code/Fly retuning, benchmark winner claim, real
social raw content, FlyWire or A5 work is authorized.

Next: separate S60 DEV-only harness/readiness work, then fresh independent S60
exit review and separate owner S60 -> S70 decision before locked execution.

Evidence:
`experiments/LAB-002-social-news-radar/manifests/d157-owner-accept-d156-open-s60/checkpoint.json`
and `journal/2026-10-15-d157-owner-accept-d156-open-s60.md`.


## D-161 — Independently ACCEPT LAB-002 S60 exit gate (2026-10-15)

D161 independently reviewed exact committed D160 checkpoint `f9f7ead` from a
fresh detached clean worktree. The committed D160 verifier passed with zero
errors and reproduced all 448 DEV tape/action hashes, 224/224 lane balance,
input/consumed parity, hard resource gates, result hash and deterministic harness
hash.

A separate stdlib-only reviewer that imports no S60 harness code independently
recomputed tape identities, frozen Code9/Fly1 action hashes, lane assignment,
isolation/resource gates, encoder/child/end-to-end measurement arithmetic, CPU
qualification, source/data pins and harness hash with zero errors.

A separate boundary cross-check confirmed the frozen Code/Fly source/results are
unchanged, no hybrid is retained, D159->D160 has no scientific diff, and no
LAB-002 locked data path exists. Comparative CPU remains UNQUALIFIED under the
frozen timer rule; no speed claim is made.

**Decision:** ACCEPT S60 EXIT GATE SATISFIED.

This is review-only. LAB-002 remains **S60 / BENCHMARK_READY** and S70 remains
CLOSED. The exact next action is an explicit owner decision on whether to accept
D161 and authorize a separate **S60 -> S70 / RUNNING** transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S60_REVIEW_D161.md`
- `experiments/LAB-002-social-news-radar/manifests/d161-independent-s60-exit-review/checkpoint.json`
- `journal/2026-10-15-d161-independent-s60-exit-review.md`.


## D-162 — Owner accepts D161 and opens LAB-002 S70 RUNNING (2026-10-15)

D161 independently accepted the S60 exit gate and reserved locked execution for
a separate owner decision. The owner now replied `เอาเลยลุย`.

**Decision:** accept D161 and transition LAB-002
**S60 / BENCHMARK_READY -> S70 / RUNNING**.

Fresh transition verification reran D150 Code, D155 Fly and D160 S60 verifiers
with zero errors. Frozen Code/Fly/harness evidence remains immutable.

D162 is transition-only: no locked seed/salt, commitment, batch, tape,
controller output or S80 analysis is created here.

**Authorized next S70 sequence:** create two independent evaluator-only seed
masters and salts outside Git/shared workspace; publish both frozen commitments
and exact generation/execution pins in a separate commitment-only checkpoint;
commit/push it before any locked generation; then generate and execute exactly
the two frozen 448-episode locked batches A/B with no replacement/top-up or
outcome selection. Only condition A Code9/Fly1 is eligible; B is frozen
NOT_MATCHED.

No retuning/rematching/hybrid rescue, no S80 analysis, and no locked outcome
interpretation before sealed tape/output/log hashes.

Evidence:
- `experiments/LAB-002-social-news-radar/manifests/d162-owner-accept-d161-open-s70/checkpoint.json`
- `journal/2026-10-15-d162-owner-accept-d161-open-s70.md`.


## D-166 — Record LAB-002 S70 locked execution INVALID on hard CPU ceiling (2026-10-15)

D165 locked A/B generation seals were already committed/pushed. The first and
only D164-authorized condition-A execution attempt then began on locked batch A
using frozen Code9/Fly1.

The run failed closed with
`lab002_synthetic_isolation.ChildFailure:
EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`
against the frozen 0.100000 s child CPU hard ceiling. The exception came from
the Code future, identifying frozen Code9 as the failing policy.

**Decision:** classify the locked execution as **INVALID** under Protocol V1.
No accepted atomic A output/seal exists; B was not started; no partial locked
scientific output is accepted.

D164 one-pass-only/manual-rerun-prohibited authority is consumed. Do not retry
A, start B, weaken the ceiling, retune contestants or reuse D164 as execution
authority.

D165 generation seals remain valid. Secrets remain unrevealed and S80 remains
closed. No locked quality/continuation/dominance/winner metric exists.

Exact next: commit/push D166, then perform a fresh independent failure review
without rerunning locked controllers. Any recovery requires a new explicit owner
decision and new versioned authority.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_LOCKED_EXECUTION_INVALID_D166.md`
- `experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/checkpoint.json`
- `journal/2026-10-15-d166-s70-locked-execution-invalid.md`.


## D-167 — Independently ACCEPT D166 INVALID classification (2026-10-15)

D167 independently reviewed exact committed D166 checkpoint `d9345cd` without
rerunning locked controllers.

It accepts the preserved process observation that frozen Code9 measured
0.109375 s CPU against the frozen 0.100000 s hard ceiling, then independently
verifies that D164, Protocol V1 and executable isolation source require an
INVALID disposition and prohibit same-plan retry.

Review confirms:
- D164 one-pass-only/manual-rerun-prohibited;
- 100 ms immutable hard ceiling;
- Protocol hard breach => INVALID;
- fail-closed CPU checks in source;
- preserved D165 generation seals;
- no D165->D166 scientific source/data change;
- no committed accepted A/B run output/seal or secret-reveal artifact;
- no S80 analysis.

**Decision:** ACCEPT D166 INVALID CLASSIFICATION.

D164 execution authority is consumed. State remains **S70 / RUNNING**,
invalid/incomplete; S80 remains CLOSED.

Exact next is an owner decision: terminate/archive the current run as INVALID,
or explicitly authorize a new versioned recovery design/authority for fresh
review before any further locked execution.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_REVIEW_D167.md`
- `experiments/LAB-002-social-news-radar/manifests/d167-independent-d166-failure-review/checkpoint.json`
- `journal/2026-10-15-d167-independent-d166-failure-review.md`.


## D-168 — Owner authorizes LAB-002 versioned recovery V2 (2026-10-15)

The owner explicitly authorizes a versioned Protocol V2 recovery with a
10-minute child process-CPU validity ceiling while preserving V1/D166/D167 in
full and requiring new rules before the next locked run.

**Decision:** authorize a minimal V2 amendment only.

V2 changes:
- child process-CPU validity hard ceiling becomes **600.0 seconds/episode**.

V2 preserves:
- frozen condition A Code9/Fly1;
- B=NOT_MATCHED;
- 64 MiB RSS hard ceiling;
- causal input/AppContainer/one-core rules;
- measurement and CPU-qualification semantics;
- inference/continuation gates;
- one-pass/no-manual-rerun discipline;
- no retuning/reselection/rematching/hybrid.

Historical V1 remains immutable: D166 remains INVALID under its 0.100000 s
ceiling and D164 authority remains consumed.

V2 must use fresh independent commitments and fresh locked batches. V1 A/B and
V1 secrets are not reused or revealed.

D168 creates no V2 protocol freeze, source, secret, commitment, locked batch or
run.

Exact next: freeze and independently review
`LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2` before any new locked execution.

Evidence:
- `experiments/LAB-002-social-news-radar/manifests/d168-owner-authorize-v2-recovery/checkpoint.json`
- `journal/2026-10-15-d168-owner-authorize-v2-recovery.md`.


## D-169 — Freeze LAB-002 Protocol V2 recovery rules (2026-10-15)

D169 freezes a minimal `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2` recovery
candidate before any new locked custody or run.

**Single scientific validity change:** child process-CPU hard ceiling becomes
**600.0 seconds/episode**.

Preserved: frozen Code9/Fly1, B=NOT_MATCHED, 64 MiB RSS, generator/schema/
causal/isolation/quota rules, measurement and timer-qualification semantics,
inference/continuation gates, hard-breach INVALID disposition and one-pass/no-
manual-rerun discipline.

V2 uses fresh batch IDs, fresh independent evaluator secrets, V2-specific
commitment/PRNG domains and fresh locked A/B batches. V1 D164/D165 material is
not reused or revealed; V1 D166/D167 remains immutable historical evidence.

D169 creates no V2 implementation, secret, commitment, batch or run.

**Decision:** freeze V2 rules as a candidate pending fresh independent D170
review. No V2 implementation or locked custody before D170 accepts the freeze.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_D169.md`
- `experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/protocol-v2.json`
- `experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/checkpoint.json`
- `journal/2026-10-15-d169-protocol-v2-freeze.md`.


## D-170 — Block V2 activation on historical pin normalization (2026-10-15)

Independent D170 review accepts the owner authority, V2 600 s CPU ceiling,
frozen Code9/Fly1 pair, fresh V2 custody, preserved V1 INVALID history and the
exact allowed scientific change set.

**Decision:** BLOCK V2 activation only because historical tracked-artifact pins
were expressed as checkout/worktree bytes rather than Git-clean committed blob
bytes. EOL normalization makes the former non-portable across clean checkouts.

No V2 scientific rule is rejected or changed. No V2 implementation or locked
custody exists.

Exact next: D171 versioned Git-clean pin correction for all historical tracked
artifacts, followed by a fresh independent review before V2 activation.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_REVIEW_D170.md`
- `experiments/LAB-002-social-news-radar/manifests/d170-independent-v2-freeze-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d170-independent-v2-freeze-review/independent-protocol-review.json`
- `journal/2026-10-15-d170-v2-freeze-review-blocker.md`.


## D-171 — Correct V2 historical pins to Git-clean blob semantics (2026-10-15)

D170 blocked V2 activation only because D169 historical pins were based on
checkout/worktree bytes.

**Decision:** correct historical pin representation only.

All tracked historical artifacts are now pinned by Git-clean committed blob
length, SHA-256 and blob SHA-1 at fixed commit `2d5c39e`. Verification uses
Git object bytes rather than checkout bytes.

No V2 scientific rule changes. The 600 s CPU ceiling, 64 MiB RSS, Code9/Fly1,
B=NOT_MATCHED, generator/isolation/measurement/inference/one-pass rules and
fresh V2 custody are unchanged.

D171 creates no V2 implementation or locked custody.

Exact next: fresh D172 independent semantics+pin review before V2 activation.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_PIN_CORRECTION_D171.md`
- `experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/protocol-v2.json`
- `experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/checkpoint.json`
- `journal/2026-10-15-d171-v2-pin-correction.md`.


## D-172 — Independently ACCEPT LAB-002 Protocol V2 freeze (2026-10-15)

D172 independently reviewed corrected V2 freeze commit `a3833ec`.

The review proves D169↔D171 scientific semantics are identical, all 8
historical Git-clean pins verify, owner authority is valid, the V2 CPU ceiling
is 600 s, RSS remains 64 MiB, frozen Code9/Fly1/B=NOT_MATCHED is preserved,
there is no scientific source/data drift, and no V2 locked custody existed
before activation.

**Decision:** ACCEPT and activate
`LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2`.

Historical V1/D166/D167 remains immutable. D164 cannot be reused.

D172 creates no V2 implementation or locked custody.

Exact next: versioned V2 execution-adapter implementation/conformance before
fresh V2 commitments or locked batches.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_REVIEW_D172.md`
- `experiments/LAB-002-social-news-radar/manifests/d172-independent-v2-freeze-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d172-independent-v2-freeze-review/independent-protocol-review.json`
- `journal/2026-10-15-d172-independent-v2-freeze-review.md`.


## D-174 — Independently ACCEPT LAB-002 Protocol V2 implementation (2026-10-15)

D174 independently reviewed final committed D173 checkpoint `0246498`.

It confirms V2-only source scope, unchanged frozen V1 source, CPU validity gate
scope `0.100 -> 600.0 -> 0.100`, unchanged 64 MiB RSS and inherited frozen
Code9/Fly1 mechanics.

Without importing the V2 adapter, D174 independently recomputed the full DEV
triplet digest from raw contestant tape bytes plus frozen D150/D155 action
hashes. Digest matches D173 exactly:
`4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`.

Review verdict: PASS, errors=[].

No V2 custody artifact existed at review time.

**Decision:** ACCEPT V2 IMPLEMENTATION.

Fresh V2 evaluator secrets/commitments may now be created outside Git/shared
workspace. Only commitments and an exact frozen one-pass plan may be published,
and that commitment-only checkpoint must be pushed before V2 locked generation.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_V2_IMPLEMENTATION_REVIEW_D174.md`
- `experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/checkpoint.json`
- `journal/2026-10-15-d174-independent-v2-implementation-review.md`.


## D-175 — Freeze fresh Protocol V2 commitments and one-pass plan (2026-10-15)

D175 follows D174 implementation acceptance.

Fresh V2 evaluator-only seed/salt material was generated outside Git/shared
workspace and only commitments are published. Second-pass verification matches
both commitments.

The exact V2 plan freezes:
- fresh LAB002-V2-LOCKED-A/B identities and V2 domains;
- frozen Code9/Fly1; B=NOT_MATCHED;
- 448 episodes/batch;
- one-pass-only/manual-rerun-prohibited;
- 600 s child process-CPU validity ceiling;
- 64 MiB RSS;
- unchanged measurement/timer qualification/inference rules;
- generation seals before execution;
- run-output and analysis-input seals before reveal;
- no S80 inference in S70.

`verify_plan()` PASS.

Historical V1 remains immutable and is not reused/revealed.

**Decision:** freeze D175 commitments and plan. No V2 locked generation is
authorized until D175 is committed/pushed.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_COMMITMENT_FREEZE_D175.md`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/commitments.json`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/checkpoint.json`.


## D-176 — Block V2 generation on inherited V1 manifest label (2026-10-15)

Before any D175 V2 locked generation, audit found that the V2 adapter reuses
historical V1 materialization whose contestant/evaluator manifests hard-code
Protocol V1 while the V2 public seal would report Protocol V2.

No V2 batch or controller outcome exists.

**Decision:** BLOCK the D175 plan before generation.

D175 commitments remain valid because no data/outcome exists and the correction
does not change commitment/PRNG derivation. Secrets remain external and
unrevealed.

Required recovery: V2-local manifest-label correction + tests + independent
review + replacement plan before generation. D175 pinned plan must not execute.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_PREGEN_BLOCKER_D176.md`
- `experiments/LAB-002-social-news-radar/manifests/d176-v2-pregeneration-blocker/checkpoint.json`
- `journal/2026-10-15-d176-v2-pregeneration-blocker.md`.


## D-177 — Validate V2 manifest-label correction (2026-10-15)

D177 corrects D176 with a metadata-only V2-local change at `c4a241b`.

After inherited V1 materialization, V2 copies the contestant/evaluator
manifests and changes only both `protocol_id` fields to Protocol V2.

Clean evidence:
- V2 tests 6/6 PASS;
- 448-episode dummy visible/truth bytes identical before/after relabel;
- deterministic 448/448 regeneration;
- quality unchanged;
- DEV AppContainer Code9/Fly1 action hashes unchanged;
- CPU scope 0.1/600/0.1 restored correctly.

No V2 locked data exists. D175 commitments remain valid/unrevealed, but D175
plan cannot execute because it pins the pre-correction implementation commit.

**Decision:** accept D177 as a correction candidate pending fresh independent
D178 review. No replacement plan or locked generation before that review.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_MANIFEST_CORRECTION_D177.md`
- `experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/checkpoint.json`
- `journal/2026-10-15-d177-v2-manifest-label-correction.md`.


## D-178 — Independently ACCEPT D177 V2 manifest correction (2026-10-15)

D178 independently reviews committed D177 `3ac3dd5` without trusting the D177
relabel helper as its own proof.

It regenerates the full dummy material from frozen S20 + historical
materialization, manually applies the expected V2 label rule and reproduces
D177 hashes. Source scope is only V2 adapter/test; frozen Code9/Fly1 action
hashes and 0.1/600/0.1 CPU scoping remain unchanged.

Verdict: **PASS_ACCEPT_D177_CORRECTION**, errors=[].

D175 commitments remain valid/unrevealed and no V2 batch exists. D175 plan stays
blocked because it pins old source.

**Decision:** authorize a replacement one-pass V2 plan referencing `c4a241b`
and retaining the D175 commitments/rules. No generation before that plan is
committed/pushed.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_MANIFEST_CORRECTION_REVIEW_D178.md`
- `experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/checkpoint.json`
- `journal/2026-10-15-d178-independent-v2-manifest-correction-review.md`.


## D-179 — Freeze corrected replacement V2 one-pass plan (2026-10-15)

D179 replaces blocked D175 after D178 accepts correction `c4a241b`.

The replacement is derived directly from D175. Scientific/execution/custody/
sealing sections are identical; only implementation/provenance pins change.
D175 commitments remain unchanged and secret.

Pinned CPython 3.14.4 `verify_plan()` PASS.
Plan SHA:
`cfdc4ea99c545c8c8fc537e1604e0dbb45e1f4c7566e23915e68ec50ed707df0`.

**Decision:** freeze D179. No V2 generation until D179 is committed/pushed.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_REPLACEMENT_PLAN_D179.md`
- `experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/checkpoint.json`
- `journal/2026-10-15-d179-v2-replacement-plan.md`.


## D-180 — Seal fresh Protocol V2 locked A/B generation (2026-10-15)

D180 follows committed/pushed D179 and generates the two fresh V2 locked batches
exactly once from retained D175 evaluator commitments/secrets.

Independent verification confirms both commitments, V2/V2 manifest labels,
visible/truth/manifest hashes, quality gates, distinct A/B bytes and no secret
or PRNG-master emission.

**Decision:** accept and seal D180 generation evidence.

No controller execution or S80 analysis has occurred. Secrets remain unrevealed.

No frozen Code9/Fly1 execution may begin until D180 is committed/pushed.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_LOCKED_GENERATION_D180.md`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/generation-verification.json`
- `journal/2026-10-15-d180-v2-locked-generation.md`.


## D-181 — Seal Protocol V2 locked A/B execution outputs (2026-10-15)

Frozen Code9/Fly1 executed exactly once on each D180 V2 locked batch under D179.

Run-output SHA-256:
- A: e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b
- B: a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f

Analysis-input manifest SHA-256:
de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2

Independent verifier PASS/errors=[] over all contestant-visible tape hashes,
action traces, lane/input parity, AppContainer/one-core execution, 600s CPU /
64 MiB RSS gates, public run seals and analysis-input sealing. No evaluator
truth or locked quality metric is used.

A preserved B CLI import failure occurred before controller startup and does not
count as a scientific execution. The subsequent B controller run is the only
scientific B attempt.

Secrets remain unrevealed; S80 remains CLOSED.

**Decision:** accept D181 as sealed S70 V2 execution evidence pending fresh
independent D182 review before reveal.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_LOCKED_EXECUTION_D181.md`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/checkpoint.json`
- `journal/2026-10-15-d181-v2-locked-execution.md`.


## D-182 — Independently ACCEPT D181 sealed V2 execution (2026-10-15)

D182 reviews exact committed D181 checkpoint `21c21de` from a fresh clean
worktree without rerunning controllers or reading evaluator truth.

Both the committed D181 verifier and an independently authored reviewer pass with
zero errors. They reproduce A/B raw output hashes, all contestant-visible
tape/action/resource evidence, lane/input parity, AppContainer/one-core hard gates,
run-seal summaries and analysis-input SHA
`de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2`.

D182 also accepts the B pre-controller import event as non-scientific. No
scientific B rerun occurred.

No locked quality metric is computed and no secret-reveal artifact exists yet.

**Decision:** ACCEPT D181 SEALED EXECUTION.

After D182 commit/push, Protocol V2 seed/salt reveal and deterministic locked-batch
regeneration are authorized. S80 remains CLOSED until a later explicit lifecycle
transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_EXECUTION_REVIEW_D182.md`
- `experiments/LAB-002-social-news-radar/manifests/d182-independent-v2-execution-review/checkpoint.json`
- `journal/2026-10-15-d182-independent-v2-execution-review.md`.


## D-183 — Publish V2 post-seal reveal and verify deterministic regeneration (2026-10-15)

D183 follows committed D182 reveal authority.

**Decision:** publish the retained V2 seed/salt material only after all frozen
generation/run/analysis-input seals were committed and independently accepted.

The reveal recomputes both frozen commitments and PRNG masters. Full deterministic
regeneration reproduces the D180 A/B visible and truth SHA-256 values exactly.
Verification verdict: PASS_REVEAL_AND_REGENERATION, errors=[].

No controller rerun, locked quality metric, continuation inference or winner
analysis is performed. Historical V1 secrets remain unrevealed.

State remains S70 / RUNNING and S80 remains CLOSED.

Exact next: commit/push D183, then perform fresh independent D184 review before
any S80 transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_SECRET_REVEAL_D183.md`
- `experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal.json`
- `experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal-verification.json`
- `journal/2026-10-15-d183-v2-secret-reveal.md`.


## D-184 — Independently ACCEPT Protocol V2 S70 exit gate (2026-10-15)

D184 independently reviewed exact committed D183 checkpoint `fe55385` without
using the D183 verifier or V2 adapter as its own proof.

Using stdlib plus frozen S20 generation only, it recomputed both commitments and
PRNG masters and regenerated both 448-episode locked batches. Visible/truth
hashes exactly reproduce the pre-sealed D180 hashes; A/B seeds, salts and masters
are distinct. Review errors=[].

No controller rerun or locked quality/S80 inference metric was computed.
D182->D183 has no scientific source/data diff and historical V1 evidence remains
immutable.

**Decision:** ACCEPT S70 EXIT GATE SATISFIED.

This is review-only. LAB-002 remains **S70 / RUNNING** and S80 remains CLOSED.
The exact next action is an explicit owner decision on whether to accept D184
and authorize **S70 -> S80 / ANALYZING**.

Evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_REVEAL_REVIEW_D184.md`
- `experiments/LAB-002-social-news-radar/manifests/d184-independent-v2-reveal-review/checkpoint.json`
- `journal/2026-10-15-d184-independent-v2-reveal-review.md`.

## D-185 — Owner accepts D184 and opens LAB-002 S80 ANALYZING (2026-10-15)

D184 independently accepted the Protocol V2 S70 exit gate and reserved locked
inference for a separate owner decision. The owner now replied
`โอเคงั้นต่อ s80 เลย`.

**Decision:** accept D184 and transition LAB-002
**S70 / RUNNING -> S80 / ANALYZING**.

D185 is transition-only. It performs no controller rerun, batch regeneration,
Code/Fly change, locked quality metric, bootstrap, continuation, dominance or
winner analysis.

After D185 is committed/pushed, S80 may analyze only the sealed Protocol V2
evidence pinned by D181/D183/D184. Frozen condition A remains Code9/Fly1 and
condition B remains NOT_MATCHED. The V1 section 5 inference contract retained by
V2, including the fixed 10,000-draw addressed bootstrap, nearest-rank intervals,
family guard and continuation rules, remains binding. V2 resource validity uses
the 600-second child CPU hard ceiling and 64 MiB RSS hard ceiling; unqualified CPU
timing prohibits a CPU-speed advantage claim but is not by itself invalid.

No rerun/regeneration, retuning/reselection/rematching, B promotion, post-hoc
metric/threshold change or S90 decision is authorized here.

Evidence:
- `experiments/LAB-002-social-news-radar/manifests/d185-owner-accept-d184-open-s80/checkpoint.json`
- `journal/2026-10-15-d185-owner-accept-d184-open-s80.md`.


## D-186 \u2014 Protocol V2 S80 locked analysis: INCONCLUSIVE (2026-10-15)

D186 executes the predeclared S80 inference only after D185 opened S80. It uses
the exact D180 visible/truth bytes and D181 action/resource outputs whose hashes
were previously sealed and independently accepted. No controller rerun, batch
regeneration, retuning, reselection or rematching occurs.

Locked recall:
- A: Code 59/112, Fly 43/112, Fly-Code = -1/7.
- B: Code 54/112, Fly 38/112, Fly-Code = -1/7.
- pooled: Code 113/224, Fly 81/224, Fly-Code = -1/7.

Pooled route:
- Code = 1248/229376;
- Fly = 618/229376;
- Fly relative route reduction = 105/208 = 50.4808%.

The frozen 10,000-draw bootstrap returns 95% CI [-1/7,-1/7]. F4 is the only
nonzero paired family difference: Code 32/32, Fly 0/32, difference -1.0, pooled
exact McNemar p=1/2147483648. F4 fails the family guard.

Condition A fails. Condition B remains NOT_MATCHED. CODE_DOMINATES is false
because Code route is higher than Fly on A and B is not matched. Therefore the
predeclared valid continuation disposition is **INCONCLUSIVE**.

All V2 hard resource gates pass. Comparative CPU remains UNQUALIFIED and no speed
advantage claim is made.

D186 analysis SHA:
`050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c`.
Deterministic repeat is byte-identical; D124 contract tests pass 22/22.

D186 is not S90. Independent review of the exact committed analysis is required
before any S90 transition.

Evidence:
- `experiments/LAB-002-social-news-radar/S80_V2_LOCKED_ANALYSIS_D186.md`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/tests.json`
- `journal/2026-10-15-d186-s80-v2-analysis.md`.


## D-187 — Independent D186 S80 review BLOCKED on analysis EOL pin (2026-10-15)

D187 independently reviews exact committed D186 d96938c from a fresh detached
Git-clean worktree without importing the D186 analyzer. A separately authored
stdlib scorer/bootstrap reproduces all scientific results with
scientific_errors=[], including pooled Fly-Code recall -1/7, CI [-1/7,-1/7],
F4 guard failure and continuation disposition INCONCLUSIVE.

The review blocks only on byte-level artifact reproducibility. D186 recorded
analysis SHA 050c9d...5079c; that matches the committed Git blob and canonical
LF JSON, while a fresh Windows checkout uses CRLF and hashes to
65152c...b64e5.

**Decision:** BLOCK S80 exit on the D186 analysis worktree EOL pin. Preserve the
D186 scientific result unchanged. Authorize only a narrow versioned EOL/pin
correction followed by fresh independent review. S90 remains closed.

Evidence:
- experiments/LAB-002-social-news-radar/S80_REVIEW_D187.md
- experiments/LAB-002-social-news-radar/manifests/d187-independent-s80-analysis-review/independent-review.json
- experiments/LAB-002-social-news-radar/manifests/d187-independent-s80-analysis-review/checkpoint.json
- journal/2026-10-15-d187-independent-s80-analysis-review.md.


## D-188 — Correct D186 S80 analysis checkout-EOL pin only (2026-10-15)

D188 addresses only D187's byte-reproducibility blocker. It adds an exact
.gitattributes rule forcing the D186 analysis JSON to checkout as LF bytes.

The analysis content and SHA remain 050c9d...5079c. No scientific source,
sealed input, scoring result, bootstrap result, family result or continuation
disposition changes.

**Decision:** accept the narrow EOL-pin correction candidate. S80 remains active
and S90 remains closed pending a fresh independent review of the exact committed
D188 checkpoint.


## D-189 — Independently ACCEPT corrected Protocol V2 S80 analysis (2026-10-15)

D189 reviews exact D188 commit 200d4a5f98e0cc55a0ee34fff1aa9dc19bcdb061
from a fresh detached Git-clean worktree.

The D187 EOL blocker is closed: D186 analysis worktree, Git-blob and canonical
JSON SHA all equal 050c9d...5079c under the D188 text eol=lf rule.

A stdlib-only reviewer that does not import D186 independently recomputes all
locked metrics and inference with scientific_errors=[] and errors=[]:
- pooled Code recall 113/224;
- pooled Fly recall 81/224;
- Fly-Code = -1/7;
- 95% CI = [-1/7,-1/7];
- F4 guard failure;
- A=false;
- B=NOT_MATCHED;
- CODE_DOMINATES=false;
- continuation disposition=INCONCLUSIVE.

**Decision:** ACCEPT S80 EXIT EVIDENCE SATISFIED.

D189 does not open S90 automatically. Owner must separately authorize
S80 -> S90 / DECISION. No new inference, rerun, regeneration, retuning or
rematching is authorized.

Evidence:
- experiments/LAB-002-social-news-radar/S80_REVIEW_D189.md
- experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/independent-review.json
- experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/checkpoint.json
- journal/2026-10-15-d189-independent-s80-correction-review.md.


## D-190 — Owner accepts D189 and opens LAB-002 S90 DECISION (2026-10-16)

D189 independently accepted the corrected S80 analysis and S80 exit evidence.
The owner replied เอาสิ in direct response to the proposed direction of keeping
Fly's low ROUTE workload while developing a new emergency/sudden-change path.

**Decision:** accept D189 and transition LAB-002
**S80 / ANALYZING -> S90 / DECISION**.

D190 is transition-only. Protocol V2 results remain immutable; no retuning,
rematching, new benchmark, pilot or new-protocol implementation occurs here.

S90 may now choose ship/pilot, redesign as a new protocol, or stop. Any redesign
must return through S10 before implementation, and V2 locked outcomes cannot be
used as tuning data.

Evidence:
- experiments/LAB-002-social-news-radar/manifests/d190-owner-accept-d189-open-s90/checkpoint.json
- journal/2026-10-16-d190-owner-accept-d189-open-s90.md.


## D-191 — LAB-002 S90 selects REDESIGN_AS_NEW_PROTOCOL (2026-10-16)

Using only the frozen D189-accepted V2 evidence and D190 owner direction, S90
rejects a V2 pilot and rejects stopping Fly research.

**Decision: REDESIGN_AS_NEW_PROTOCOL.**

Rationale: Fly1 reduces pooled ROUTE by 50.4808% but loses 14.2857 percentage
points of recall, entirely concentrated in the F4 paired result. This is too
costly for a V2 pilot, but sufficiently localized and workload-efficient to
justify one bounded new hypothesis.

The new hypothesis is dual-path: preserve conservative low-ROUTE Fly behavior
and add a separately predeclared fast emergency/sudden-change mechanism with
fixed arbitration. Fresh DEV/locked evidence is required. V2 locked A/B is
forbidden for V3 tuning and the literal F4 evaluator rule may not be hardcoded
as the controller.

Exact V3 mechanics remain unfrozen. A separate S90 -> S10 lifecycle transition
is required before design implementation.

Evidence:
- experiments/LAB-002-social-news-radar/S90_DECISION_D191.md
- experiments/LAB-002-social-news-radar/manifests/d191-s90-redesign-decision/checkpoint.json
- journal/2026-10-16-d191-s90-redesign-decision.md.


## D-192 — Return LAB-002 S90 -> S10 for Protocol V3 redesign (2026-10-16)

D192 executes D191's REDESIGN_AS_NEW_PROTOCOL decision and returns LAB-002 to
**S10 / LAB_READY** with
**LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT / UNFROZEN**.

The bounded redesign hypothesis is a dual-path Fly-inspired radar:
- conservative low-ROUTE primary path;
- one small causal fast emergency/transient path based on positive surprise
  relative to internal baseline;
- fixed pre-locked arbitration;
- common ROUTE quota with no hidden extra capacity;
- predeclared cooldown/refractory behavior.

Historical V2 remains immutable. V2 locked A/B is forbidden for V3 tuning or
selection and the literal V2 F4 evaluator rule may not be hardcoded.

D192 is design-only. No V3 implementation, grid freeze or benchmark begins here.

Evidence:
- experiments/LAB-002-social-news-radar/S10_V3_REDIRECTION_D192.md
- experiments/LAB-002-social-news-radar/manifests/d192-v3-s10-redesign-open/checkpoint.json
- journal/2026-10-16-d192-v3-s10-redesign-open.md.
