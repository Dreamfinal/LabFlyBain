---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T08:59:05+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

Test whether the now-frozen D-016 development-only GDELT qualification and `surface_required_v1` topicality contract can scale beyond the current ten-issuer pilot to a defensible issuer pool large enough for LAB-001. The pilot qualification path is validated, but only GOOG/DIS/BA/WMT pass among the existing top-10 FNSPID-derived candidates, so GDELT remains unpinned. The next work must construct a broader development-only candidate pool and freeze a scalable issuer identity/alias policy before inspecting its GDELT coverage. Preserve protocol v1.0 for audit and do **not** continue benchmark construction from it.

## Completed

- Lab infrastructure, cross-session state machine, handoff rules, decision log, journal, and roadmap are established.
- LAB-001 v1.0 was locked at S20 with FNSPID + SEC EDGAR, deterministic issuer selection, chronological splits, 5-minute causal stream, 12-feature schema, competitors, metrics, leakage rules, and continuation/kill thresholds.
- The pinned FNSPID artifact was downloaded to ignored local storage and SHA-256 verified against the frozen value.
- Full-window FNSPID normalization scanned 15,549,299 source rows and retained 3,081,255 rows in the warmup-through-holdout window.
- Reusable acquisition/normalization, SEC, event, universe, feature-stream, split, manifest, and audit scaffolding was implemented.
- The integrity suite passes 34 tests after the S10 GDELT density/audit expansion.
- FNSPID data-quality audit found the frozen v1.0 source cannot support the required 5-minute causal stream across the frozen splits: 2021 and 2022 are midnight-only, most other retained rows are also midnight-stamped, and publisher is blank for all retained 2021-2023 rows.
- Decision D-012 triggered the protocol redesign rule before any benchmark, training, tuning, or holdout performance inspection; state returned from S20 to S10.
- First S10 source probe rejected Yahoo/CommonCrawl as the primary replacement candidate because structured source identity collapses to finance.yahoo.com and the source license is NonCommercial.
- A deterministic GDELT follow-up sampled 24 GKG batches / 46,057 rows across representative 2018, 2021, and 2023 days. `V2SOURCECOMMONNAME` was nonblank for 100% of rows and `V2Organizations` for 73.87%.
- `PAGE_PRECISEPUBTIMESTAMP` was present for only 52.74% of sampled GKG rows and contained material causal/staleness anomalies; corrected GEMG publication-time metadata was also incomplete, and GAL mixes exact-publication and seen-time semantics without a per-record provenance flag.
- Decision D-013 records that five-minute publication-time semantics are unsupported as the primary GDELT clock; 15-minute GDELT observation time is the viable candidate causal clock. GDELT is **not** pinned by that decision.
- Deterministic organization→issuer probing used the top 10 FNSPID development-period tickers. Conservative exact aliases produced 1,260 mapped articles, but the observable title/URL→organization miss proxy was 19.29% overall and strongly issuer-dependent; semantic false-association precision is not yet established.
- Machine-readable GDELT instrumentation evidence is committed in `experiments/LAB-001-market-loom/manifests/gdelt-instrumentation-probe.json`.
- The issuer-association follow-up expanded the representative-day cache to 44 GKG files / 98,701 rows and froze a strict candidate contract: exact normalized organization aliases plus alias-specific safe PAGE_TITLE/URL-path fallback, with ambiguous `T Inc`, unbounded subsidiaries, and former names excluded.
- Under the strict broad probe, AT&T had 13 direct surface rows but zero exact frozen organization hits; Micron had 39 exact organization-associated rows and no strict surface-only miss after excluding `Micron Ventures` from parent fallback.
- A 32-row SHA-256-selected manual diagnostic found 9/9 org+surface rows direct and 12/12 strict surface-only rows direct or valid incidental; among 11 org-only rows, 3 were valid incidental, 2 probable page-contamination cases, and 6 unresolved. This is a small stratified diagnostic, not a production precision estimate.
- A 15-minute contiguous-window density probe showed strong multi-source signal for several issuer-periods (notably GOOG/DIS/BA/WMT) but material issuer/time sparsity and drift, including a zero-row GILD 2023 window and very sparse AT&T/Micron windows in earlier periods.
- Decision D-014 freezes the candidate association interpretation as `issuer mention candidate, not primary topic` and keeps the GDELT source pin deferred.
- New machine-readable evidence is committed in `experiments/LAB-001-market-loom/manifests/gdelt-issuer-association-probe.json` and `gdelt-issuer-association-manual-audit.json`; raw/sample GKG archives remain ignored.
- A reproducible stdlib GDELT S10 probe utility and five guard/sampling tests were added in `src/labflybain/gdelt_probe.py` and `tests/test_gdelt_probe.py`. A large-field CSV parser limit discovered during the first expanded run was fixed before evidence generation.
- Expanded temporal sampling requested 96 15-minute bins across eight one-hour UTC windows per representative day; 92 bins were available and four 2018 archives were explicitly recorded as missing.
- Across the resulting 24 sampled one-hour windows, GOOG/DIS/BA/WMT had zero zero-windows, while T had 16/24, MU 18/24, GILD 12/24, and BABA/FDX 6/24. The original afternoon window is therefore not the sole explanation for cross-issuer sparsity.
- A second deterministic org-only audit added 13 rows. Combined with the prior org-only audit, 24 reviewed rows contain 2 direct mentions, 8 valid incidental mentions, 2 probable page-contamination cases, and 12 unresolved cases; this remains a small stratified diagnostic, not a production precision estimate.
- Decision D-015 rejects the unchanged GDELT + current-issuer-set + D-014-contract direct pin (Option A). Continued GDELT work must explicitly evaluate/freeze a development-only issuer-universe qualification path and an association/topicality inclusion layer or equivalent contract before pinning.
- Machine-readable expansion evidence is in `experiments/LAB-001-market-loom/manifests/gdelt-temporal-density-expansion.json` and `gdelt-org-only-audit-expansion.json`.
- The full unittest suite passes 34 tests after this work block.

