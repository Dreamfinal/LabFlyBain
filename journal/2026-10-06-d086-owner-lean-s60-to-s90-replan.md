# D-086 — Owner lean S60-to-S90 replan

Date: 2026-10-06, Asia/Bangkok.

## Decision

Keep A5 Protocol V1 and both frozen contestants unchanged. Do not adopt a new
expanded S60 protocol. D-086 is a process replan only: close the single D-085
clean-start chronology blocker with the smallest auditable correction, then move
the experiment forward to locked execution and the decision stages.

Canonical state remains **S60 — BENCHMARK_READY** until the corrective dev rerun
and independent exit review pass. S70 has not started and no Code/Fly winner exists.

## Business/research target

The purpose of the remaining A5 lifecycle is to obtain the locked evidence needed
to answer one bounded question:

> In A5 habituation/re-novelty, does frozen Fly provide a declared usable quality
> or cost advantage over frozen Code, or does Code match/dominate it?

A5 is not required to prove Fly useful for every newsroom role. If A5 produces no
declared non-dominated advantage, preserve the negative result and make the S90
decision instead of retuning A5 to manufacture a Fly win.

## What D-085 actually invalidated

D-085 did not identify a new controller, dataset, scheduler, decoder, reset,
UNKNOWN/SILENCE, resource-accounting, or frozen-hash defect. Fresh conformance was
54/54 PASS and D-084 retained the expected 336 x 5 x 2 = 3,360 dev process shape.

The certifying defect is narrower: Final3 started before the interrupted Final2
SID/profile cleanup was completed and evidenced. Final3 therefore cannot certify
the required clean start.

## Lean S60 corrective path

The replacement S60 run adds only the proof missing from D-085. Reuse the existing
D-084 harness and its already-declared checks; do not create a second S60 framework.

Before the first replacement controller process:

1. confirm repository/frozen Protocol V1/Code/Fly/runtime pins still match;
2. prove the known interrupted Final2 AppContainer profile/mapping is absent;
3. prove the known Final2 SID has zero remaining ACL grants on its owned stage tree
   and any already-declared retained S60 roots relevant to that SID;
4. prove no known Final2 controller/AppContainer process remains alive;
5. prove the replacement external destination does not already exist;
6. write one timestamped pre-launch clean-start receipt containing those results,
   then hash/pin that receipt before controller process 1.

The receipt completion time must be earlier than controller process 1 creation.
If this check fails, preserve the failed evidence, clean up separately, and restart
the replacement run from the beginning. Do not repair isolation state concurrently
with a certifying run.

After the receipt passes:

7. execute the unchanged D-084 dev-only shared harness: 336 dev streams x 5 fresh
   repetitions x 2 frozen controllers = 3,360 fresh processes;
8. run the existing full offline verifier against the replacement stage;
9. run the existing full 54-test conformance suite;
10. request an independent S60 exit review.

## Anti-overengineering rule

The next S60 implementation/review MUST NOT add a new scientific gate, metric,
contestant requirement, timer method, protocol requirement, or standalone
clean-start framework merely because a stronger proof could be imagined.

A new blocker is legitimate only when it is:
- an explicit requirement already present in frozen Protocol V1 / the canonical
  state machine; or
- a newly observed empirical violation that makes the existing evidence invalid.

The independent review should answer:
1. Is the D-085 pre-launch chronology defect now closed?
2. Did the unchanged D-084 harness/verifier/conformance requirements still pass?
3. Did frozen inputs, controllers, metrics and locked boundary remain unchanged?

If all three are yes, approve **S60 -> S70**. Do not keep S60 open for optional
assurance work.

## Direct path after S60

### S70 — locked execution

Execute the frozen locked Code/Fly benchmark exactly as Protocol V1 specifies.
No tuning, repair, threshold changes, new contestant, or exploratory extension.

### S80 — analysis

Compute the predeclared Cost/Time/Quality results and confidence intervals.
Respect the frozen interpretation:
- controller and attention safety prerequisites first;
- quality advantage only under the declared Fly-minus-Code margins;
- cost advantage only under the declared CPU/RSS and noninferiority conditions;
- resolution-limited CPU timing remains INCONCLUSIVE and cannot support a cost win.

Do not invent a new metric after seeing locked outcomes.

### S90 — decision

Use the frozen stop rule. If strong Code matches/dominates Fly on usable quality,
time and resources, park A5 and record the negative result. If Fly passes a
declared non-dominated advantage gate, record the bounded regime and scope limits.
Any A2 attention-budget experiment, Code+Fly complementarity, KC routing, semantic
dedup, or other new hypothesis is a later protocol decision, not a reason to keep
A5 open.

## Exact next action

Start a **new Codex execution session** for the lean corrective S60 replacement
run. Codex should read this journal plus D-085 and current_state.md, implement only
the minimal pre-launch receipt/proof needed to close D-085, run the unchanged
D-084 dev harness, verifier and conformance, commit/push the coherent checkpoint,
then hand back to a fresh independent Rex/GPT review session.
