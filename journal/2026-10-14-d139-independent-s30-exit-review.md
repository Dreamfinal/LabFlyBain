# D-139 — Independent S30 exit review work log

Date: 2026-10-14 (Asia/Bangkok)
Reviewed commit: `1d581fc`
State: S30 / DATA_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Intent

Independently review D138 S30 EXIT CANDIDATE before any owner transition.
Treat D138 evidence as untrusted until reproduced from the committed checkpoint.

## Clean worktree review

Created detached worktree at exact D138 commit `1d581fc`. Copied the corrected
DEVELOPMENT corpus into that worktree for read-only review.

Fresh results:
- D138 truth/pair cross-check: PASS;
- S30 validator unit tests: 6/6 PASS;
- D138 broad validator: FAIL / S30 BLOCKED with
  `IMPLEMENTATION_WORKTREE_BYTES_MISMATCH`.

The worktree remained Git-clean.

## Diagnosis

Compared all five current implementation-pinned files against exact HEAD Git
blobs and clean-checkout bytes.
Three files match directly. Two differ only through Windows CRLF checkout:

`src/lab002_synthetic_isolation.py`:
- blob 38,336 bytes / SHA 079cc1d5...
- clean worktree 39,183 bytes / SHA c36b6ba5...
- 847 CRLF sequences; +847 bytes

`tests/synthetic_attention_d128/test_isolation.py`:
- blob 11,763 bytes / SHA f3c0499d...
- clean worktree 12,000 bytes / SHA ff75d1ad...
- 237 CRLF sequences; +237 bytes

For all five files, CRLF -> LF normalization reproduces the pinned committed
blob bytes exactly.

## Finding

D138's data-quality conclusions are not contradicted by this check. The defect
is in the broad validator's worktree pin comparison: it requires raw worktree
bytes to equal Git blob bytes and therefore depends on checkout EOL format.

Because clean-checkout reproducibility is part of the lab's evidence standard,
D139 blocks D138 S30 exit acceptance until the validator evidence path is
corrected and rerun.

## Disposition

State remains S30 / DATA_READY. S40 remains closed.

Exact next: separate S30 validation-tool reproducibility correction. Preserve
D138 evidence, fix only the validator's worktree pin verification using
Git-clean/path-aware normalization, add LF/CRLF regression coverage, rerun on
canonical and clean detached worktrees, and return fresh S30 candidate evidence.
