# LAB-002 S30 Development Data Validation — D133

Date: 2026-10-12 (Asia/Bangkok)
Repository: `Dreamfinal/LabFlyBain`
Protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` — FROZEN
State: **S30 / DATA_READY — BLOCKED**
A5: S99 ARCHIVED, unchanged

## Verdict

**S30 BLOCKED. Do not advance to S40.** The frozen DEVELOPMENT corpus fails
per-tick `missing_count` and `coverage_milli` accounting on 158 observation
rows. The corpus and all frozen sources remain unchanged. No contestant was
implemented or calibrated, and no benchmark or quality advantage was tested.

## Exact counterexample

Independent reconstruction from the frozen family recipe, addressed record
keys, and evaluator-sidecar drop mask finds this counterexample in the
contestant stream:

| Location | Scheduled | Dropped | Received | Reported `missing_count` | Reported coverage | Expected coverage |
|---|---:|---:|---:|---:|---:|---:|
| Presentation 0, row 62, tick 62 | 2 | 0 | 2 | 1 | 500 | 1000 |

At presentation 0, row 67, tick 67, one of two scheduled records is dropped;
the stream reports `missing_count=0` and coverage 1000, where the frozen
rules require `missing_count=1` and coverage 500. These row ordinals identify
locations in the contestant-visible stream without including evaluator IDs or
truth values.

Across the complete corpus, **158 rows** have a missing-count mismatch and the
same 158 rows have a coverage mismatch; received record counts match the
reconstructed schedule on every row. By family, mismatches are F1 0/16,384,
F2 0/16,384, F3 0/16,384, F4 0/16,384, F5 54/16,384, F6 40/16,384, and F7
64/16,384.

The frozen D124 rule numbers the drop mask over records sorted by opaque key.
The primary checker maps each sorted position back to its original recipe
ordinal before deriving the dropped tick. A second standalone checker,
[`scripts/lab002_s30_mask_crosscheck.py`](../../scripts/lab002_s30_mask_crosscheck.py),
independently repeated that mapping directly from the frozen address rule,
without importing the primary checker or any S20 module. It also found the
same 158 mismatches across all 114,688 existing rows. Separately, 86 wire rows
fail the coverage formula using only their own `group_count`, `missing_count`,
and `coverage_milli` values.

The D126 implementation calculates per-tick missingness with
`recipes[i].tick` in original recipe order instead of mapping the sorted mask
indices back to those records. The relevant implementation is preserved at
[`src/lab002_synthetic_s20.py`](../../src/lab002_synthetic_s20.py:380), and the
same line is present in the D126 generation commit. The deterministic corpus
therefore places dropped-record counts on the wrong ticks for affected
episodes. This is an implementation/data validity failure; it does not justify
changing the frozen protocol or repairing/reseeding this corpus in S30.

## Dataset and provenance checks

Independent parsing confirmed 448 DEVELOPMENT episodes × 256 ticks = 114,688
rows. All wire rows use the exact seven-field schema, canonical compact UTF-8
JSON with LF terminators and final LF, allowed numeric bounds, correct tick
order, elapsed-time accounting, and no family, target, split, pair, label, or
future fields. Four canonical files matched their D126/D131 size and SHA-256
pins:

| File | Bytes | SHA-256 | Result |
|---|---:|---|---|
| `contestant/observations.jsonl` | 24,371,638 | `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0` | PASS |
| `contestant/manifest.json` | 59,516 | `92534c18f98ef6368e872e2efee2374b57231ce34342c60a5776afeed2e2d757` | PASS |
| `evaluator/truth-sidecar.jsonl` | 898,894 | `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d` | PASS |
| `evaluator/manifest.json` | 918 | `90ecce83b5c6c30dc849086a0c5d47fa9f5d4a5448d8b01071ffbb36ee4fc6c6` | PASS |

The audit also recomputed all 448 per-episode byte hashes and presentation
order; 448 `(split_namespace, episode_id)` identities are unique and match the
frozen address mapping. The D125 frozen-source set passed 10/10 Git-blob
checks. The D126 generation-time implementation-pin file and its historical
source pins match the committed D126 bytes; current D130 implementation pins
match 5/5. The pinned CPython 3.14.4 executable and Windows runtime match the
generation provenance.

## Reference, roles, pairs, and leakage

| Family | Positive prefix/deadline checks | Decoy + background zero-witness checks | Pair checks | Missingness mismatches |
|---|---:|---:|---:|---:|
| F1 | 16 | 48 | 16 | 0 |
| F2 | 16 | 48 | 16 | 0 |
| F3 | 16 | 48 | 16 | 0 |
| F4 | 16 | 48 | 16 | 0 |
| F5 | 16 | 48 | 16 | 54 |
| F6 | 16 | 48 | 16 | 40 |
| F7 | 16 | 48 | 16 | 64 |
| **Total** | **112** | **336** | **112** | **158** |

The 448 episode roles are 112 positives, 112 paired decoys, and 224 background
negatives, with the frozen 16/16/32 count in every family. The independent
forward-prefix evaluator found each positive's earliest assigned-family
witness and inclusive deadline consistent with evaluator truth; no paired
decoy or background negative had an assigned-family witness. Pair nuisance
checks found 0 mismatches across all 112 target/decoy pairs, including
candidate group/start, record schedules/receipts/drop mask, reconstructed
pair-shared background, group totals, intensity multisets, and missing-count
marginals. F5/F7 also passed all 32 pair tickwise total-count and sorted
intensity-multiset checks while retaining their intended within-group
co-occurrence difference.

The declared one-column threshold audit used only the 112 matched pairs as a
50/50 target/decoy population. Across 820 nuisance scalars, maximum balanced
accuracy was **0.50**, below the frozen 0.55 stop threshold. The 25%-positive
full corpus was not used for this threshold.

## Split custody and isolation

Only DEVELOPMENT files were present in the canonical corpus directory. The
manifest matches the frozen local DEV address and seed. The plan declares the
two future locked batches, but no locked seeds, secrets, episodes, or outcomes
were generated or inspected. `contestant/` contains only its pinned manifest
and observation stream; the evaluator sidecar remains under `evaluator/`, and
the current environment contains no evaluator-path entry. A pre-existing
`evaluator/build-report.json` remains evaluator-side; its SHA-256 and bounded
key check are recorded in `measurements.json`. D128/D130/D131 AppContainer
isolation evidence was reused; no production isolation code changed and no
truth was copied into contestant-visible validation artifacts.

## Boundary checks and exact next action

The independent boundary/fail-closed vectors passed 20/20, and the standalone
S30 validator tests passed 6/6. They cover all seven family predicates,
inclusive/exclusive thresholds, canonical JSONL, duplicate keys, missing final
LF, row bounds, extra fields, boolean-as-integer rejection, and the paired
50/50 balanced-accuracy calculation.

The local DEV corpus and Protocol V1 must remain unchanged. A separately
authorized, versioned return through the state machine is required before any
S20 generator correction or replacement corpus. After that return is formally
recorded, repeat implementation review and S30 validation against the resulting
evidence. No S40 transition is implied by this report.

## Machine evidence

- `manifests/d133-s30-validation/measurements.json`
- `manifests/d133-s30-validation/tests.json`
- `manifests/d133-s30-validation/mask-crosscheck.json`
- `manifests/d133-s30-validation/checkpoint.json`
- `journal/2026-10-12-d133-s30-data-validation.md`
- Independent checker: `scripts/lab002_s30_validation.py`
- Second independent mask check: `scripts/lab002_s30_mask_crosscheck.py`
- Boundary tests: `tests/synthetic_attention_s30/test_validation.py`
