# D-140 — S30 validator reproducibility correction work log

Date: 2026-10-14 (Asia/Bangkok)
State: S30 / DATA_READY
Authority: D139 independent review blocker
Protocol V1 remains frozen.

## Intent

Correct only D139's validation-tool clean-checkout EOL dependency. Preserve D138
evidence and all canonical corpus/source/pin bytes. Do not change data-quality
rules or open S40.

## Implementation

Created versioned D140 validator snapshot from the committed D138 snapshot.
The only material validation change replaces raw worktree-byte equality with
Git-clean/path-aware hashing via `git hash-object --path=<path> --stdin`,
then compares the resulting blob id to the pinned `git_blob_sha1`.

D138 -> D140 diff is preserved in
`validator-repro-fix.diff`.

Added `eol_regression.py`:
- `-text` paths retain exact raw/blob semantics;
- text-normalized paths require both LF and CRLF variants to clean-hash to the
  pinned blob.
Canonical pre-commit checks:
- corrected broad validator: S30 EXIT CANDIDATE;
- EOL regression: PASS;
- truth/pair cross-check: PASS.

Correction source was committed separately at `6b6d59b` before clean-worktree
reproduction.

## Clean committed-worktree verification

Created detached worktree at exact `6b6d59b`, copied the canonical corrected
DEVELOPMENT corpus for read-only review, and reran:
- broad validator: S30 EXIT CANDIDATE / no failure reasons;
- EOL regression: PASS;
- truth/pair cross-check: PASS;
- S30 unit tests: 6/6 PASS.

Clean worktree remained Git-clean.

Canonical and clean outputs are semantically identical for broad measurements,
EOL regression and truth/pair cross-check.

## Data unchanged

Unchanged D133 mask checker again returns 0 mask/tick and 0 internal coverage
mismatches. Post-validation canonical hashes remain D135/D136/D138 exactly.
No corpus/source/seed/split/pin bytes changed.

## Disposition

D139 validation-tool reproducibility blocker is closed.
D140 returns **S30 EXIT CANDIDATE** pending fresh independent S30 exit review.
S40 remains closed.
