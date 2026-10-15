# D-158 — S60 shared harness implementation/conformance validation

Date: 2026-10-15 (Asia/Bangkok)
State: S60 / BENCHMARK_READY
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
Implementation commit: `3f24f28`

## Result

**S60 shared-harness implementation/conformance VALIDATED. Full DEV run has not started.**

D158 adds S60-only shared measurement harness code without modifying frozen Code,
frozen Fly, Protocol V1, or DEVELOPMENT data.

## Frozen operating point

S60 uses only the already-frozen matched condition A:
- Code config 9;
- Fly config 1.

Condition B remains NOT_MATCHED and is not invented or rematched.

No Code+Fly hybrid is retained.

## Shared harness contract

The D158 harness:
- reads DEV tapes only from contestant manifest/observations;
- does not read evaluator truth for replay;
- validates each canonical tape once before both children;
- gives Code and Fly the exact same raw tape bytes in the same tick order;
- uses the inherited delimiter-safe one-row-then-action AppContainer protocol;
- keeps separate private policy/quota state;
- records encoder CPU/wall separately;
- records child launch-through-exit CPU/wall and whole-child peak RSS;
- defines end-to-end CPU as encoder CPU + child CPU;
- defines end-to-end wall from encoder start through each child completion;
- preserves the frozen 100 ms child CPU and 64 MiB child RSS ceilings;
- marks comparative CPU unqualified unless the frozen timer-step rule passes.

The planned full DEV run alternates lanes by episode ordinal so Code and Fly each
use lane 0 and lane 1 exactly 224 times.

## Conformance evidence

Before implementation commit:
- S60 tests 5/5 PASS;
- S40 tests 12/12 PASS;
- S50 tests 10/10 PASS;
- D124 22/22 PASS;
- S20 15/15 PASS;
- S30 6/6 PASS.

From a detached clean worktree at exact `3f24f28`:
- S60 5/5 PASS;
- S40 12/12 PASS;
- S50 10/10 PASS;
- D124 22/22 PASS;
- S30 6/6 PASS;
- committed D150 Code verifier PASS/errors=[];
- committed D155 Fly verifier PASS/errors=[];
- worktree remains Git-clean.

## Clean AppContainer lane-swap smoke

Two shared-tape runs swap Code/Fly across both AppContainer lanes.

PASS:
- identical input SHA and consumed SHA between policies;
- AppContainer identity;
- one-core affinity;
- no capabilities;
- no tape/truth file grants;
- 256 actions each;
- hard CPU/RSS ceilings.

Observed maxima:
- Code child CPU: 0.015625 s;
- Fly child CPU: 0.046875 s;
- Code peak RSS: 10,997,760 bytes;
- Fly peak RSS: 10,989,568 bytes.

CPU comparison is deliberately marked UNQUALIFIED because timer-step evidence
does not satisfy the frozen qualification rule. This is not a hard-ceiling failure.

Smoke SHA-256:
`9527c901d68f89fb0bece87031471992a1eb964bb6aabe84b565c4eaf8abf9e2`.

## Scope

No full 448-episode S60 DEV readiness run occurred in D158.
No locked seed/salt/data generation or inspection occurred.
No S70 execution or winner/superiority claim occurred.

## Disposition

D158 validates the S60 implementation/conformance layer.

**Exact next:** freeze and push D159, a precommitted full-448 DEV shared-harness
plan referencing implementation commit `3f24f28`. Only after D159 is committed
and pushed may one D160 full DEV readiness run execute. On failure preserve
evidence and do not rerun D159.
