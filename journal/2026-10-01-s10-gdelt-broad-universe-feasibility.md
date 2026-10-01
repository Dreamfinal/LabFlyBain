# 2026-10-01 — S10 broad GDELT universe feasibility

## Intent

Execute the exact next action from the D-016 checkpoint: construct a much broader development-only issuer candidate pool, freeze a scalable fail-closed identity/alias policy before inspecting broad GDELT coverage, and test whether the intended 100-issuer LAB-001 universe is feasible under the already-frozen surface_required_v1 and D-016 qualification gates.

This work is instrumentation validation only. It is not a benchmark, does not train/tune a model, and does not inspect Recall, NTAR, benchmark latency, cost, quality, or future market outcomes.

## Startup and repository consistency

Mandatory startup was completed from AGENTS.md and the repository was treated as source of truth.

Confirmed before edits:

- state: S10 — LAB_READY
- status: redesign_required
- HEAD: e35f9d9 — freeze GDELT development qualification contract
- working tree: clean
- git fetch origin completed
- local main == origin/main at e35f9d9b4cfad2533889c6caeaa5f9775ff6440d

D-016 remained the controlling development-only contract.

## Development-only candidate source

The broader raw pool uses only the normalized FNSPID stream from:

- 2018-01-01T00:00:00+00:00 inclusive
- 2021-01-01T00:00:00+00:00 exclusive

Raw-pool rule:

- every FNSPID ticker with at least 500 development-period articles
- order by development article count descending, ticker ascending
- no GDELT 2021/2023 evidence
- no model performance
- no future market outcomes

Measured raw candidates: 889.

The local FNSPID source and ingestion provenance remain the already-pinned manifests. No SEC download was performed: SEC_USER_AGENT is unset and no cached company_tickers_exchange.json exists, so final ticker-to-CIK identity remains outside this feasibility registry.

## Pre-coverage identity / alias policy

Created and froze for this work block:

- experiments/LAB-001-market-loom/gdelt_broad_pool_policy.json
- src/labflybain/gdelt_registry.py
- tests/test_gdelt_registry.py

The automatic registry is based only on repeated company-name text immediately before an explicit same-ticker parenthetical marker in 2018-2020 FNSPID titles.

Final pre-coverage fail-closed rules include:

- minimum primary anchor support = 4
- minimum secondary support = max(3, ceil(primary_count / 12))
- maximum six normalized name tokens
- reject obvious fund/ETF/index/trust/provider identities
- reject numeric name tokens rather than silently truncating them
- automatic aliases must share the same non-corporate root token set as the primary family
- substantive root extensions are not auto-promoted; they require explicit mapping/effective intervals
- disjoint supported name families fail closed as possible identity shifts
- normalized alias collisions are disabled
- automatic single-token aliases are not used for surface, URL-path, or organization matching
- automatic multiword aliases use normalized token-boundary title and decoded URL-path matching
- automatic organization matches require exact normalized multiword aliases and remain diagnostic unless surface evidence also exists
- subsidiaries and former names are never auto-promoted without explicit mappings/effective intervals
- the ten D-014/D-016 pilot issuers keep their existing hand-reviewed guards, including the Intel, AT&T, and Micron special cases

Two policy defects were found during FNSPID-only QA before any broad GDELT coverage was inspected:

1. the initial tokenizer could mutilate a leading numeric name token such as 21st into st;
2. simple overlapping-root logic could admit substantive name extensions that may encode former-name/merger semantics.

Both were corrected before the first broad GDELT qualification run. Automatic single-token surface matching was also disabled before GDELT coverage inspection to avoid scalable ambiguity from names such as Progressive, Southern, or Noble.

Final frozen candidate registry:

- raw candidates: 889
- registry-eligible candidates: 632
- normalized alias collisions: 2
- exclusions: 123 no-safe-anchor, 87 no-multiword-same-root-family, 25 insufficient primary support, 20 possible identity shift, 1 all-aliases-collide

Machine-readable evidence:

- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-candidate-pool.json

