# D-135 — S20 missingness repair work log

Date: 2026-10-13 (Asia/Bangkok)
Authority: D134 owner-approved S30 -> S20 return.
Protocol V1 remains frozen.

## Implementation

D134 transition was committed first at
29104ba2aa65442aa481aa66e70deb89e012df47.

The isolated candidate repair was then cherry-picked as
983cc43f3197b9cdcb9664084fc7c55b0e8909a5.

Change:
- cache recipe records sorted by opaque key;
- use that sequence for both drop filtering and dropped-index tick mapping;
- add regression over 7 families x 32 paired-role addresses checking
  per-tick missing_count and coverage formula.

No protocol, seed, split, role, isolation or contestant code changed.

## Gate 1 / pins

Fresh Gate 1 passed:
- 15/15 S20 implementation tests;
- 7/7 D128 AppContainer isolation tests;
- 22/22 D124 frozen contract tests;
- 10/10 frozen source pins.

`pin-implementation` reran Gate 1 successfully and produced refreshed pins.
Pin commit: 39222cbee95d5a7aae4ba5c11a3ce4aaa900a577.
Pin SHA-256: 4d89ecd9c01ea500228c59cca3bb2344becb35671d0af96ab9cdad36c1acc89e.
## Replacement corpus workflow

The existing canonical D126 corpus was first hashed and left untouched.
A replacement was generated separately at
`data/processed/lab002_s20_dev_d135_candidate`.

Generation passed Gate 2 and deterministic regeneration 448/448.
Candidate verify-dev passed with 448 episodes / 114,688 rows.

Before promotion, the unchanged D133 standalone mask checker was pointed
at the candidate corpus. It returned:
- sorted-mask-to-tick mismatches: 0;
- wire coverage formula mismatches: 0;
- per-family mismatches F1-F7: all 0.

Only after those checks:
1. old `lab002_s20_dev` was renamed to
   `lab002_s20_dev_d126_invalid_d133`;
2. candidate directory was renamed to canonical `lab002_s20_dev`.

Fresh verify-dev on canonical replacement passed. The standalone mask
checker again returned 0 / 0 mismatches.

The archived D126 observations/truth/manifest/build-report hashes were
recomputed after the swap and match the D133 historical pins exactly.
No old corpus bytes were deleted.
## Delta / regression evidence

Field-level old-vs-new observation comparison:
- 114,688 total rows;
- 158 changed rows;
- 158 missing_count changes;
- 158 coverage_milli changes;
- zero changes to tick, elapsed_ticks, group_count,
  group_intensity_milli, or schema.

Sidecar comparison:
- 448 records;
- 18 audit records changed;
- target truth changes: 0;
- address/role identity changes: 0;
- dropped_recipe_indices changes: 0;
- background_fingerprint changes: 0.

Inherited regressions:
D122 16 + D120 9 + D118 3 + D108 13 + social radar 89
= 130/130 PASS. Combined unique total with Gate 1 = 174/174 PASS.

## Disposition

D135 is S20 EXIT CANDIDATE only. S30 remains closed.
No later-state work was performed.

Next: fresh independent S20 exit review; then, only if accepted,
a separate owner decision may reopen S30 for full independent QA.
