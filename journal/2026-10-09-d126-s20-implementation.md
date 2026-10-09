# D126 — LAB-002 S20 implementation and DEVELOPMENT corpus

Date: 2026-10-09 (Asia/Bangkok)
Repository: `Dreamfinal/LabFlyBain`
Base: `91e847bd21115353511a5b30f3a4921bce0d5eb7`; initial `main` matched
`origin/main`.

## Intent and scope

Implement the already frozen D124 Protocol V1 generator, shared encoder,
evaluator-only sidecar, and causal replay/harness. Complete Gate 1 before
generating the fixed DEVELOPMENT corpus. Keep A5 archived; do not implement or
run Code/Fly contestants, open locked data, or use real social/FlyWire data.

## Files added

- `src/lab002_synthetic_s20.py` — addressed generator, exact wire encoder and
  validator, prefix evaluator, sidecar joins, scoring, quota and replay.
- `scripts/lab002_s20.py` — frozen-source verification, Gate 1 test runner,
  implementation/runtime pins, DEVELOPMENT generation and deterministic
  verification.
- `tests/synthetic_attention_s20/test_implementation.py` — executable
  conformance checks against pinned vectors and executable rules.
- `experiments/LAB-002-social-news-radar/manifests/s20-implementation/` —
  implementation pins and D126 checkpoint.
- `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D126.md`.

Generated payloads are stored locally under gitignored
`data/processed/lab002_s20_dev/` in separate `contestant/` and `evaluator/`
directories. The two manifests pin their respective corpus streams. No payload
was staged.

## Evidence

- Baseline verification: `HEAD == origin/main ==
  91e847bd21115353511a5b30f3a4921bce0d5eb7`; preexisting untracked `docs/`,
  `third_party/`, `translations/`, and
  `journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved.
- D125 frozen sources: **10/10** Git blob IDs, sizes and SHA-256 values match
  source commit `badde387b315dae7c9f3fed7f7829582e21cb2b6`. D124 files remain
  unchanged. (The working tree applies configured line-ending conversion to
  some old text files; Git blob bytes are the freeze authority.)
- Gate 1: S20 executable conformance **13/13 PASS**; inherited frozen D124
  contract **22/22 PASS**. CPython 3.14.4 and standard-library-only runtime
  inventory, plus the generator, CLI and test hashes, were pinned before Gate
  2 in `manifests/s20-implementation/implementation-pins.json`.
- Gate 2: **448/448** DEVELOPMENT episodes; 112 positive targets, 112 paired
  decoys, and 224 background negatives; 256 rows per episode. All 112 pairs
  pass nuisance matching, unique IDs are 448/448, and maximum measured
  one-column nuisance balanced accuracy is 0.50.
- `py -3.14 scripts/lab002_s20.py verify-dev` reconstructed the corpus and
  matched all 448 per-episode tape hashes, the visible tape, and truth-sidecar
  bytes exactly.
- Fresh suites: S20 13/13; D124 22/22; D122 16/16; D120 9/9; D118 3/3;
  D108 13/13; social radar 89/89. Total **165/165 PASS**.
- `git diff --check` and compile checks passed. Final sync and clean-scope
  checks are recorded in the D126 checkpoint.

## Commands

```powershell
py -3.14 scripts/lab002_s20.py gate1
py -3.14 scripts/lab002_s20.py pin-implementation
py -3.14 scripts/lab002_s20.py generate-dev
py -3.14 scripts/lab002_s20.py verify-dev
py -3.14 -m unittest discover -s tests/synthetic_attention_s20 -q
py -3.14 -m unittest discover -s tests/synthetic_attention_d124 -q
py -3.14 -m unittest discover -s tests/synthetic_attention_d122 -q
py -3.14 -m unittest discover -s tests/synthetic_attention_d120 -q
py -3.14 -m unittest discover -s tests/synthetic_attention_d118 -q
py -3.14 -m unittest discover -s tests/browser_scout_d108 -q
$env:PYTHONPATH="src"; py -3.14 -m unittest discover -s tests/social_radar -q
```

## Disposition and next action

Gate 1 and Gate 2 both pass. The synthetic corpus is reproducible, with visible
observations separate from evaluator-only truth. No locked material or
comparative result exists. Canonical state remains S20; A5 remains S99.

**S20 EXIT CANDIDATE.** Stop for independent Rex/GPT review. Do not advance to
S30 without that separate review and gate decision.
