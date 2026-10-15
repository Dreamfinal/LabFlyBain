# D-167 — Independent review of D166 locked-execution INVALID

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S70 / RUNNING
Reviewed commit: `d9345cd`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**ACCEPT D166 INVALID CLASSIFICATION.**

D167 independently reviewed the committed D166 failure checkpoint without
rerunning any locked controller.

The preserved locked process observation is:
- batch: LAB002-D120-LOCKED-A;
- frozen pair: Code9 / Fly1;
- attempt ordinal: 1;
- failure class: `lab002_synthetic_isolation.ChildFailure`;
- failure: `EPISODE_CPU_LIMIT_EXCEEDED`;
- observed Code process CPU: **0.109375 s**;
- frozen hard ceiling: **0.100000 s**.

D167 treats the 0.109375 s value as a preserved process observation. It does not
attempt to recreate or average that observation because D164 forbids rerunning
the locked execution.

## Independent rule/source verification

From exact committed D164/D166 evidence and frozen sources, D167 independently
confirms:
- D164 `one_pass_only = true`;
- D164 `manual_rerun_prohibited = true`;
- D164 child CPU hard ceiling = 0.100 s;
- frozen Protocol V1 states CPU must be <=100 ms/episode;
- frozen Protocol V1 states a hard ceiling breach is invalid;
- frozen Protocol V1 classifies any hard resource-ceiling violation as INVALID;
- executable isolation source pins `CPU_LIMIT_SECONDS = 0.100`;
- executable isolation has fail-closed CPU-limit checks both while sampling and
  at final child exit;
- the S70 pair runner awaits the Code future before the Fly future, consistent
  with the preserved D166 attribution to Code9.

Review errors: **[]**.

## Atomic-output / custody review

D167 confirms:
- committed D166 evidence contains no accepted A output/seal;
- batch B was not started and has no output/seal;
- committed Git contains no accepted `actions-resources.json`, A/B run seal,
  S70 analysis-input manifest, or secret-reveal artifact;
- D165 generation A/B seals remain pinned and unchanged;
- D165 -> D166 has no `src/scripts/tests/data` diff;
- seed/salt/derived master remain unrevealed according to committed custody
  evidence;
- no S80 analysis or locked scientific quality/continuation/winner result
  exists.

Filesystem searches outside Git found no accepted action-output artifact in
the accessible workspace/temp paths; some OS locations may be permission
restricted, so D167 does not use that search as sole proof. Atomic runner design
and committed D166 evidence remain the primary boundary evidence.

## No-rerun disposition

D164's one-pass authority is consumed by the D166 attempt.

Therefore D167 independently confirms:
- do not retry batch A under D164;
- do not start batch B under D164;
- do not weaken the CPU ceiling;
- do not retune/replace Code or Fly;
- do not reveal secrets;
- do not open S80.

A future execution is not authorized by the current protocol checkpoint merely
because the failure may be environment-sensitive.

## Disposition

**D167 accepts D166 as INVALID / incomplete S70.**

Canonical state remains **S70 / RUNNING**, invalid/incomplete.
S80 remains CLOSED.

The next action is an owner decision:
1. terminate/archive the current locked run as INVALID; or
2. explicitly authorize a new versioned recovery design/authority, which must
   be reviewed before any new locked execution and cannot silently reuse D164.

Evidence:
- `manifests/d167-independent-d166-failure-review/independent-failure-review.json`
- `manifests/d167-independent-d166-failure-review/independent_failure_review.py`
