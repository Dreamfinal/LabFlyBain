# D-139 — Independent review of D138 S30 exit candidate

Date: 2026-10-14 (Asia/Bangkok)
State: S30 / DATA_READY
Reviewed commit: `1d581fc`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**BLOCK D138 S30 exit acceptance pending validation-tool reproducibility repair.**

D139 did not find a new corpus/data defect. It found that the committed D138
broad validator is not reproducible from a clean Windows checkout because it
compares raw worktree text bytes directly to pinned Git blob bytes.

This review does not open S40 and does not authorize any data/source repair.

## Fresh clean-checkout reproduction

A detached clean worktree was created at exact D138 commit `1d581fc`.
The corrected canonical DEVELOPMENT corpus was copied into the worktree for
read-only validation.

From that clean worktree:
- committed D138 truth/pair cross-check: PASS;
- S30 validator unit suite: 6/6 PASS;
- committed D138 broad validator: **BLOCKED** with
  `IMPLEMENTATION_WORKTREE_BYTES_MISMATCH`.

The clean worktree remained Git-clean after the review.
## Root cause

The mismatch is isolated to two pinned text files whose committed blobs are LF
but whose clean Windows checkout bytes are CRLF:

- `src/lab002_synthetic_isolation.py`
  - Git blob: 38,336 bytes
  - clean worktree: 39,183 bytes
  - CRLF count: 847
  - delta: +847 bytes
- `tests/synthetic_attention_d128/test_isolation.py`
  - Git blob: 11,763 bytes
  - clean worktree: 12,000 bytes
  - CRLF count: 237
  - delta: +237 bytes

The other three implementation-pinned files match raw worktree bytes directly.

For all five pinned files, replacing CRLF with LF in the clean-checkout bytes
reproduces the committed Git blob bytes exactly. This is an EOL checkout
representation issue, not source-content drift.

## Why this blocks exit acceptance

D138 correctly preserved a broad validator snapshot and claimed the evidence
was reproducible. However, that snapshot includes this check:

> committed Git blob bytes == raw worktree bytes

That condition is checkout-dependent on Windows and therefore fails in a fresh
clean worktree even when Git-clean source content is exactly pinned.
The project previously treated this class of EOL pin issue as a reproducibility
finding (D129/D130). Applying the same standard here, D139 cannot accept the
D138 S30 exit evidence while the committed validation tool is clean-checkout
fragile.

This finding does **not** reverse the data-quality results already corroborated
by the independent truth/pair and mask checks. It means the broad validation
evidence path must be corrected and rerun before S30 exit can be accepted.

## Required correction

Stay S30 / DATA_READY. In a separate validation-tool correction checkpoint:

1. preserve D138 evidence unchanged as historical candidate evidence;
2. create a versioned validator correction that verifies worktree files through
   Git-clean/path-aware blob normalization rather than raw checkout bytes;
3. add regression coverage proving LF and CRLF checkout representations map to
   the same pinned Git blob;
4. rerun the corrected broad validation on canonical data;
5. rerun it from a fresh clean detached worktree;
6. return new S30 exit candidate evidence for another independent review.

No corpus regeneration, source repair, seed/split change, contestant work,
locked LAB-002 data, benchmark, real social content, FlyWire or A5 work is
authorized by D139.

## Evidence

- `manifests/d139-independent-s30-exit-review/clean-worktree-rerun.json`
- `manifests/d139-independent-s30-exit-review/eol-diagnostic.json`
