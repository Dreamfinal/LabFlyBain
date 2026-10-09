# D-131 — Independent S20 Exit Review of D130

Date: 2026-10-09 (Asia/Bangkok).
Reviewed final D130 commit: `4463392e7063f7818f08c94719c0a21b484c445b`.
Reviewed implementation source commit: `1ac4d80926e02941f804ad44fd3227abaffe779c`.
Prior independent review: D129 at `51c1aa86b26965fa04ab7c856fa496b67a4f6936`.
Frozen authority: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` / D125, unchanged.
Canonical experiment: LAB-002 S20 / EXPERIMENT_LOCKED; A5 S99 archived.

**Verdict: ACCEPT S20 EXIT GATE AS SATISFIED.** R2/R3 are independently
closed. Protocol V1 stays frozen; owner approval and an explicit S20->S30
state transition are still separate and PENDING. D131 does not enter S30.

## 1. Scope and integrity

Read AGENTS.md startup and D125 freeze/state requirements, D129 review,
D130 code/test changes, report/journal/checkpoint, D128 historical
evidence and exact corpus manifests. Fetched Git and verified at start
that HEAD == origin/main == exact D130 final commit with a clean tracked
worktree. Unrelated pre-existing untracked assets were untouched.

D130 changes are narrowly versioned: historical committed Git-blob pin
erratum, AppContainer test-fixture canaries, Git-clean implementation
pin writer/EOL test, evidence and state pointer. It does NOT mutate the
frozen D124 Protocol V1, D125 freeze manifest, D128 production
AppContainer isolation source, generator, encoder or evaluator algorithms.

Independent D130 checkpoint audit against exact committed Git blobs:
**10/10** pinned paths match size, SHA-256 and blob SHA-1. D130
DECISIONS remains a strict append-only extension of D129.

## 2. R2 — D128 documentary pin erratum accepted

Independently fetched each of the TEN historical D128 artifact blobs
from `ef313b29107a4dcf65dfef9dff8c206d6200a3d7`; independently
recomputed byte sizes, SHA-256 and Git blob object IDs:
**10/10 corrected pins PASS**. Exactly 8 original D128 claims were
already correct. The only 2 superseded claims are:
- D128 report: 6635 committed LF bytes, SHA-256
  `a9f61aa17f55b2e54a53805463262a030e6b5f90a06aa50238e3eee05098f29b`.
- D128 journal: 3886 committed LF bytes, SHA-256
  `3896634e700d88f5e821c905097c920405aab42ce593653978078d301ed76822`.

The historical D128 checkpoint/artifacts remain unchanged. No scientific
rules or AppContainer safety claims depended on the CRLF bookkeeping error.
**R2 CLOSED.**

## 3. R3 — independently reproduced clean-checkout Gate 1

Created a SEPARATE temporary detached Git worktree at FINAL reviewed
commit `4463392e7063f7818f08c94719c0a21b484c445b` (not merely at
D130's earlier implementation commit). Confirmed the worktree contained
NO DEVELOPMENT corpus directory and NO tracked DEV corpus files.

Executed the ACTUAL `py -3.14 scripts/lab002_s20.py gate1`
equivalent using the same CPython 3.14 interpreter before generating
any corpus. It passed:
- S20 implementation tests **14/14**, including D130 EOL regression;
- D128 real Windows AppContainer adversarial isolation **7/7**;
- D124 frozen contract tests **22/22**;
- D125 source blob pins **10/10**.

Using the actual resulting Gate 1 evidence, then called the
production `write_implementation_pins()` and
`verify_implementation_pins()`. The generated implementation pin JSON
matched the current committed Git blob **byte-for-byte** (2247 bytes).
The DEV corpus directory was absent both before and after Gate 1 and
pinning. The temporary worktree was removed in a finally block.
The owner's accepted local corpus was neither moved nor rewritten.

D128 tests now create and verify temporary synthetic protected canary
files BEFORE the AppContainer children launch, do not depend on the
existing DEV files, require genuine denied reads/invalid inherited
handles, and clean up the canaries. They still exercise AppContainer
file isolation, private state, quota, IPC ordering and CPU/RSS ceilings
without changing production sandbox implementation.

**R3 CLOSED.**

## 4. Overall reproducibility and interpretation

Independent fresh inherited regressions on the canonical checkout:
D122 16/16, D120 9/9, D118 3/3, D108 mechanics 13/13,
social radar 89/89 = **130/130**.
Combine these with the clean-checkout Gate 1's 14 S20, 7 D128 and
22 D124 tests: **173/173 unique tests PASS**.

D125 frozen source pins 10/10 PASS.
D130 implementation pins 5/5 exact committed Git blob bytes PASS.
The four accepted local DEVELOPMENT corpus artifacts/manifest hashes
and byte sizes remain 4/4 exact. Fresh `verify-dev` rebuilt and
verified 448 episodes / 114,688 rows with unchanged hashes:
- visible tape `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`;
- evaluator truth `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`.

S20 now has a reproducible source/schema, deterministic DEV tape and
sidecar, a verified AppContainer isolation path and a clean-bootstrap
conformance gate. These are synthetic engineering results, NOT
evidence that a Fly-inspired contestant outperforms Code, NOT a
real-social-news result and NOT permission to access D099/D100 or
FlyWire. No contestant has been implemented/tuned for this experiment;
locked score evaluation remains unopened.

## 5. Independent disposition and next state gate

**ACCEPT S20 EXIT; NO remaining material S20 blocker from D129 R2/R3.**
No additional Codex S20 patch is recommended.

D131 documents independent readiness only; it is NOT an owner's
decision. Canonical state remains **S20 / EXPERIMENT_LOCKED /
Protocol V1 FROZEN**. A5 remains **S99 archived** and S30 CLOSED.

**Exact next:** Present this independent acceptance to the owner for
a separate explicit S20-exit authorization and transition to S30.
If approved, record the owner decision and S20->S30 transition in a
new checkpoint. S30 may validate frozen DEV data labels, roles,
splits, leakage and independent reference quality; do NOT yet tune
Code/Fly policies or access locked outcomes.
