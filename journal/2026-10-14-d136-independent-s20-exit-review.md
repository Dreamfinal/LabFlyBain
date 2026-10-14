# D-136 — Independent S20 exit review

Date: 2026-10-14 (Asia/Bangkok)
Reviewed state: S20 / EXPERIMENT_LOCKED
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Intent

Review D134-D135 adversarially without accepting the prior assistant's claims at
face value. Do not change scientific source, protocol, corpus, contestants, or
lifecycle state during the review.

## Baseline

Review started on `main == origin/main` after the documentation cleanup.
Source/test/data logic under LAB-002 was unchanged from D135 commit `6160542`.
Unrelated pre-existing untracked `docs/`, `third_party/`, `translations/`
and two historical journal files were preserved and left unstaged.

## Fresh execution

Canonical-tree Gate 1 passed:
- S20 implementation 15/15
- D128 AppContainer isolation 7/7
- D124 frozen contract 22/22
- frozen source pins 10/10

Inherited regressions passed 130/130:
D122 16, D120 9, D118 3, D108 13, social_radar 89.
Fresh `verify-dev` regenerated the expected DEVELOPMENT bytes and matched
448 episodes / 114,688 rows with observation SHA
`2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
and truth SHA
`09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`.

A clean detached worktree at exact D135 commit `6160542`, containing no local
DEV corpus, passed the same Gate 1 and remained Git-clean afterward. The
worktree was removed after review.

A fresh temporary `generate-dev` run outside the repository reproduced the
canonical observations, contestant manifest, truth-sidecar, and evaluator
manifest byte-for-byte. The build report was identical after excluding only
absolute output-path fields. Temporary review outputs were deleted.

## Independent reviewer checks

Two temporary reviewer scripts were authored outside the repository and did
not import the S20 generator, D135 regression, or D133 checker.

The first reconstructed frozen opaque recipe keys and mask-position-to-tick
mapping directly from the frozen formulas. Across all 114,688 rows it found:
- 0 invalid drop indices
- 0 mask/tick mismatches
- 0 coverage mismatches
- exactly 158 old/new row changes
- only `missing_count` and `coverage_milli` changed
- 0 stable sidecar identity/role/address/target/drop/background mismatches
Only 18 sidecars changed, and the only changed audit subfield was
`audit.sorted_missing_counts`. Preserved D126 observations/truth and all
three manifest/report hashes matched D133 historical pins.

The second reviewer script checked every current observation row for canonical
JSON, exact seven-field schema, bounds, tick order, per-episode hashes,
presentation order, role counts, unique IDs/addresses and manifest/provenance
pins. All error counters were zero.

## Findings

P1 — PROCESS_NON_BLOCKING:
Candidate fix commit `38b5823` was developed on an isolated branch before the
owner authorized D134 while canonical state was still S30. Canonical main,
implementation pins and corpus were not changed before D134, and canonical
integration/generation occurred after the S20 return. Record this as a process
deviation and do not repeat it; it does not invalidate D135 technical evidence.

P2 — REPO_HYGIENE_NON_BLOCKING:
`tests/test_raw_news_signal_arena_v4.py` is stale and fails because it expects
D-049 in canonical `current_state.md`. The repository entered D136 at D135,
so this is unrelated historical test drift, not a LAB-002 S20 gate failure.
Retire or rewrite it only in a separate cleanup checkpoint.

## Verdict

**ACCEPT S20 EXIT GATE SATISFIED. OWNER TRANSITION PENDING.**

No full S30 exit validation, Code/Fly tuning, locked LAB-002 generation,
benchmark, real social processing, FlyWire work, or A5 work was performed.
## Exact next

Ask the owner for a separate explicit decision to accept D136 and reopen
S30 / DATA_READY. If approved, record a separate state-transition checkpoint,
then rerun full independent S30 data validation against the corrected D135
DEVELOPMENT corpus. Do not open S30 or S40 automatically.
