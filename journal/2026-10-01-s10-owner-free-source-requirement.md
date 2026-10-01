# 2026-10-01 - S10 owner free-source requirement

## Intent

Apply the owner's new LAB-001 experimental constraint before any new candidate-source coverage is inspected: the source/API/license path used to acquire and reproduce the required development evidence must be free.

This is a material S10 design change. The frozen D-019 plan is preserved for audit rather than silently edited. A new v2 source-screen contract is frozen before any new coverage evidence.

## New frozen artifacts

- experiments/LAB-001-market-loom/source_screen_plan_v2.json
- experiments/LAB-001-market-loom/S10_SOURCE_SCREEN_PLAN_V2.md

The v2 plan supersedes D-019 only for future source-screen work. D-016, D-017, and D-018 scientific evidence remains immutable.

## New $0 hard gate

All mandatory source/API/license access needed to acquire and reproduce the 2018-2020 LAB-001 development screen must cost $0.

Pass examples:
- public/open data available at no charge under terms that permit the required automated LAB-001 use;
- a genuinely free API/account tier that exposes all required 2018-2020 history, fields, and reproducible quota.

Fail examples:
- paid subscription/API plan;
- paid historical-data add-on;
- enterprise/institutional entitlement;
- per-call or data-license fees;
- free trial, temporary credits, sales evaluation access, or one-off vendor exceptions;
- credit-card/payment commitment required to unlock the evidence;
- a nominally free tier that omits required history, fields, or reproducible quota.

Normal local compute, storage, and internet already used by the lab are not source-access fees.

## Licensing rule remains

The existing commercial-use/license gate is not removed. A source must now pass both:
1. commercial-use/license suitability; and
2. $0 experimental source access.

Therefore a free-but-NonCommercial source still fails, and a commercially usable but paid source also fails.

## Effect on D-020

D-020 remains an audit record of the documentation gate under v1, but its Tiingo advancement is superseded.

Tiingo now fails before data probing because the required 2018-2020 historical news access depends on a paid commercial/institutional entitlement. Do not buy Tiingo for LAB-001 and do not run the previously planned Tiingo schema probe.

Finnhub and NewsAPI.ai/Event Registry remain unresolved on their previous hard gates and additionally must prove the required history is available at $0 before any probe. NewsCatcher standalone already fails chronology.

## Evidence boundary

No new candidate-source article records or issuer coverage were inspected between D-020 and this owner-directed change. No later-period evidence, target outcomes, or model/benchmark evidence influenced the new free-source requirement.

## Decision

Record D-021 to freeze source-screen v2 with the $0 experimental access hard gate and to supersede the D-020 Tiingo advancement for future work.

## Tests and checks

- source_screen_plan_v2.json SHA-256: ffb7c813ce90409ea28569031d38ed314c10a9c32b5f46277852e1b95ce6a174.
- S10_SOURCE_SCREEN_PLAN_V2.md SHA-256: c06dfa040b82106e9e0d7a59ad12fb4a060f4d22bdab9516bc99928660135433.
- Added tests/test_source_screen_plan_v2.py with 4 integrity tests.
- Full unittest suite: 58 passed, 0 failed.
- git diff --check passes.
- The original D-019 source_screen_plan.json SHA-256 remains 453243ef7fa2c3a7ff17d1f28b470cd4a69de3b35092b87c646fa8f0e29fb4d7.
- No new candidate-source article records or issuer coverage were inspected.

## Exact next action

1. Re-run the documentation/terms screen under v2, considering only candidate architectures whose required 2018-2020 evidence can be acquired and reproduced for $0.
2. Reject paid candidates before data acquisition.
3. For a free candidate that also passes chronology, causal-clock, source-identity, commercial-use, and issuer-association gates, run only the frozen-calendar development schema/provenance probe.
4. Freeze its parser/association implementation before broad coverage.
5. Keep the 100-issuer target and unchanged D-016 viability floors.
6. Do not use 2021-2023 evidence, target outcomes, model performance, protocol v1.1, S20, benchmark/training/tuning, Recall, NTAR, benchmark latency, cost, or quality.
