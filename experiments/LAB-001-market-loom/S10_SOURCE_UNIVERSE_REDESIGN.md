# S10 Source / Universe Redesign After Broad GDELT Feasibility Failure

## Trigger

D-018 records that the frozen D-016 GDELT qualification contract, applied with the pre-coverage D-017 scalable development-only alias registry, produced only 7 qualifying candidates out of 632 registry-eligible candidates. The intended 100-issuer LAB-001 universe is therefore not supportable under this frozen path.

This document is an S10 redesign note. It is **not** protocol v1.1, does not pin a source, and does not authorize S20.

## Evidence that must remain immutable

- experiments/LAB-001-market-loom/gdelt_qualification_config.json — D-016 pilot contract.
- experiments/LAB-001-market-loom/gdelt_broad_pool_policy.json — pre-coverage broad-pool/alias policy.
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-candidate-pool.json — 889 raw development candidates, 632 registry-eligible.
- experiments/LAB-001-market-loom/gdelt_broad_qualification_config.json — broad config with D-016 calendar/topicality/gates/missing-bin rules copied unchanged.
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-qualification.json — broad development result; 7 qualifiers.

Do not change thresholds, broaden automatic aliases, or add post-hoc name mappings to make this run reach 100. Any replacement source/association/universe design must be declared as a new S10 design before its new evidence is inspected.

## Redesign branches

### A — Preserve the intended 100-issuer scientific scope

Treat 100 issuers as a design requirement and redesign the news-source architecture.

A replacement or complementary source must be screened in development-only evidence for:

1. reproducible historical access across the needed chronology;
2. a causal observation/publication clock whose semantics can be frozen;
3. independent source identity suitable for source-diversity features;
4. commercially usable licensing/terms for the intended company use;
5. a scalable issuer-association path that does not depend on unsafe ticker substring matching;
6. enough recurring multi-source coverage to make a 100-issuer universe plausible;
7. deterministic missing-data semantics;
8. compatibility with later SEC target/universe identity work.

The previously rejected Yahoo/CommonCrawl path remains rejected as a primary foundation under D-012 follow-up evidence: publisher identity collapses to finance.yahoo.com and the source license is NonCommercial.

### B — Preserve GDELT + D-016/D-017 semantics

Changing the intended universe size or scope would be a material experiment redesign. A new target size must be justified independently of the observed count of 7; the result of this run must not be used to choose a convenient universe size after the fact.

This branch also does not solve the outstanding final ticker-to-CIK freeze or later target/split/feature implications.

### C — Explicit multi-source architecture

A GDELT-plus-complement source design is possible only as a new S10 contract. It must freeze cross-source clock semantics, source identity/deduplication, issuer association, and missing-data behavior before coverage measurement. It may not silently combine exact-publication and observation-time records.

## Default next design objective

Preserve the intended 100-issuer LAB-001 scope unless the owner explicitly changes the scientific/business requirement. Therefore the next work should be a **development-only replacement/complement source feasibility screen**, not another GDELT threshold/alias tuning pass.

Before acquiring or measuring a new candidate source, freeze a source-screen plan containing:

- allowed candidate-source classes;
- required chronology;
- clock requirement;
- source-identity requirement;
- commercial-use requirement;
- issuer-association requirement;
- a predeclared coverage-feasibility criterion for a 100-issuer universe;
- missing/unavailable-data handling;
- rules preventing 2021-2023 evidence, target outcomes, or model performance from influencing candidate selection.

## Still prohibited

Until the redesigned source, clock, association, universe, split, feature, target, and missing-data semantics are frozen:

- do not draft/freeze protocol v1.1;
- do not enter S20;
- do not benchmark Code vs LLM vs Fly;
- do not train or tune models;
- do not calculate Recall, NTAR, benchmark latency, cost, or quality;
- do not run later-period GDELT drift as a substitute for the failed development feasibility gate.
