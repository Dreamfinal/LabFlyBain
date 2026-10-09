# D-129 — Independent Rex/GPT review of D128 S20 AppContainer repair

Date: 2026-10-09 (Asia/Bangkok).
Reviewed commit: ef313b29107a4dcf65dfef9dff8c206d6200a3d7.
Previous independent review: 08acff8b198966efa33a0846ad7cdef8e6ac81ad (D127).
Frozen authority: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1 (D125 exact D124 bytes).
State: LAB-002 S20 / EXPERIMENT_LOCKED / FROZEN. A5 S99 archived.

**Verdict: ACCEPT D128's real Windows AppContainer isolation repair and
unchanged DEV corpus; HOLD S20 EXIT on two narrow reproducibility/evidence
defects.** S30 remains CLOSED. This is NOT a Protocol V1 contradiction,
generator/data failure, or a Code/Fly performance conclusion.

## Verified evidence

- AGENTS mandatory startup; examined current_state, ROADMAP, STATE_MACHINE,
  LAB_CHARTER, DECISIONS, D125 freeze, D127 review, D128 report/journal/
  checkpoint/source/test/implementation pins and Git one-commit diff.
- At startup local main == fetched origin/main == exact D128 SHA;
  tracked tree clean. Historical unrelated untracked assets preserved.
- Fresh independently executed ALL 172 regression tests: D128 isolation 7,
  S20 implementation 13, D124 22, D122 16, D120 9, D118 3,
  D108 mechanics 13 and social-radar 89. Every test PASS.
- Inspected the actual Windows AppContainer process creation and validation:
  CreateProcessW security-capabilities attribute, TokenIsAppContainer +
  package SID verification, suspended launch, job active-process limit,
  one-core affinity, restricted handle inheritance, per-row challenged
  nonce/tick/action IPC, private ledger, monitored CPU/RSS and fail-closed
  abnormal execution. The D128 adversarial scripts executed inside
  AppContainer and denied direct/extended/traversal protected-file reads;
  inherited protected handle and other profile access were denied.
- Frozen D125 source blob/SHA/size pins 10/10 PASS. D128 updated
  implementation pins 5/5 PASS. Unchanged DEVELOPMENT payload/manifest
  files 4/4 exact SHA/byte pins PASS. Fresh verify-dev regenerates
  448 episodes / 114,688 rows and byte-identical visible/truth files.
  No locked data, real contestants, social raw content, FlyWire or A5 change.
- D128 journal/report pin audit: 8/10 committed bytes PASS (see R2).
  DECISIONS committed bytes are append-only; Git diff --check PASS.

**D127 isolation finding R1 is CLOSED in the demonstrated Windows
AppContainer threat model.** A child can receive only its IPC observation
row and cannot simply open the complete future tape or evaluator truth
in the current tested execution environment. This is engineering evidence,
not a general claim of resistance to OS/kernel compromise.

## R2 — D128 checkpoint documentary artifact pins use CRLF worktree bytes

D128 checkpoint "artifact_pins" records 10 committed-file sizes/hashes.
Eight match exact HEAD Git blobs, but TWO do not:

- S20_IMPLEMENTATION_REPORT_D128.md:
  pinned size 6763; committed Git blob 6635 bytes.
- journal/2026-10-09-d128-s20-isolation-repair.md:
  pinned size 3957; committed Git blob 3886 bytes.

Independent byte check found both pinned SHA-256 hashes match the local
CRLF worktree files, not the committed LF Git blobs. Their normalized
LF byte streams are EXACTLY identical to the committed blobs; the
differences are 128 and 71 CRLF-to-LF sequences respectively.
This is a checkpoint evidence/pinning mistake, NOT a scientific
specification or isolation algorithm change.

Fix: re-pin these two entries to exact committed Git blob bytes/SHA-256;
verify ALL historical/current pins against Git, not working-tree bytes.
Preserve D128 historical checkpoint or document a versioned correction
manifest. Do not silently rewrite committed D128 source.

## R3 — D128 Gate 1 tests now REQUIRE a pre-existing DEV corpus

D125 frozen S10/S20 contract requires implementation/hash/fixture
conformance Gate 1 BEFORE creating any experiment corpus.
D128 run_gate1() executes tests/synthetic_attention_d128.
That new suite requires already-existing local-only files from D126:

- test_absolute_alias_and_directory_traversal_reads_are_denied
  ASSERTS contestant/observations.jsonl AND
  evaluator/truth-sidecar.jsonl exist.
- test_inheritable_protected_file_handle_is_not_inherited
  opens the evaluator truth-sidecar as the parent handle canary.

None of these DEV corpus payloads is tracked in Git (git ls-files
data/processed/lab002_s20_dev yields zero paths). On a clean checkout
without copied/generated DEV, the D128 Gate 1 test necessarily fails
before Gate 2 could permissibly generate the corpus. The live
working directory passes only because D126 previously created the data.
This is a reproducibility/bootstrap sequence regression, NOT an
AppContainer access bypass. A clean-room Gate1 -> pin -> Gate2 chain
is currently not demonstrated.

Fix: make D128 adversarial access/handle canaries independent of the
experiment corpus, using temporary supervisor-only protected fixture
files created BEFORE tests and cleaned afterward. The probes must still
prove access DENIED against real protected files via absolute, extended
and traversal paths, and reject inherited parent handles. Optionally
re-run the test with existing DEV corpus as additional evidence, but
do not REQUIRE a prior corpus. Add an explicit fresh-workspace
bootstrap test/gate without altering fixed DEV bytes or protocol rules.

## Recommendation: ONE bounded D130 S20 correction, not a new project phase

1. Correct documentary committed-Git-blob pins (R2).
2. Decouple Gate 1 isolation probes from pre-existing DEV corpus (R3).
3. Preserve D128 AppContainer security design, original D126 DEV corpus,
   D125 frozen Protocol V1, generator/encoder/evaluator algorithms.
4. Refresh affected implementation pin (D128 test hash), Gate 1 tests,
   resource/conformance test evidence and versioned checkpoint; verify
   full 172+ tests, frozen pins and unchanged DEV byte hashes.
5. Return for fresh independent S20 exit decision. No transition to
   S30, no Code/Fly tuning, no locked data or owner approval inferred.

**Disposition:** R1 isolation PASS, DEV reproducibility PASS; D128
checkpoint exact-byte evidence and clean first-build order NO_GO.
LAB-002 stays S20/EXPERIMENT_LOCKED, Protocol V1 FROZEN; A5 S99.
