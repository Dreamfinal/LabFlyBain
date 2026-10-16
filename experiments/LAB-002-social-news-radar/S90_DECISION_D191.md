# D-191 — S90 decision: REDESIGN_AS_NEW_PROTOCOL

Date: 2026-10-16 (Asia/Bangkok)
State: S90 / DECISION
Protocol reviewed: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Owner-open authority: D190 / 88da0c0

## Decision

**REDESIGN_AS_NEW_PROTOCOL.**

Do not pilot Protocol V2 as-is. Do not declare Fly research stopped. Preserve the
V2 result unchanged and return LAB-002 through S10 for a new protocol.

## Why

The frozen S80 evidence shows a useful but unacceptable tradeoff:

- pooled Code recall: 113/224 = 50.4464%;
- pooled Fly1 recall: 81/224 = 36.1607%;
- Fly1-minus-Code recall: -1/7 = -14.2857 percentage points;
- fixed 95% CI: [-1/7,-1/7];
- pooled Fly1 ROUTE reduction relative to Code: 105/208 = 50.4808%;
- F4 sudden-change recall: Code 32/32, Fly1 0/32;
- all other pooled family recall differences: 0;
- condition A fails;
- condition B remains NOT_MATCHED;
- frozen continuation disposition: INCONCLUSIVE.

This does not justify a V2 pilot because the recall loss and F4 guard failure are
material. It also does not justify stopping the research because Fly1's workload
reduction is large and the locked failure is sharply localized rather than a
broad collapse across all families.

Development evidence is hypothesis-generating only: Fly config 18 scored 15/16
on F4, so the Fly family is not intrinsically incapable of sudden-change
response. That evidence must not be used to retrofit V2 or choose a post-locked
winner.

## New research direction

The new protocol should test a **dual-path Fly-inspired radar**:

1. **Conservative primary path** — retain the low-ROUTE/habituating behavior that
   made Fly1 economical.
2. **Fast emergency/transient path** — a separately predeclared mechanism whose
   job is to react to abrupt high-value changes before a short deadline.
3. **Fixed arbitration** — merge the two paths by a rule frozen before locked
   access; no locked-outcome-based override.
4. **Fresh selection/evaluation** — use new development and new locked material.
   Protocol V2 locked A/B may be cited as motivation and failure analysis only,
   never as tuning or model-selection data.
5. **Anti-overfit rule** — do not encode the literal V2 F4 answer or its exact
   evaluator thresholds as the new controller. The S10 design must express a
   general fast-transient hypothesis and test it on fresh varied sudden-change
   cases plus false-alarm controls.
6. **Preserve the North Star** — the new protocol must measure whether sudden
   change recovery can improve recall without giving back most of the ROUTE
   savings.

Exact equations, thresholds, grids, datasets, acceptance gates and locked
sampling are intentionally **not** chosen in D191. Those belong to the new S10
design/freeze process.

## Rejected S90 options

### SHIP_OR_PILOT_FROZEN_V2 — rejected

V2 has a predeclared INCONCLUSIVE disposition, fails condition A and has a severe
F4 guard failure. The synthetic evidence is not sufficient for a newsroom pilot.

### STOP — rejected

The evidence still contains a meaningful mechanism signal: about half the ROUTE
workload with identical pooled recall to Code in six of seven families. The
failure mode is specific enough to justify one bounded redesign hypothesis.

## Boundary

Protocol V2 remains immutable history. D191 is a decision artifact, not a V3
implementation and not a retroactive repair of V2.

## Exact next

Commit/push D191. Then create a separate lifecycle transition
**S90 / DECISION -> S10 / LAB_READY** for an unfrozen Protocol V3 design.

The first S10 deliverable should be a bounded redesign brief defining the
dual-path hypothesis, anti-overfit/data-separation rules, fresh development and
locked plan, strong Code comparator, metrics and stop criteria before any V3
implementation.
