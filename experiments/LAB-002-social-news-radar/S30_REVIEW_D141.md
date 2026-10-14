# D-141 — Independent acceptance of D140 S30 exit evidence

Date: 2026-10-14 (Asia/Bangkok)
State reviewed: S30 / DATA_READY
Reviewed commit: `7706a62`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**ACCEPT — S30 exit gate is technically satisfied.**

D141 independently reproduced the committed D140 validation-tool correction
and the S30 data-quality evidence from a fresh detached worktree. The D139
clean-checkout blocker is closed and no new material data/reference blocker
was found.

This review does not transition the project to S40. LAB-002 remains
S30 / DATA_READY until a separate explicit owner decision.

## Fresh committed-checkpoint reproduction

A detached clean worktree was created at exact final D140 commit `7706a62`.
The corrected canonical DEVELOPMENT corpus was copied in read-only.

Fresh committed D140 tools returned:
- broad validator: **S30 EXIT CANDIDATE**, failure reasons 0;
- EOL/Git-clean regression: PASS;
- independent truth/pair cross-check: PASS;
- S30 validator unit suite: 6/6 PASS;
- unchanged D133 mask checker: 0 mask/tick and 0 internal coverage mismatches.
The broad result again covers 448 episodes / 114,688 rows, 112/112 matched
pairs, 112 positive earliest prefixes/deadlines, 336 negative zero-witness
checks, 820 nuisance columns, maximum one-column balanced accuracy 0.50,
and zero missingness/coverage mismatch rows.

Fresh D141 outputs are semantically identical to the committed D140
clean-worktree measurements, EOL regression and truth/pair evidence.

The clean review worktree was Git-clean after normal review.

## Independent review of D140 correction

D140 changed validation evidence/tooling only. Git history from D139 through
final D140 contains no changes under canonical `src/`, `scripts/`,
`tests/` or `data/`.

The D138 -> D140 validator change is narrow:
- raw checkout-byte equality was replaced by
  `git hash-object --path=<path> --stdin`;
- the resulting Git-clean blob id is compared to the existing pinned
  `git_blob_sha1`;
- evidence ids/paths were versioned to D140.

No schema, truth, pair, leakage, missingness, custody or boundary-validation
rule was relaxed.

## Adversarial pin test

D141 temporarily appended a harmless comment to one implementation-pinned
source file in the detached review worktree only.
The corrected validator immediately returned:
- verdict: S30 BLOCKED;
- failure: `IMPLEMENTATION_WORKTREE_GIT_CLEAN_MISMATCH`.

The mutation was then restored with Git and the worktree returned clean.

This demonstrates the D140 correction is not merely permissive: checkout EOL
representation is tolerated according to Git attributes, while real content
drift is rejected.

## Data integrity

Canonical DEVELOPMENT hashes remain exactly:
- observations:
  `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`;
- contestant manifest:
  `2d70d09752e9689ccfe89a197594870b3e3d7ede756d0904732bc9ae664dc481`;
- truth sidecar:
  `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`;
- evaluator manifest:
  `ead9be979c137362dab508f6e195c2966753000f2094a087b8a9ed903c874626`;
- evaluator build report:
  `e2cf58a270ef1155cc8aae196d1bc3f971992788dba787afe3173285eaa5adcf`.

No corpus, source, seed, split or implementation pin was modified by D141.

## Disposition

**Independent decision: ACCEPT S30 EXIT GATE SATISFIED.**

S30 remains the active state and S40 remains closed. The exact next action is
an explicit owner decision on whether to accept D141 and authorize a separate
S30 -> S40 / BASELINES_READY transition.

No Code/Fly implementation or tuning begins before that owner decision.
