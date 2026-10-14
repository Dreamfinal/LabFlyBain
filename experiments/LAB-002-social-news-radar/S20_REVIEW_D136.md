# D-136 — Independent S20 exit review of D134-D135

Date: 2026-10-14 (Asia/Bangkok)
State reviewed: S20 / EXPERIMENT_LOCKED
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Reviewed D134 transition commit: `29104ba2aa65442aa481aa66e70deb89e012df47`
Reviewed D135 evidence commit: `6160542`

## Verdict

**ACCEPT — S20 exit gate is technically satisfied.**

D135's bounded missingness/coverage correction is consistent with the frozen
D124 rule, the replacement DEVELOPMENT corpus is reproducible, and fresh
independent checks found no remaining mask-position-to-tick or coverage
mismatch. This review does not transition the project to S30.

LAB-002 remains S20 / EXPERIMENT_LOCKED until the owner makes a separate
explicit decision to reopen S30. S40 and later states remain closed.

## Review stance

The review treated D135 claims as untrusted until independently reproduced.
The committed D135 report/checkpoint were used as hypotheses and pointers,
not as proof. No scientific source, protocol, seed, corpus, contestant code,
or lifecycle state was changed during the review.
## Frozen-rule and patch review

The frozen D124 generator spec defines the drop mask over recipe records sorted
by opaque key and states that each dropped recipe record increments
`missing_count` at that record's tick. Frozen Protocol V1 defines
`missing_count = scheduled - received` and
`coverage_milli = floor(1000*received/scheduled)`, with 1000 for zero
scheduled records.

The D135 source fix is narrowly scoped: the received event path was already
using opaque-key-sorted recipes; the patch caches that same sorted sequence and
uses it when mapping dropped mask positions back to ticks. No mask algorithm,
seed, address rule, recipe, witness predicate, role, or contestant logic was
changed. The dedicated regression was added after the source defect was known.

Git confirms no LAB-002 source/test/data logic changed after D135 through the
review baseline.

## Fresh executable evidence

Fresh Gate 1 on the canonical working tree:
- S20 implementation/conformance: 15/15 PASS
- D128 Windows AppContainer isolation: 7/7 PASS
- frozen D124 contract: 22/22 PASS
- D125 frozen source pins: 10/10 PASS

The same Gate 1 was then rerun from a clean detached worktree at exact D135
commit `6160542`. That worktree had no
`data/processed/lab002_s20_dev` corpus, passed the same 15+7+22 tests and
10/10 frozen pins, and remained Git-clean afterward. This rules out a hidden
dependency on the owner's local DEV corpus for Gate 1.
Fresh inherited regressions also pass:
D122 16/16 + D120 9/9 + D118 3/3 + D108 13/13 +
social_radar 89/89 = **130/130 PASS**.

Fresh `verify-dev` under pinned CPython 3.14.4 reconstructed the complete
DEVELOPMENT set and matched the existing bytes:
- 448 episodes
- 114,688 rows
- observations SHA-256
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`
- truth-sidecar SHA-256
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`

A fresh temporary `generate-dev` build was also produced outside the
repository. Its observations, contestant manifest, truth-sidecar and evaluator
manifest were byte-identical to the canonical corpus. Its build report was
identical after ignoring only the expected absolute output-path fields.
Generation independently reported 448 unique episode IDs, 112 pair checks,
112/112 positive witnesses, and maximum one-column nuisance balanced accuracy
0.50.

## Independent non-importing data checks

A new temporary reviewer script was written outside the repository and did not
import the S20 generator, D135 regression, or D133 S30 checker. It reconstructed
the frozen addressed opaque keys and recipe tick offsets directly from the
frozen formulas, then checked all 114,688 rows.

Result:
- invalid drop indices: 0
- sorted-mask-position-to-tick mismatches: 0
- coverage formula mismatches: 0
- family mismatch counts: all 0
The same independent script compared preserved D126 against corrected D135:
- changed observation rows: exactly 158
- `missing_count` changes: 158
- `coverage_milli` changes: 158
- all other observation fields changed: 0
- sidecar records changed: 18
- stable sidecar identity/role/address/target/drop-mask/background fields changed: 0
- the only changed audit subfield is `audit.sorted_missing_counts`

All five preserved D126 file byte counts and SHA-256 values match the D133
historical evidence, including observations, contestant manifest,
truth-sidecar, evaluator manifest and build report.

A separate independent schema/provenance pass checked every current wire row:
canonical LF JSON, exact seven-field schema, integer/bounds rules, tick order,
448 per-episode byte/hash entries, 448 unique episode IDs and addresses,
presentation-order hash, role counts, manifest bytes/hashes, generator pin and
implementation-pin provenance. All checks returned zero errors.

## Findings that are not hidden

### P1 — Pre-authorization candidate source work

Before D134 owner approval, the missingness fix was already developed and
tested on a separate worktree/branch (candidate commit `38b5823`) while the
canonical lifecycle was still blocked S30. Canonical `main`, implementation
pins and DEV corpus were not modified before D134; D134 was committed before
the candidate was integrated into canonical history.

This is a **lifecycle/process deviation** from a strict reading of S30's
no-source-repair boundary. It is not a technical data-validity blocker for
D135 because canonical integration, pinning, corpus generation and all accepted
evidence occurred only after the explicit D134 return to S20. Do not repeat
this pattern: future repair implementation should begin only after the state
transition authority is recorded.
### P2 — Stale historical repository test

`tests/test_raw_news_signal_arena_v4.py` currently fails because it asserts
that canonical `current_state.md` must contain D-049. The repository was
already at D135 before this review, so that assertion is historical/stale and
is not part of the LAB-002 S20 gate or D135 regression set.

This is a repository-hygiene issue, not evidence against the corrected LAB-002
dataset. It should be retired or rewritten in a separate cleanup checkpoint
rather than silently included as a current lifecycle gate.

## Scope boundary

No full S30 exit validation was performed here; that belongs after a separate
owner decision reopens S30. No Code/Fly policy implementation or tuning,
locked LAB-002 data generation, benchmark, real social-content processing,
FlyWire work, or A5 change occurred.

Historical holdout directories from older experiments exist elsewhere under
`data/processed`; the LAB-002 synthetic path reviewed here contains only the
corrected DEVELOPMENT corpus and the preserved invalid D126 DEVELOPMENT corpus.

## Exact next

Ask the owner for an explicit decision on whether to accept this D136
independent S20 exit review and reopen S30 / DATA_READY. If approved, create a
separate state-transition checkpoint and rerun full independent S30 data
validation against the corrected D135 corpus. Do not enter S30 or S40
automatically.
