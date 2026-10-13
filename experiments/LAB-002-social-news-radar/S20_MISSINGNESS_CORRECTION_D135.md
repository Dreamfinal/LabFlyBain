# D-135 — S20 Missingness/coverage correction and replacement DEV evidence

Date: 2026-10-13 (Asia/Bangkok)
State: S20 / EXPERIMENT_LOCKED
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Authority: D134 owner-approved bounded return from blocked S30

## Result

**S20 EXIT CANDIDATE pending fresh independent review.**

The D133 implementation defect is corrected without changing Protocol V1,
the DEV seed/address rules, role counts, presentation order, AppContainer
isolation design, or any contestant policy.

The generator now constructs one `recipes_by_opaque_key` sequence and uses
that same order both to apply the frozen drop mask and to map dropped mask
positions back to ticks for `missing_count` / `coverage_milli`.

A regression reconstructs expected missingness independently from opaque-key
sorted recipe positions across all 7 families and all 32 target/decoy
addresses per family.

## Gate 1 and implementation pins

Canonical fix commit: `983cc43f3197b9cdcb9664084fc7c55b0e8909a5`.
Implementation-pin commit: `39222cbee95d5a7aae4ba5c11a3ce4aaa900a577`.

Gate 1 passed:
- S20 implementation/conformance: 15/15;
- Windows AppContainer isolation: 7/7;
- frozen D124 contract: 22/22;
- frozen source pins: 10/10.

Pin generation reran Gate 1 and passed again. The refreshed implementation
pin file is 2247 bytes, SHA-256
`4d89ecd9c01ea500228c59cca3bb2344becb35671d0af96ab9cdad36c1acc89e`.
## Replacement DEVELOPMENT corpus

A replacement was first generated under a candidate directory, verified,
and checked with the unchanged standalone D133 mask reconstruction before
promotion to the canonical local path.

Canonical corrected corpus:
- 448 episodes / 114,688 rows;
- roles: 112 positive, 112 paired decoy, 224 background negative;
- 112/112 pair checks;
- maximum one-column nuisance balanced accuracy: 0.50;
- deterministic regeneration: 448/448 identical episode tape hashes;
- observations SHA-256:
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`;
- truth-sidecar SHA-256:
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.

The old D126 corpus was not overwritten or deleted. It is preserved at
`data/processed/lab002_s20_dev_d126_invalid_d133`; its D133 observation
and truth hashes were rechecked after the directory swap and remain exact.

## D133 blocker closure evidence

The unchanged standalone checker
`scripts/lab002_s30_mask_crosscheck.py` was run against the corrected
canonical corpus.

Before D135:
- sorted mask-position-to-tick mismatches: 158;
- wire-internal coverage formula mismatches: 86.

After D135:
- sorted mask-position-to-tick mismatches: **0**;
- wire-internal coverage formula mismatches: **0**;
- F1..F7 mismatch counts: all **0**.

This checker does not import the S20 generator or primary S30 validator.
## Bounded corpus delta

Old versus corrected observations differ on exactly 158 of 114,688 rows.
The only changed observation fields are:
- `missing_count`: 158 rows;
- `coverage_milli`: 158 rows.

There are zero changes to tick, elapsed_ticks, group_count,
group_intensity_milli, or schema fields.

18 of 448 evaluator sidecar records differ only in audit material.
Target truth changed in 0 records; address/role identity changed in 0;
drop-mask indices changed in 0; background fingerprints changed in 0.

## Regression scope

Inherited regressions also passed:
D122 16/16 + D120 9/9 + D118 3/3 + D108 13/13 +
social radar 89/89 = 130/130.

Combined with Gate 1, this checkpoint has 174/174 unique tests passing.

## Disposition and next action

D135 does **not** reopen S30. LAB-002 remains S20 / EXPERIMENT_LOCKED.
No future locked corpus, Code/Fly contestant, benchmark, real social
content, FlyWire dependency or A5 work occurred.

Exact next: fresh independent S20 exit review of D134-D135. If that review
accepts the corrected implementation/data gate, request a separate owner
decision before reopening S30 and rerunning independent full data QA.

Machine evidence:
- `manifests/d135-s20-missingness-repair/checkpoint.json`
- `manifests/d135-s20-missingness-repair/mask-crosscheck.json`
- `manifests/d135-s20-missingness-repair/corpus-delta.json`
