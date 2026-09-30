# Protocol Lock Checkpoint — 2026-10-01

## Intent

Complete the S10 protocol-design gate for LAB-001 without running an experiment, then advance the lab to S20 — EXPERIMENT_LOCKED.

## Research basis reviewed

### Financial-news data

FNSPID was selected as the primary news stream.

Evidence reviewed:
- project repository: https://github.com/Zdong104/FNSPID_Financial_News_Dataset
- dataset host: https://huggingface.co/datasets/Zihan1004/FNSPID
- frozen file: `Stock_news/nasdaq_exteral_data.csv`
- Hugging Face commit: `fcd1056`
- published file SHA-256: `1a7a3eb8e6b97ec19f286f2cfca3371542bddb272ab1eb8f36e33ad98fa5c4da`

The corpus contains timestamped financial-news records with ticker, URL, publisher, and headline metadata suitable for causal temporal aggregation. No raw data was downloaded in this work block.

### Ground truth

SEC EDGAR Form 8-K was selected as the primary target-event source.

Evidence reviewed:
- SEC EDGAR API documentation: https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- SEC Form 8-K: https://www.sec.gov/files/form8-k.pdf
- SEC timestamp guidance confirms the complete submission header exposes `ACCEPTANCE-DATETIME`.

No future market return is used as a detector label.

### Biological path

The primary fly path is anchored on the Drosophila LPLC2 → Giant Fiber looming circuit.

Evidence reviewed:
- Klapoetke et al. (2017), radial motion opponency / LPLC2 looming selectivity: https://doi.org/10.1038/nature24626
- Fu et al. (2023), computational fly-inspired looming detector: https://doi.org/10.1016/j.isci.2023.106337
- FlyWire whole-brain connectome: https://flywire.ai/
- NeuroGraphBench 2026 preprint, executable LPLC2 → GF abstraction: https://doi.org/10.64898/2026.08.22.746456

FlyWire FAFB v783 is frozen as the topology/relative-connectivity reference for LAB-001.

### LLM path

OpenAI `gpt-5.6-luna` was verified as an API model intended for cost-sensitive/high-volume workloads and selected as the LLM comparator:
- https://developers.openai.com/api/docs/models/gpt-5.6-luna

The protocol fixes low reasoning, no tools/web, structured numeric input only, and a fixed routing prompt.

## Files changed

- Created `experiments/LAB-001-market-loom/PROTOCOL.md` v1.0.
- Updated `experiments/LAB-001-market-loom/README.md` to point at the locked protocol.
- Appended durable decisions D-006 through D-010 in `DECISIONS.md`.
- Updated `ROADMAP.md` so its current-state references agree with S20.
- Updated `current_state.md` to S20 after validation.

## Protocol frozen

The protocol now fixes:
- research/business hypotheses;
- FNSPID + SEC provenance plan;
- deterministic 100-issuer selection rule;
- chronological dev/tuning/holdout periods;
- qualifying 8-K target items and event windows;
- 5-minute causal stream;
- 12-feature structured input schema;
- Code-CUSUM, Code-HGB, Code-Strong, Luna, Fly-Bio, Fly-inspired, and hybrid definitions;
- LPLC2/GF market-to-circuit projection constraints;
- leakage and holdout rules;
- continuous primary benchmark plus bounded LLM routing benchmark;
- Cost, Time, and Quality metrics;
- 3-point recall non-inferiority margin;
- minimum quality floor;
- material-advantage thresholds;
- hybrid business gate;
- structural kill and redesign rules.

## Measured evidence

No benchmark, model training, FlyBrain simulation, or LLM evaluation was run.

The only completed work is protocol/research design and repository checkpointing.

## Risks / limitations carried forward

- FNSPID is large; acquisition and schema/timestamp quality still need to be validated.
- SEC 8-K targets cover a useful but narrow subset of investment-news events; non-target alerts are therefore not automatically equivalent to useless alerts.
- The biological path is a connectome-constrained LPLC2/GF abstraction, not a full fly-brain simulation.
- FlyWire v783 LPLC2/GF neuron/edge extraction still must be made reproducible before FLY_READY.
- The exact FNSPID source/publisher distribution must be verified during acquisition rather than assumed from secondary descriptions.

## State transition

S10 exit criteria are satisfied by the frozen protocol.

Transition:
- from: `S10 — LAB_READY`
- to: `S20 — EXPERIMENT_LOCKED`

## Exact next action

Implement the reproducible acquisition/normalization harness:
1. fetch/verify the frozen FNSPID artifact without committing raw data;
2. acquire SEC submissions/8-K acceptance metadata;
3. construct and hash ticker↔CIK and source manifests;
4. implement the frozen schema and chronological split builder;
5. add integrity tests proving causal ordering and holdout isolation;
6. do not run or report benchmark performance.
