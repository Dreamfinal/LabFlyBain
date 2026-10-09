# D130 — S20 final reproducibility repair

Date: 2026-10-09 (Asia/Bangkok)
Base: `51c1aa86b26965fa04ab7c856fa496b67a4`
Scope: resolve D129 R2/R3 only; keep LAB-002 at S20 / EXPERIMENT_LOCKED.

## Changes

- Added a versioned D128 pin erratum under `manifests/d130-d128-pin-correction/`. It reads each of the ten artifact blobs from the exact D128 commit with `git cat-file blob`, checks the claimed bytes/SHA-256, and preserves the old D128 checkpoint. Only the D128 report and journal pin entries are superseded.
- Replaced the D128 adversarial test dependence on local DEV files with parent-created temporary synthetic visible/truth canaries. The parent verifies existence and exact bytes before the AppContainer children run. Absolute, extended, traversal and inheritable-handle probes still require actual denied access; file-not-found outcomes do not pass.
- Regenerated `implementation-pins.json` after Gate 1. The D128 test pin is 11,763 bytes / SHA-256 `f3c0499df6f0cea4aa67944eeb83bf8674b5b20dd27df695dfc6939168958066`.
- Added clean-workspace Gate 1 evidence from a separate checkout with no DEV corpus.
- Updated the D130 report, checkpoint, this journal, append-only decision record and `current_state.md`.

No D128 isolation production source, D125 frozen source, generator/evaluator logic, or DEVELOPMENT file was changed. The Gate 1 pin writer now hashes Git-clean source blobs.

## Verification

`py -3.14 scripts/lab002_s20.py pin-implementation` passed Gate 1 and refreshed implementation pins on CPython 3.14.4 / Windows 11 10.0.26200. Gate 1 counts: S20 14/14 (including the D130 EOL regression), D128 7/7, D124 22/22; D125 frozen source pins 10/10.

Inherited suite counts: D122 16/16, D120 9/9, D118 3/3, D108 13/13, social radar 89/89. Existing regression baseline: 172/172 PASS; with the new D130 EOL regression: **173/173 PASS**.

`verify-dev` passed: 448 episodes / 114,688 rows, observation SHA-256 `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`, truth SHA-256 `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`. Independent byte/size/hash checks matched all four stored DEV payload and manifest pins.

D128 R2 audit: all 10 historical paths resolved at commit `ef313b29107a4dcf65dfef9dff8c206d6200a3d7`. Eight original pins match; the two mismatches correct to committed blob sizes 6,635 / 3,886 and SHA-256 `a9f61aa17f55b2e54a53805463262a030e6b5f90a06aa50238e3eee05098f29b` / `3896634e700d88f5e821c905097c920405aab42ce593653978078d301ed76822`. CRLF-to-LF normalization exactly reproduces both committed blobs.

## Clean-workspace proof

A temporary detached Git worktree at source commit `1ac4d80926e02941f804ad44fd3227abaffe779c` had zero tracked files under `data/processed/lab002_s20_dev/` and no local corpus directory before Gate 1. The actual command `python scripts/lab002_s20.py gate1` passed with D125 pins 10/10 and suites 14/14, 7/7 and 22/22, including the new EOL regression. Post-Gate-1 implementation pin generation and verification passed; the generated 2,247-byte pin file matched the tested commit's exact blob at SHA-256 `ea358ebaf7a353016b60d31eb9147576f7f0d8fdf679bf47857fd7cf1cf0a858`. The corpus remained absent after Gate 1 and pinning. The temporary worktree was removed; the owner's canonical DEV corpus was neither moved nor overwritten. The evidence-only final D130 commit does not change the tested source or tests. Exact details are in `manifests/d130-s20-correction/clean-workspace-gate1.json`.

`git diff --check` passed. `DECISIONS.md` retains its exact prior committed-byte prefix with the D130 entry appended. Unrelated untracked `docs/`, `third_party/`, `translations/`, and journal files were not staged.

## Disposition

**S20 EXIT CANDIDATE**, pending fresh independent Rex/GPT review and a separate owner exit decision. S30 remains CLOSED; A5 remains S99 archived. No locked data, contestants, benchmark or raw social material was used.
