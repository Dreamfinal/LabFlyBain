# LAB-001 — Market Loom Detector

**Status:** S10 — LAB_READY (redesign required). Protocol v1.0 is preserved for audit, but its FNSPID instrumentation failed the redesign rule before any benchmark was run.

## Purpose

Test whether a connectome-constrained fly looming circuit can act as a cheap pre-reasoning detector for rapidly emerging investment-news events, compared fairly with strong classical code and LLM routing paths.

The business target is the newsroom Cost–Time–Quality frontier for a pipeline intended to scale toward ~2,000 investment-news articles/day.

## Frozen contract

- `PROTOCOL.md` — human-readable frozen experimental contract v1.0.
- `frozen_config.json` — machine-readable S20 acquisition/split/event settings plus deterministic implementation clarifications.
- `feature_schema.json` — exact ordered 12-feature model-input schema.

Material changes to the protocol still require the state-machine reset documented in `PROTOCOL.md`.

## S20 harness

Implementation is in `src/labflybain/`. It supports:

```
PYTHONPATH=src python -m labflybain.cli verify-config
PYTHONPATH=src python -m labflybain.cli acquire-fnspid
PYTHONPATH=src python -m labflybain.cli ingest-news
PYTHONPATH=src python -m labflybain.cli check-sec
PYTHONPATH=src python -m labflybain.cli acquire-sec-map
PYTHONPATH=src python -m labflybain.cli build-universe
PYTHONPATH=src python -m labflybain.cli build-features
```

On Windows `cmd`, use `set PYTHONPATH=src&& ...`.

SEC automated access requires a compliant `SEC_USER_AGENT` containing the organization/requester identity and contact email. The harness refuses to invent or omit that contact.

## State boundary

Current state is S10 — LAB_READY.

Allowed now: research replacement data sources, inventory/probe candidate instrumentation, audit timestamp/source completeness, and redesign the protocol.

Not allowed now: continuing the v1.0 benchmark construction toward S30, model tuning/training, holdout performance inspection, Code/LLM/Fly benchmarking, or performance/cost claims.

The reusable v1.0 harness under `src/labflybain/` remains an implementation asset, not evidence that the v1.0 protocol is viable.
