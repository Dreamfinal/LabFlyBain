---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: redesign_required
last_updated: 2026-10-01T02:57:10+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

Redesign the LAB-001 news-data/provenance plan after the locked v1.0 FNSPID source failed the required intraday timestamp/source-identity instrumentation check. Preserve v1.0 for audit, but do **not** continue benchmark construction from it.

## Completed

- Lab infrastructure, cross-session state machine, handoff rules, decision log, journal, and roadmap are established.
- LAB-001 v1.0 was locked at S20 with FNSPID + SEC EDGAR, deterministic issuer selection, chronological splits, 5-minute causal stream, 12-feature schema, competitors, metrics, leakage rules, and continuation/kill thresholds.
- The pinned FNSPID artifact was downloaded to ignored local storage and SHA-256 verified against the frozen value.
- Full-window FNSPID normalization scanned 15,549,299 source rows and retained 3,081,255 rows in the warmup-through-holdout window.
- Reusable acquisition/normalization, SEC, event, universe, feature-stream, split, manifest, and audit scaffolding was implemented.
- The integrity suite currently passes 29 tests.
- Data-quality audit found the frozen v1.0 source cannot support the required 5-minute causal stream across the frozen splits: 2021 and 2022 are midnight-only, most other retained rows are also midnight-stamped, and publisher is blank for all retained 2021-2023 rows.
- Decision D-012 triggered the protocol redesign rule before any benchmark, training, tuning, or holdout performance inspection.
- State returned from S20 — EXPERIMENT_LOCKED to S10 — LAB_READY.
- First S10 replacement-source probe completed: Yahoo/CommonCrawl preserves intraday publication times but collapses structured source identity to finance.yahoo.com and is CC BY-NC-SA; GDELT GKG samples preserve hundreds of independent sources per 15-minute batch and organization metadata, but use GDELT observation time at 15-minute cadence rather than article publication time.

## Current constraints / risks

- LAB-001 v1.0 is preserved for audit but is invalid for benchmark execution.
- Do not continue the v1.0 SEC/universe/feature benchmark or transition to S30.
- A replacement source or defensible source subset must empirically demonstrate real intraday publication timestamps and usable source/publisher identity across all proposed chronological periods before it is pinned.
- Any dataset, split, feature, cadence, or source-definition change is material and requires a new protocol version before returning to S20.
- Automated SEC acquisition remains paused. If SEC remains in the redesign, the harness requires a real declared `SEC_USER_AGENT` contact email and must not invent one.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No performance, latency, quality, or cost claim exists.

## Exact next action

Continue the S10 data-instrumentation redesign:

1. probe GDELT organization→issuer mapping quality on a deterministic small issuer set;
2. probe GDELT GEMG/GAL metadata availability and publication-time completeness across representative years;
3. decide empirically whether a 5-minute cadence is supportable or whether LAB-001 must move to an explicitly frozen 15-minute observation cadence;
4. only after those probes, choose/pin the replacement source and draft a new protocol version;
5. re-lock to S20 only after replacement instrumentation is empirically validated.

## Read next

- `journal/2026-10-01-s10-data-source-probe.md`
- `journal/2026-10-01-s20-fnspid-validation-redesign-trigger.md`
- `DECISIONS.md` (especially D-011 and D-012)
- `experiments/LAB-001-market-loom/PROTOCOL.md` (v1.0, audit reference only)
- `experiments/LAB-001-market-loom/manifests/fnspid-data-quality.json`
- `ROADMAP.md`
- `STATE_MACHINE.md`
