# D-134 — Owner authorizes return S30 -> S20 for D133 repair

Date: 2026-10-13 (Asia/Bangkok).
Repository baseline: 8fb64258238fb345308785686bb0614462943d21.
LAB-002 protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN.
A5: S99 ARCHIVED, unchanged.

## Owner action and authority

D133 independently blocked S30 after finding 158 per-tick
`missing_count` / `coverage_milli` mismatches in the pinned D126
DEVELOPMENT corpus. The defect is implementation/data validity:
drop-mask positions are defined over recipe records sorted by opaque key,
while D126 maps those positions to ticks through original recipe order.

After the assistant explained the proposed bounded state-machine return
and explicitly asked for approval to return S30 -> S20 and repair D133,
the owner replied `อนุมัติ` on 2026-10-13. This is explicit authority
to close the blocked S30 workstream and reopen S20 only for the D133
implementation/data correction path.

Protocol V1, D124 normative bytes, master seed, split/address rules,
role counts, isolation design and later-stage restrictions remain frozen.
This does not authorize S40, Code/Fly implementation or tuning, locked
generation, benchmark execution, real social content, FlyWire or A5 work.
## Transition-only evidence

At transition start, HEAD and origin/main both equal
8fb64258238fb345308785686bb0614462943d21. Existing unrelated untracked
docs/, translations/, third_party/ and two historical journal files were
preserved and left unstaged.

Before this authorization, a candidate repair was developed only in a
separate worktree/branch and was not merged into canonical history.
Candidate commit 38b5823 changes the mask-position-to-tick mapping to use
the same opaque-key-sorted recipe order as masking. Its dedicated
regression failed on the original implementation at F5 family index 4,
episode 0, then passed after the candidate repair. Candidate verification
also passed 15/15 S20 implementation tests, 22/22 D124 contract tests,
6/6 S30 validator unit tests, py_compile and git diff --check.

Those candidate results are preflight evidence only. D134 itself is a
state transition checkpoint: no generator source, implementation pins or
DEVELOPMENT corpus bytes are changed before this checkpoint is committed.

## State change

Sole active LAB-002 transitions from blocked
**S30 / DATA_READY -> S20 / EXPERIMENT_LOCKED**.

The invalid D126 corpus remains historical D133 evidence and must be
preserved before a canonical replacement is generated. S30 and S40 are
closed. Fresh S20 evidence and independent S20 exit review are required
before any later owner decision to reopen S30.
## Exact next

1. Commit this D134 transition checkpoint before source integration.
2. Integrate only the bounded missingness mapping repair.
3. Run S20 Gate 1 and refresh implementation pins from committed bytes.
4. Preserve the D126 invalid DEV corpus as historical evidence.
5. Generate a replacement DEVELOPMENT corpus under unchanged frozen rules.
6. Verify deterministic regeneration and run targeted D133/S30 checks.
7. Record a new S20 correction candidate and stop for independent review.

No automatic S20 -> S30 transition is authorized by D134.
