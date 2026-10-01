# S10 Development-Only Replacement / Complement Source-Screen Plan v2 - Free Lab Source

## Status

This is the frozen D-021 source-screen contract. It supersedes D-019 for all new LAB-001 source-screen work because the owner added a material requirement: the experimental source/data access must be free.

The original D-019 artifacts remain preserved for audit. No new candidate-source coverage was inspected between the D-020 documentation gate and this owner-requested redesign.

Machine-readable contract:
- experiments/LAB-001-market-loom/source_screen_plan_v2.json

## New hard gate - $0 source access

For LAB-001 experimental work, every source/API/license needed to acquire and reproduce the required 2018-2020 development evidence must cost $0.

A candidate passes only when either:
- it is public/open data available at no charge under terms that permit the required automated research use; or
- it has a genuinely free account/API tier that exposes the full required 2018-2020 history, required fields, and sufficient reproducible quota.

A candidate fails when the evidence requires:
- a paid subscription;
- a paid API plan;
- a paid historical-data add-on;
- enterprise/institutional entitlement;
- per-call/data-license fees;
- a free trial, temporary credit, sales-granted evaluation window, or one-off vendor exception;
- a credit card/payment commitment to unlock the required evidence;
- a free tier that omits the required history, fields, or reproducible quota.

Normal local compute/storage/internet already used by the lab are not source-access fees.

This is an experimental gate. Paid production sources may be considered only after a separate future owner decision; production suitability cannot rescue a source that fails this LAB-001 free-source gate.

## Commercial-use rule remains

Free does not mean licensing can be ignored. A candidate must satisfy both:
1. the existing commercial-use/license requirement; and
2. the new $0 experimental-access requirement.

Therefore a free-but-NonCommercial source still fails, and a commercially usable but paid source also fails.

## Existing D-019 scientific guards remain unchanged

Unless explicitly changed by D-021, v2 keeps the D-019 rules unchanged:
- intended universe remains 100 issuers;
- source selection uses only 2018-2020 development evidence;
- 2021-2023 evidence, SEC target outcomes, market outcomes, and model performance have zero selection effect;
- the frozen 889-candidate development pool remains the screening boundary;
- causal clock/provenance semantics remain required;
- independent original publisher/source identity remains required;
- scalable issuer association remains required;
- cross-source deduplication remains required for complements;
- missing/unavailable data remains fail-closed and deterministic;
- after the architecture chronology gate, at least 100 issuers must pass every unchanged D-016 recurring multi-source viability floor.

## Effect on D-020 candidates

The D-020 documentation evidence remains audit evidence, but its advancement decision is superseded for new work:

- Tiingo: now fails the v2 free-access gate because required 2018-2020 historical news access depends on paid commercial/institutional entitlement. Do not buy it and do not run the planned Tiingo schema probe.
- Finnhub: remains on hold on causal-clock semantics and also cannot advance if the required historical access is paid.
- NewsAPI.ai / Event Registry: remains on hold on clock/license semantics and also cannot advance if required history is paid.
- NewsCatcher standalone: already fails chronology because its documented archive begins in 2019.

## Exact execution order

1. Screen documentation/terms for chronology, clock semantics, original source identity, commercial-use permission, $0 reproducible access, and scalable issuer association.
2. Reject paid candidates before any data acquisition or coverage inspection.
3. For a free candidate that passes documentation/terms, run only the frozen-calendar 2018-2020 schema/provenance probe.
4. Freeze the candidate-specific parser/association implementation before broad issuer coverage.
5. Run broad development-only coverage and require at least 100 issuers to pass the unchanged D-016 viability floors.
6. Fail closed; do not relax the free requirement, thresholds, aliases, deduplication, or chronology after seeing coverage.

## Still prohibited

- paid source/API/license acquisition for the LAB-001 experimental screen;
- 2021-2023 source-selection evidence;
- protocol v1.1 or S20;
- benchmark/training/tuning;
- Recall/NTAR or benchmark latency/cost/quality computation.
