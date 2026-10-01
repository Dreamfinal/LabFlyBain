---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T07:28:25+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

Finish the LAB-001 replacement-news instrumentation decision before pinning a source. GDELT remains the strongest surviving candidate. D-013 fixes the candidate causal clock at 15-minute GDELT observation time, and D-014 now fixes the candidate association semantic as an issuer-mention candidate rather than a primary-topic label. The remaining S10 work is to broaden temporal density/audit evidence enough to decide whether to add a dedicated association/topicality layer or revise the issuer universe before a source pin. Preserve protocol v1.0 for audit and do **not** continue benchmark construction from it.

## Completed

- Lab infrastructure, cross-session state machine, handoff rules, decision log, journal, and roadmap are established.
- LAB-001 v1.0 was locked at S20 with FNSPID + SEC EDGAR, deterministic issuer selection, chronological splits, 5-minute causal stream, 12-feature schema, competitors, metrics, leakage rules, and continuation/kill thresholds.
- The pinned FNSPID artifact was downloaded to ignored local storage and SHA-256 verified against the frozen value.
- Full-window FNSPID normalization scanned 15,549,299 source rows and retained 3,081,255 rows in the warmup-through-holdout window.
- Reusable acquisition/normalization, SEC, event, universe, feature-stream, split, manifest, and audit scaffolding was implemented.
- The integrity suite currently passes 29 tests.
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

## Current constraints / risks

- LAB-001 v1.0 is preserved for audit but is invalid for benchmark execution.
- Do not continue the v1.0 SEC/universe/feature benchmark or transition to S20/S30 from the old protocol.
- GDELT is still a candidate, not a pinned replacement source.
- A 15-minute observation cadence is a material protocol change; the v1.0 5/15/60-minute feature windows and names may not be silently reused.
- D-014 explicitly defines GKG-derived associations as issuer-mention candidates, not primary-issuer/topic labels. Org-only associations still require broader topicality/page-contamination validation.
- Alias-specific safe surface fallback is part of the S10 candidate association contract because AT&T organization extraction misses direct evidence, but ambiguous lexical forms and subsidiaries must remain guarded.
- The current density result is based on one two-hour window per representative day; it demonstrates feasibility and drift, not a frozen final universe or split design.
- GKG `20180102151500` was unavailable (HTTP 404) and is recorded as missing rather than imputed.
- GEMG begins in July 2018 and GAL backfiles begin in 2020, so relying on either as a mandatory layer would also affect the original chronological coverage.
- Any dataset, split, feature, cadence, source-definition, or issuer-association change is material and requires a new protocol version before returning to S20.
- Automated SEC acquisition remains paused. If SEC remains in the redesign, the harness requires a real declared `SEC_USER_AGENT` contact email and must not invent one.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No performance, latency, quality, or cost claim exists.

## Exact next action

Continue S10 source viability validation using the now-frozen candidate association semantics:

1. expand contiguous 15-minute issuer-density sampling beyond the single 15:00-16:45 UTC window on each representative day while keeping the D-014 alias/entity rules unchanged;
2. enlarge the deterministic org-only manual audit, focusing on page/template contamination and low-signal issuers rather than tuning aliases to individual articles;
3. decide whether LAB-001 needs a dedicated association/topicality layer or a revised issuer universe under GDELT;
4. if the expanded evidence is defensible, prepare the GDELT source-pin proposal together with universe/split/cadence/feature implications; otherwise record the failure and probe the next association/source layer;
5. draft protocol v1.1 only after source, clock, association, universe, and split semantics are frozen;
6. re-lock to S20 only after the redesigned instrumentation contract is empirically validated and frozen.

## Read next

- `journal/2026-10-01-s10-gdelt-issuer-association-followup.md`
- `experiments/LAB-001-market-loom/manifests/gdelt-issuer-association-probe.json`
- `experiments/LAB-001-market-loom/manifests/gdelt-issuer-association-manual-audit.json`
- `journal/2026-10-01-s10-gdelt-instrumentation-probe.md`
- `experiments/LAB-001-market-loom/manifests/gdelt-instrumentation-probe.json`
- `journal/2026-10-01-s10-data-source-probe.md`
- `journal/2026-10-01-s20-fnspid-validation-redesign-trigger.md`
- `DECISIONS.md` (especially D-012, D-013, and D-014)
- `experiments/LAB-001-market-loom/PROTOCOL.md` (v1.0, audit reference only)
- `ROADMAP.md`
- `STATE_MACHINE.md`
