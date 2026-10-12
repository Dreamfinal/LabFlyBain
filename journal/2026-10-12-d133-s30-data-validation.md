# D-133 — Independent S30 DEVELOPMENT data validation

Date: 2026-10-12 (Asia/Bangkok)
Repository: `Dreamfinal/LabFlyBain`
Starting `main` / `origin/main`: `11f64f1c5b411835ff07c538c58c0eccca50b6d7`
Protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1`, FROZEN

## Intent and scope

Run S30 data/reference QA on the existing local-only 448-episode DEVELOPMENT
corpus. Preserve the four pinned payload/manifest bytes, frozen Protocol V1,
accepted S20 evidence, A5 S99, and the unrelated pre-existing untracked
`docs/`, `third_party/`, `translations/`, and older journal files. No Code/Fly
policy or benchmark work, locked material, social content, FlyWire, or A5
retuning was performed.

The requested Serena and RDC connector calls returned `Session terminated`.
Repository inspection and verification therefore used PowerShell CLI and the
pinned CPython 3.14.4 executable; no GUI work was needed.

## Independent method

Added `scripts/lab002_s30_validation.py`, which does not import the S20
generator/encoder/evaluator. It independently parses canonical JSONL, checks
wire bounds/order and per-episode hashes, recomputes D125 source and D126
generation-time pins from exact Git blobs, checks current D130 implementation
pins, reconstructs the frozen PRNG identity/presentation mapping and role
addresses, evaluates the seven causal prefix rules, reconstructs each recipe
drop-mask's role-specific tick mapping and seeded background fingerprint, and
reproduces the paired 50/50 threshold audit.

All validation outputs are aggregate or refer to contestant stream row
ordinals. The report does not contain evaluator IDs, per-episode hidden labels,
or truth rows. The existing local corpus was read only.

## Findings

- Four canonical corpus file sizes and SHA-256 values: 4/4 match D126/D131.
- D125 frozen-source Git blob pins: 10/10 match.
- D126 generation-time implementation pin and source bytes: match the D126
  commit and corpus provenance; current D130 implementation pins: 5/5 match.
- Corpus dimensions: 448 episodes × 256 ticks = 114,688 rows; all 448
  per-episode hashes, identities, role addresses and presentation order match.
- Roles: 112 positive, 112 paired decoy, 224 background negatives; each of
  seven families has 16/16/32.
- Earliest causal witness/deadline checks: 112/112 positives; zero assigned
  family witnesses across 112 decoys and 224 background negatives.
- Target/decoy nuisance checks: 112/112 pass; F5/F7 tickwise total-count and
  sorted-intensity checks: 32/32 pass.
- One-column nuisance BA: 820 scalars, 50/50 paired population, maximum 0.50
  (frozen stop threshold 0.55).
- Boundary/fail-closed vectors: 20/20 pass. Standalone unittest suite: 6/6
  pass.
- Split: DEVELOPMENT only. The two predeclared locked batches remain unopened;
  none were generated or inspected. Contestant output contains only its
  manifest and observation stream. D128/D130/D131 AppContainer isolation
  evidence is reused.

**Blocking finding:** 158 wire rows fail frozen per-tick missingness/coverage
accounting: 158 `missing_count` mismatches and 158 `coverage_milli`
mismatches; received group counts match the reconstructed scheduled counts on
all rows. Mismatches are F1=0, F2=0, F3=0, F4=0, F5=54, F6=40, F7=64 (each
family has 16,384 rows).

Minimal exact counterexample: contestant presentation ordinal 0 / flattened
row 62 / tick 62. Frozen reconstruction yields scheduled=2, dropped=0,
received=2; wire has `missing_count=1` and `coverage_milli=500`, while the
frozen values are 0 and 1000. At flattened row 67 / tick 67, scheduled=2 and
dropped=1; wire has missing=0 and coverage=1000, while frozen values are 1
and 500.

The frozen D124 drop-mask indices refer to records sorted by opaque key. The
D126 generator at `src/lab002_synthetic_s20.py:380` counts dropped ticks using
`recipes[i].tick` from the original recipe list, without mapping those sorted
indices back to original record indices. This deterministically places
missingness on wrong ticks when those orders differ. The S20 source and local
DEV bytes were not edited or regenerated.

To resolve an independent-review concern about the mask mapping, a second
standalone implementation in `scripts/lab002_s30_mask_crosscheck.py` rebuilt
the D124 address and recipe-index mapping directly from the frozen rules. It
does not import the primary checker or any S20 module and reads the existing
DEV streams only. It independently found the same 158 sorted-mask-to-tick
mismatches. It also found 86 rows where the wire's own reported received,
missing and coverage fields violate the coverage formula without using
sidecar-derived schedule counts.

## Disposition and next action

`S30 BLOCKED`; S30 exit remains unmet; S40 remains closed. No DECISIONS entry
was added because this is a validation finding, not an owner decision. A
separately authorized, versioned state-machine return is needed before changing
S20 generator code or generating any replacement data. Preserve this corpus
and wait for that formal return; then request fresh implementation review and
rerun S30 QA.

## Artifacts

- `experiments/LAB-002-social-news-radar/S30_DATA_VALIDATION_D133.md`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/measurements.json`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/mask-crosscheck.json`
- `scripts/lab002_s30_validation.py`
- `scripts/lab002_s30_mask_crosscheck.py`
- `tests/synthetic_attention_s30/test_validation.py`
- `current_state.md`