The registry is a development-anchor feasibility identity, not a final ticker-to-CIK universe freeze.

## Broad qualification config

Generated:

- experiments/LAB-001-market-loom/gdelt_broad_qualification_config.json

Before the broad scan, machine comparison confirmed exact semantic equality with the D-016 pilot config for:

- development_calendar
- topicality_contract
- qualification_rule
- drift_validation
- missing_bin_policy

The broad config pins the pre-coverage registry by SHA-256.

D-016 gates remained unchanged:

- active-day fraction >= 0.75
- at least 3 active sampled days in each development year
- active-bin fraction >= 0.20
- median distinct sources per active day >= 2
- at least 24 distinct sources across the development sample

## Broad development-only GDELT result

Command used the existing candidate_gdelt cache with fetch_missing disabled.

Requested bins: 96.
Available bins: 91.
Missing bins retained as missing; no shifting or zero imputation.

Qualified under every frozen D-016 gate:

1. GOOG
2. DIS
3. BA
4. WMT
5. WFC
6. GS
7. AAL

Qualified count: 7 / 632 registry-eligible candidates.

Machine-readable result:

- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-qualification.json

No 2021/2023 drift validation was run for the broad pool because the required >=100 development qualification condition failed.

## Regression and bottleneck checks

All important D-016 pilot metrics for INTC, GILD, GOOG, BABA, BA, DIS, T, WMT, FDX, and MU are byte-semantic equal between the old pilot manifest and the broad result. The dynamic matcher therefore did not change the hand-reviewed pilot behavior.

Broad failure is not a near miss:

- 304 / 632 candidates have zero included development rows
- 568 / 632 fail all seven recorded gates
- 622 / 632 fail active-bin fraction
- 622 / 632 fail total distinct sources
- 617 / 632 fail active-day fraction
- only 10 pass active-bin fraction individually
- only 10 pass total-distinct-sources individually
- only 15 pass active-day fraction individually
- only 25 / 18 / 17 pass the per-year active-day gate for 2018 / 2019 / 2020 respectively

Two closest one-gate misses are recorded only as diagnostics; thresholds remain unchanged:

- MS: passes every gate except total distinct sources (21 vs required 24)
- DB: passes every gate except the 2020 minimum-active-days requirement

These diagnostics are not used to retune thresholds or aliases.

## Interpretation

The intended 100-issuer universe is not feasible under the frozen D-016 GDELT qualification contract plus the pre-coverage scalable registry policy used here. The evidence supports an architecture/source-universe mismatch, not a small threshold calibration issue.

Therefore:

- remain in S10
- do not lower D-016 gates
- do not broaden aliases post hoc to manufacture 100 qualifiers
- do not run broad later-period drift
- do not prepare a GDELT source-pin proposal from this path
- do not draft protocol v1.1
- do not enter S20
- do not benchmark/train/tune

## Redesign direction

Created:

- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md

Default next design objective is to preserve the intended 100-issuer scope unless the owner explicitly changes that scientific/business requirement. On that default branch, the next work is a development-only replacement/complement news-source feasibility screen with its screening rules frozen before new candidate-source evidence is inspected.

A smaller GDELT universe remains a possible material redesign branch, but its target size must be justified independently of the observed count of seven rather than chosen after this result.

## Files changed / added

- experiments/LAB-001-market-loom/gdelt_broad_pool_policy.json
- experiments/LAB-001-market-loom/gdelt_broad_qualification_config.json
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-candidate-pool.json
- experiments/LAB-001-market-loom/manifests/gdelt-broad-development-qualification.json
- experiments/LAB-001-market-loom/S10_SOURCE_UNIVERSE_REDESIGN.md
- src/labflybain/gdelt_registry.py
- src/labflybain/gdelt_qualification.py
- tests/test_gdelt_registry.py

## Decision

Propose D-017 to freeze the pre-coverage scalable development-only registry contract used for this test, and D-018 to record the failed 100-issuer scalability result and force explicit source/universe redesign in S10.
