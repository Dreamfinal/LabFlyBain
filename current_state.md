---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S20
state: EXPERIMENT_LOCKED
status: ready_for_acquisition
last_updated: 2026-10-01T01:35:20+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective now

Build the reproducible LAB-001 acquisition/normalization harness exactly to the locked protocol. Do **not** run or report benchmark results yet.

## Completed

- Lab infrastructure, cross-session state machine, handoff rules, decision log, journal, and roadmap are established.
- LAB-001 is scoped to structured temporal emerging-event / looming detection for investment news.
- `experiments/LAB-001-market-loom/PROTOCOL.md` v1.0 is locked.
- Primary news stream selected and pinned: FNSPID `Stock_news/nasdaq_exteral_data.csv`, Hugging Face commit `fcd1056`, published SHA-256 `1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da`.
- Ground truth selected: qualifying SEC EDGAR Form 8-K events anchored to `ACCEPTANCE-DATETIME`.
- Deterministic 100-issuer selection rule and chronological splits are frozen: 2018-2020 development, 2021 tuning, 2022-2023 holdout.
- Frozen causal detector input: 5-minute stream with 12 structured features; no company identity, article body, price/return, or future data.
- Competitors frozen: Code-CUSUM, Code-HGB/Code-Strong, GPT-5.6 Luna, connectome-constrained LPLC2→GF Fly-Bio, separately labeled Fly-inspired path, Code→LLM, and Fly→LLM.
- Cost–Time–Quality metrics, leakage rules, 3-point recall non-inferiority margin, minimum quality floor, numeric continuation gates, hybrid business gate, and kill rule are frozen.
- S10 exit gate is satisfied; state transitioned to S20 — EXPERIMENT_LOCKED.

## Current constraints / risks

- FNSPID raw data has not yet been downloaded or locally schema-validated.
- SEC target-event manifest and ticker↔CIK mapping have not yet been built.
- No machine-readable feature schema or split manifest has yet been generated.
- FlyWire v783 LPLC2/GF topology/relative-edge manifest has not yet been exported.
- No fly implementation has been installed.
- No Code/LLM/Fly model has been trained, tuned, or benchmarked.
- No performance, latency, quality, or cost claim exists yet.
- SEC 8-K targets cover a narrow material-corporate-event subset, so protocol terminology uses "non-target alert" rather than assuming every unmatched alert is useless.

## Exact next action

Implement the S20 acquisition/normalization harness:
1. fetch and SHA-256 verify the pinned FNSPID source under ignored `data/raw/`;
2. acquire SEC submissions and 8-K acceptance metadata;
3. build/freeze ticker↔CIK, issuer-universe, source, and event manifests;
4. implement the frozen 12-feature schema and chronological split builder;
5. add integrity tests for causal ordering, event merging, leakage prevention, and holdout isolation;
6. transition to S30 only when the reproducible dataset/schema is available and validated.

## Read next

- `experiments/LAB-001-market-loom/PROTOCOL.md`
- `journal/2026-10-01-protocol-lock.md`
- `ROADMAP.md`
- `STATE_MACHINE.md`
- `DECISIONS.md`
