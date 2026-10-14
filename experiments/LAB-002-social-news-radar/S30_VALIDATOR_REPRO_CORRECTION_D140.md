# D-140 — S30 validator clean-checkout reproducibility correction

Date: 2026-10-14 (Asia/Bangkok)
State: S30 / DATA_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Authority: D139 independent review blocker

## Result

**S30 EXIT CANDIDATE restored after closing the D139 validator
reproducibility blocker.**

D140 changes validation tooling/evidence only. No corpus byte, scientific
source, implementation pin, seed, split rule, contestant code, locked data or
benchmark changed.

## D139 blocker

D139 proved that the D138 broad validator compared committed Git blob bytes
directly to raw checkout bytes. In a clean Windows worktree, two pinned text
files checkout as CRLF while their committed blobs are LF, causing
`IMPLEMENTATION_WORKTREE_BYTES_MISMATCH` despite identical Git-clean content.

## Correction

The D140 validator replaces raw byte equality with path-aware Git-clean hashing:

`git hash-object --path=<path> --stdin`

The resulting blob id must equal the pinned `git_blob_sha1`. This preserves
exact pin semantics while respecting the repository's Git attributes and
checkout EOL representation.
No data-quality/reference rule changed. The exact D138 -> D140 validator diff
is preserved as `validator-repro-fix.diff`.

A dedicated EOL regression distinguishes:
- paths with `text: unset` (`-text`): exact raw/blob semantics;
- text-normalized paths: both LF and CRLF representations must clean-hash to
  the same pinned Git blob.

All five implementation-pinned files pass. The two D139-problem files pass
both LF and CRLF variants.

## Canonical rerun

Corrected D140 broad validator:
- verdict: S30 EXIT CANDIDATE;
- failure reasons: 0;
- 448 episodes / 114,688 rows;
- 112/112 matched pairs;
- pair mismatches: 0;
- maximum one-column nuisance balanced accuracy: 0.50 <= 0.55;
- missingness/coverage mismatches: 0;
- 20/20 boundary vectors;
- 10/10 frozen source pins;
- 5/5 current implementation pins.

Canonical EOL regression: PASS.
Canonical independent truth/pair cross-check: PASS.
Canonical S30 unit tests: 6/6 PASS.
## Clean committed-worktree rerun

The correction source was committed first at `6b6d59b`. A fresh detached
worktree at that exact commit received an exact copy of the canonical corrected
DEVELOPMENT corpus for read-only validation.

From that clean worktree:
- corrected broad validator: S30 EXIT CANDIDATE;
- failure reasons: 0;
- EOL regression: PASS;
- truth/pair cross-check: PASS;
- S30 unit tests: 6/6 PASS;
- Git status after review: clean.

Canonical and clean-worktree broad measurements are semantically identical.
Canonical and clean EOL-regression outputs are semantically identical.
Canonical and clean truth/pair outputs are semantically identical.

## Independent mask check and no-write guarantee

The unchanged D133 standalone mask checker again reports:
- mask-position-to-tick mismatches: 0;
- wire-internal coverage mismatches: 0.

After all D140 validation runs, all five canonical DEVELOPMENT file byte counts
and SHA-256 values remain exactly D135/D136/D138.

## Disposition

D139's validation-tool reproducibility blocker is closed.

D140 returns a fresh **S30 EXIT CANDIDATE**. This is not S30 exit acceptance
and does not open S40.

Exact next: fresh independent S30 exit review of D140 evidence. If accepted,
request a separate owner S30 -> S40 decision.
