# D-138 — Fresh S30 validation of corrected DEVELOPMENT corpus

Date: 2026-10-14 (Asia/Bangkok)
State: S30 / DATA_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Authority: D137 owner-approved S30 reopening

## Verdict

**S30 EXIT CANDIDATE pending fresh independent S30 exit review.**

No material DEVELOPMENT data/reference defect was found in the corrected D135
corpus. This validation did not modify or regenerate canonical data and does
not open S40.

## Validation method

The broad validator is a snapshot of the D133 independent S30 validator, which
does not import the S20 generator, encoder or evaluator. For D138, only the
following were changed:
- decision/output path D133 -> D138;
- canonical corrected D135 file size/SHA pins;
- generation implementation-pin commit D126 -> D135 pin commit `39222cb`;
- expected generation implementation-pin SHA.

The validation logic itself was not relaxed or rewritten. The exact diff from
the D133 validator is preserved as `validator-derivation.diff`.
The D138 snapshot checked the current corpus against frozen Git blobs,
implementation pins and the pinned CPython 3.14.4 runtime, then independently
reconstructed address/order/recipe/background/reference semantics.

A second separately authored cross-check did not import the broad validator or
generator and recomputed truth prefixes, wire-reconciled audit fields, all 112
pair relationships and the one-column leakage calculation.

The unchanged D133 standalone mask checker was also called read-only against
the corrected corpus.

## Canonical corpus and provenance

Validated:
- 448 DEVELOPMENT episodes;
- 114,688 observation rows;
- 448/448 unique episode identities and addresses;
- 448/448 per-episode byte hashes;
- presentation-order SHA-256:
  `2ce015b85e540ccb2b9adb0b772829df9c27bb7456178487b8bc9f84b08ab47d`;
- roles: 112 positive, 112 paired decoy, 224 background negative;
- per family: 16 / 16 / 32.

Canonical current pins:
- observations: 24,371,640 bytes,
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`;
- contestant manifest: 59,573 bytes,
  `2d70d09752e9689ccfe89a197594870b3e3d7ede756d0904732bc9ae664dc481`;
- truth sidecar: 898,894 bytes,
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`;
- evaluator manifest: 975 bytes,
  `ead9be979c137362dab508f6e195c2966753000f2094a087b8a9ed903c874626`;
- evaluator build report remains
  `e2cf58a270ef1155cc8aae196d1bc3f971992788dba787afe3173285eaa5adcf`.

The validator verified 10/10 frozen source pins and 5/5 current
implementation pins. Current generator SHA matches corpus provenance:
`1b25fca85f9b0fea4945957af95962352a2c38034c39456713dd297334940dc6`.
Generation implementation-pin SHA matches:
`4d89ecd9c01ea500228c59cca3bb2344becb35671d0af96ab9cdad36c1acc89e`.

## Reference truth and causal checks

Independent reconstruction checked:
- positive earliest assigned-family prefixes: 112/112 PASS;
- positive deadline consistency: 112/112 PASS;
- negative assigned-family zero-witness checks: 336/336 PASS;
- all seven family boundary/fail-closed vectors: PASS;
- full boundary/fail-closed suite: 20/20 PASS;
- standalone validator unit suite: 6/6 PASS.

The second independent truth checker found:
- truth errors: 0;
- audit/wire reconciliation errors: 0.
## Pair fairness and leakage

All 112 target/decoy pairs passed:
- candidate group/start equality;
- recipe scheduled/received counts;
- identical dropped mask indices;
- background fingerprint equality;
- group count/intensity totals;
- sorted intensity and missingness marginals;
- F5/F7 tickwise total-count/intensity-multiset checks.

Pair mismatch count: **0**.

The paired 50/50 nuisance audit contains 820 numeric one-column probes.
Maximum balanced accuracy is **0.50**, below the frozen 0.55 stop threshold.
The separately authored cross-check independently reproduces 0 pair errors and
the same 0.50 maximum.

## Corrected missingness/coverage

Across all 114,688 rows:
- missingness/coverage mismatch rows: **0**;
- F1..F7 mismatch counts: all **0**.

The unchanged standalone D133 mask checker independently reports:
- sorted mask-position-to-tick mismatches: **0**;
- wire-internal coverage-formula mismatches: **0**.

This closes the exact D133 data-validity blocker on the corrected D135 corpus.

## Split custody and scope

Only DEVELOPMENT evidence was inspected for LAB-002. The two future locked
batch identifiers remain declarations only; no locked LAB-002 data was
generated or inspected. Contestant-visible corpus directory still contains
only its manifest and observation stream. Evaluator evidence remains separated.
No Code/Fly contestant implementation, tuning, benchmark, real social-content
processing, FlyWire work or A5 modification occurred.

All five canonical DEVELOPMENT file hashes were recomputed after validation and
remain identical to their D135/D136 values, confirming this work block did not
modify corpus bytes.

## Disposition

D138 finds no material S30 data/reference blocker and returns
**S30 EXIT CANDIDATE**.

This is not S30 exit acceptance and does not open S40. Exact next:
perform a fresh independent S30 exit review of D138 evidence. Only after that
review accepts the S30 gate may the owner make a separate S30 -> S40 decision.

Machine evidence:
- `manifests/d138-s30-validation/measurements.json`
- `manifests/d138-s30-validation/tests.json`
- `manifests/d138-s30-validation/truth-pair-crosscheck.json`
- `manifests/d138-s30-validation/mask-crosscheck.json`
- `manifests/d138-s30-validation/validator_snapshot.py`
- `manifests/d138-s30-validation/truth_pair_crosscheck.py`
- `manifests/d138-s30-validation/validator-derivation.diff`