- Decision D-016 freezes the continued-S10 development qualification design: twelve deterministic second-Tuesday days across 2018-2020, eight observation samples per day, the `surface_required_v1` inclusion gate, and fixed recurring multi-source coverage thresholds. Later-period evidence cannot change selection or thresholds.
- A new deterministic topicality validation summary combines 45 previously reviewed rows: 21 surface-confirmed rows have zero contamination/unresolved labels, while 24 org-only rows contain 2 probable page-contamination and 12 unresolved cases. Org-only rows are therefore excluded from the primary candidate stream under D-016.
- Development qualification requested 96 bins and found 91 available. Under the frozen rule, only GOOG, DIS, BA, and WMT qualify from the current ten-issuer pilot.
- Later drift validation used all 64 requested 2021/2023 bins and did not reselect issuers. GOOG/DIS remain dense, WMT remains usable with drift, and BA remains active/multi-source but shows a large 2023 volume/source decline.
- Machine-readable D-016 evidence is in `gdelt-topicality-validation.json`, `gdelt-development-qualification.json`, and `gdelt-qualification-drift-validation.json`; the full unittest suite now passes 39 tests.

## Current constraints / risks

- D-016 validates a qualification architecture, not a final universe. The current candidate pool has only 10 issuers and 4 qualify; this is insufficient evidence that the intended 100-issuer LAB-001 universe is feasible under GDELT.
- The frozen D-016 gates must not be relaxed after inspecting 2021-2023 drift. If a broader pool cannot supply the required universe size, the source/universe design must be explicitly redesigned in S10.
- `surface_required_v1` deliberately excludes org-only rows. This is a conservative instrumentation contract supported by the current audit, not a claim about production association recall or primary-topic precision.
- A scalable legal-name/major-brand alias registry for a broader issuer pool is not yet frozen. Ambiguous/common names, subsidiaries, and former names must remain fail-closed unless explicit mappings/effective intervals are frozen.

- LAB-001 v1.0 is preserved for audit but is invalid for benchmark execution.
- Do not continue the v1.0 SEC/universe/feature benchmark or transition to S20/S30 from the old protocol.
- GDELT is still a candidate, not a pinned replacement source. D-015 explicitly rejects the unchanged current-universe/current-contract direct-pin path.
- A 15-minute observation cadence is a material protocol change; the v1.0 5/15/60-minute feature windows and names may not be silently reused.
- D-014 explicitly defines GKG-derived associations as issuer-mention candidates, not primary-issuer/topic labels. Org-only associations still require broader topicality/page-contamination validation.
- Alias-specific safe surface fallback is part of the S10 candidate association contract because AT&T organization extraction misses direct evidence, but ambiguous lexical forms and subsidiaries must remain guarded.
- The expanded density result covers 24 distributed one-hour windows but still only one representative calendar day per sampled year. It rules out the original afternoon-window-only explanation but does not freeze a final universe or split design.
- Four requested 2018 GKG bins (`20180102090000`, `20180102120000`, `20180102124500`, `20180102151500`) were unavailable and are recorded as missing rather than imputed.
- GEMG begins in July 2018 and GAL backfiles begin in 2020, so relying on either as a mandatory layer would also affect the original chronological coverage.
- Any dataset, split, feature, cadence, source-definition, or issuer-association change is material and requires a new protocol version before returning to S20.
- Automated SEC acquisition remains paused. If SEC remains in the redesign, the harness requires a real declared `SEC_USER_AGENT` contact email and must not invent one.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No performance, latency, quality, or cost claim exists.

## Exact next action

Continue S10 source viability validation under D-013/D-014/D-015/D-016:

1. build a broader **development-only** issuer candidate pool large enough to test whether the intended 100-issuer LAB-001 universe is feasible under GDELT; do not use 2021-2023 GDELT density, model performance, or future market outcomes for candidate selection;
2. freeze a scalable issuer identity/alias registry policy for that broader pool before GDELT coverage inspection, preserving the existing ambiguous-name, subsidiary, former-name, and safe-surface guards;
3. apply the already-frozen `surface_required_v1` topicality contract and D-016 development qualification gates without relaxing them after later-period inspection;
4. if at least the required universe size can be defensibly qualified, use later periods only for drift validation and then prepare the GDELT source-pin proposal with cadence, split, feature-window, missing-bin, source-identity, SEC, and target implications;
5. if the intended universe cannot be supported, remain in S10 and explicitly redesign source/universe scope rather than lowering gates post hoc;
6. draft protocol v1.1 only after source, clock, association, universe, split, feature, target, and missing-data semantics are frozen;
7. re-lock to S20 only after the redesigned instrumentation contract is empirically validated and frozen.

## Read next

- `journal/2026-10-01-s10-gdelt-development-qualification-topicality.md`
- `experiments/LAB-001-market-loom/gdelt_qualification_config.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-topicality-validation.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-development-qualification.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-qualification-drift-validation.json`
- `DECISIONS.md` (especially D-012 through D-016)
- `journal/2026-10-01-s10-gdelt-temporal-density-audit-expansion.md`
- `experiments/LAB-001-market-loom/manifests/gdelt-temporal-density-expansion.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-org-only-audit-expansion.json`
- `experiments/LAB-001-market-loom/PROTOCOL.md` (v1.0, audit reference only)
- `ROADMAP.md`
- `STATE_MACHINE.md`
