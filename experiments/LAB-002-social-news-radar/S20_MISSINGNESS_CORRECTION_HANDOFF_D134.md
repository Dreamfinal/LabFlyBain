# LAB-002 S20 Missingness Correction Handoff — D134

## Authority

Owner-approved return: S30 / DATA_READY -> S20 / EXPERIMENT_LOCKED
on 2026-10-13 after D133 blocked S30.

Protocol ID remains `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`.
The D124 normative protocol/source bytes remain frozen.

## Defect to correct

D133 proved that the D126 generator applies the drop mask over recipe
records sorted by opaque key, but computes per-tick dropped counts using
`recipes[i].tick` in original recipe order.

Allowed repair: map every dropped mask position through the same
opaque-key-sorted recipe sequence used when filtering events.

Do not change:
- protocol algorithms or thresholds;
- DEV master seed, split/address mapping, role counts or presentation order;
- AppContainer isolation mechanics;
- contestant policy code (none is authorized);
- locked-data custody;
- A5 or real-social-data work.
## Required execution order

1. D134 transition commit must exist before canonical source correction.
2. Integrate the minimal mapping fix plus a regression that reconstructs
   expected missingness from sorted opaque-key mask positions.
3. Run Gate 1 before corpus generation.
4. Refresh committed implementation pins.
5. Preserve the old D126 DEV directory before replacement generation.
6. Generate a fresh DEVELOPMENT corpus from the unchanged DEV address/seed.
7. Run verify-dev and independent-style missingness/coverage validation.
8. Record hashes, counts, test results and corpus preservation path.

## Exit boundary

Return an S20 EXIT CANDIDATE only if corrected source, pins and replacement
DEV evidence are reproducible and all required checks pass.

Then stop. Require a fresh independent S20 exit review and a separate owner
decision before S30 is reopened. D134 does not authorize S30 or S40 entry.
