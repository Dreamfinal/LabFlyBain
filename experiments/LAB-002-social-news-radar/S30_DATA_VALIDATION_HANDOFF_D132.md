# LAB-002 — S30 DATA_READY / Independent Data-Validation Handoff (D132)

Date: 2026-10-10, Asia/Bangkok
Repository: Dreamfinal/LabFlyBain
S20 exit: **OWNER APPROVED** in D132 after independent D131 ACCEPT.
Canonical phase: **S30 / DATA_READY**, open for validation; **S30 exit NOT MET**.
Active protocol: `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` FROZEN.
A5: S99 ARCHIVED unchanged.

## Startup / authoritative sources

Start with `AGENTS.md` and its mandatory sequence, NOT this handoff
as a substitute for the current repository state. Confirm
`main == origin/main` and review `current_state.md`, `ROADMAP.md`,
`STATE_MACHINE.md`, `LAB_CHARTER.md`, append-only `DECISIONS.md`,
`HANDOFF_PROTOCOL.md`, and D125/D126/D128/D130/D131/D132
checkpoints and journals. Use Rex Desktop Bridge with Serena for
repository/code work, RDC/CLI for Windows/Git/test/file verification,
GUI only if structured execution cannot do the task.

Runtime note: the CPython 3.14.4 executable under
`C:\Users\Topkisser\AppData\Local\Python\pythoncore-3.14-64\python.exe`
worked at D132 entry; the WindowsApps `py` launcher intermittently
returned `Access is denied` during a document-check command. If
encountered, use the existing pinned interpreter directly instead of
changing OS permissions or weakening AppContainer security.

**Frozen protocol source of truth:**
`experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json`.
The D124 source blobs pinned there define data construction, target
semantics, pair balance, scoring and leakage audit. Do not rewrite
frozen source in response to QA findings.

**S20 acceptance source of truth:**
`experiments/LAB-002-social-news-radar/S20_REVIEW_D131.md`
and `manifests/d131-rex-s20-exit-review/checkpoint.json`, plus D132
owner state-transition checkpoint. D131 independently established
S20_EXIT_ACCEPTED with a clean Gate1-before-corpus test.

Preserve unrelated pre-existing untracked `docs/`, `third_party/`,
`translations/`, and older journals. Do NOT stage them.

## S30 work scope — validate the exact DEVELOPMENT data and hidden truth

S30 is a data-quality/reference audit, NOT Code/Fly calibration or a
benchmark. The accepted DEVELOPMENT source consists of **448 synthetic
episodes, each 256 ticks = 114,688 observation rows**. The roles are
112 positive targets, 112 paired decoys and 224 background negatives.
For EACH of seven families there are 16 positives, 16 paired decoys,
32 independent negatives. IDs and pairing are frozen.

The canonical local-only corpus is:
`data/processed/lab002_s20_dev/` (ignored by Git).
The contestant-visible observation stream and evaluator-only truth
sidecar MUST remain segregated. Canonical D126/D131 byte pins:

- contestant/observations.jsonl:
  `cd7b02326586494764bbb95b97ead0aaced687c84a94c11f5d1c21e86cd41ab0`
- contestant/manifest.json:
  `92534c18f98ef6368e872e2efee2374b57231ce34342c60a5776afeed2e2d757`
- evaluator/truth-sidecar.jsonl:
  `a4f676a0265dac7bf56d7d66af2f333b2c0c3ab309c6d8df38b5f052378ab70d`
- evaluator/manifest.json:
  `90ecce83b5c6c30dc849086a0c5d47fa9f5d4a5448d8b01071ffbb36ee4fc6c6`

## Required independent validation work

**1. Provenance, immutability and schema.**
Recompute all four file sizes and SHA-256, implementation/source/runtime
pins and full-corpus/per-episode hashes from existing bytes. Verify all
256 ticks/episode, exact seven wire fields, canonical UTF-8 JSONL/LF,
field bounds/order, coverage/missingness accounting and no future,
target, split, family or label fields on contestant wire. Use
independent parsing rather than trusting checkpoint PASS strings.

**2. Evaluator truth and role integrity.**
Independently check the 448 `(split_namespace, episode_id)` identities
are unique; `family_index`/episode address, role mapping, pair IDs,
hidden target IDs and evaluator-sidecar joins are exact. Validate the
earliest causally sufficient prefix and family deadline per positive,
and zero assigned-family witnesses for decoys/background negatives.
Distinguish target-defined temporal signals from impermissible
metadata shortcuts; never use future data to derive a contestant input.

**3. Pair matching / leakage audit.**
For all 112 positive/decoy pairs verify frozen nuisance equality:
family/group/start, record scheduling/receipts/drops,
pair-shared record-index mask, background, per-group count/intensity,
episode intensity multiset and sorted missing counts. For F5/F7
also verify per-tick total counts and sorted intensity multisets,
while preserving intentionally different within-group co-occurrence.
Reproduce the declared one-column balanced accuracy threshold
against the 50/50 paired-audit population (stop if >0.55); do not
incorrectly apply it to the full 25%-positive population.
Independently test boundary and fail-closed cases.

**4. Split custody / isolation.**
Only DEVELOPMENT is present; verify that manifests correctly
distinguish local DEV address/seed from the frozen future two
locked batches. Do not invent or assert locked-data disjointness
without generated locked evidence. Verify the evaluator sidecar is
not in contestant-visible output or environment. Reuse D128/D130
AppContainer isolation evidence, plus targeted fresh checks only
as necessary; never expose truth through validation artifacts.

**5. S30 QA evidence and stop rules.**
Produce a versioned S30 validation report and machine-readable
measurements, tests and checkpoint with independent recomputed counts,
hashes, per-family tables, pair mismatches, leakage measures and
specific failure reasons. Do NOT modify/correct corpus or change seed
to make QA pass; record deterministic fail-closed invalids and escalate
any frozen-protocol contradiction through the state machine.

## S30 hard boundaries

- No Code-32 implementation or tuning (S40 only).
- No Fly-inspired controller implementation/calibration (S50 only).
- No winner comparison, synthetic quality advantage claim or policy
  benchmarks (S70+ frozen measurement only).
- No locked secret creation, locked episode generation, holdout inspection,
  top-up/replacement, or future-data leakage.
- No raw D099/D100 social posts, Bluesky acquisition, new archive
  search, FlyWire/connectome dependencies, or A5 retuning.
- No Protocol V1/schema/generator/evaluator source changes to
  accommodate failures without formal versioned return.
- No automatic S30 -> S40 transition: independent S30 Exit review
  and a distinct owner decision are required.

## Completion

Return `S30 EXIT CANDIDATE` **only if** every frozen DEV
schema/source/identity/pair/prefix/leakage gate passes and independent
evidence is reproducible. Otherwise return `S30 BLOCKED` with the
minimal exact counterexample and preserve the dataset.

Update `current_state.md`, append `DECISIONS.md` only for durable
decisions, create S30 journal/checkpoint; stage only relevant tracked
files, commit/push to main and verify HEAD == origin/main.

The intent is to certify data/reference quality, NOT to construct
contestants or declare a winner. Preserve S20 accepted evidence and
A5 S99 exactly.
