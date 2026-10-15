# D-161 — Independent acceptance of D160 S60 exit evidence

Date: 2026-10-15 (Asia/Bangkok)
State reviewed: S60 / BENCHMARK_READY
Reviewed commit: `f9f7ead`
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN

## Verdict

**ACCEPT — S60 exit gate is technically satisfied.**

D161 independently reviewed the committed D160 DEVELOPMENT shared-harness
readiness result from a fresh detached clean worktree and found no material
blocker.

This review does not transition LAB-002 to S70. Locked execution remains closed
until a separate explicit owner decision.

## Clean committed-checkpoint verification

A detached clean worktree was used at exact D160 commit `f9f7ead`.

The committed D160 verifier returned:
- verdict PASS;
- errors [];
- 448 DEV tapes;
- 896 fresh AppContainer children;
- Code9/Fly1 action-hash replay PASS;
- input/consumed byte parity PASS;
- lane balance 224/224 for both policies;
- result SHA-256
  `70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab`;
- deterministic harness SHA-256
  `1456a8b20910028417cf481e34ddfe34b7240b61861d176f5cf6293d203ecd58`.

The clean review worktree remained Git-clean.

## Independent non-importing artifact review

D161 authored a separate stdlib-only reviewer that does **not** import the S60
shared harness implementation.

It independently recomputes:
- all 448 contestant-visible DEV tape hashes;
- every frozen Code9 and Fly1 action-hash match;
- alternating lane assignment and exact 224/224 balance;
- input/consumed SHA parity for every child;
- AppContainer identity and one-core affinity;
- hard child CPU/RSS ceilings;
- encoder/child/end-to-end CPU arithmetic;
- encoder and end-to-end wall ordering;
- summary maxima and CPU qualification;
- frozen source/data pins;
- deterministic harness hash.

Independent review verdict: **PASS, errors=[]**.

Observed maxima independently reproduced:
- encoder CPU: 0.015625 s;
- encoder wall: 0.0108786 s;
- Code child CPU: 0.078125 s;
- Fly child CPU: 0.078125 s;
- Code end-to-end CPU: 0.09375 s;
- Fly end-to-end CPU: 0.09375 s;
- Code peak RSS: 11,010,048 bytes;
- Fly peak RSS: 11,014,144 bytes.

## Measurement qualification

Both frozen policies have 0/448 CPU-qualified episodes under the frozen timer
step rule.

Therefore comparative CPU timing remains **UNQUALIFIED**.

This is not a hard-ceiling failure:
- Code/Fly child CPU hard ceiling <=0.100 s: PASS;
- Code/Fly peak RSS <=64 MiB: PASS.

D161 makes no comparative CPU-speed claim. S60 readiness means the harness,
parity, hard-resource accounting and qualification rules are ready; it does not
mean fine CPU timing is informative on this host.

## Protocol / locked-boundary review

A separate D161 cross-check confirms:
- S60 purpose is DEV shared-harness readiness only;
- frozen pair is condition A Code9/Fly1;
- condition B remains NOT_MATCHED;
- no LAB-002 hybrid is retained;
- D159 -> D160 has no src/scripts/tests/data diff;
- frozen D150 Code source/result has not changed;
- frozen D155 Fly source/result has not changed;
- no LAB-002 locked data path exists;
- no locked batch/tape/outcome was generated or inspected.

## Disposition

**Independent decision: ACCEPT S60 EXIT GATE SATISFIED.**

State remains S60 / BENCHMARK_READY. S70 remains CLOSED.

Exact next: ask the owner for explicit acceptance of D161 and separate
authorization for **S60 -> S70 / RUNNING**. No locked seed/batch generation or
locked execution begins before that owner decision.

Evidence:
- `manifests/d161-independent-s60-exit-review/clean-verifier.json`
- `manifests/d161-independent-s60-exit-review/independent_artifact_review.py`
- `manifests/d161-independent-s60-exit-review/independent-artifact-review.json`
- `manifests/d161-independent-s60-exit-review/protocol-crosscheck.py`
- `manifests/d161-independent-s60-exit-review/protocol-crosscheck.json`
