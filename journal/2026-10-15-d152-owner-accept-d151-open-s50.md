# D-152 — Owner accepts D151 and opens S50 / FLY_READY

Date: 2026-10-15 (Asia/Bangkok)
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1, FROZEN
State before: S40 / BASELINES_READY
State after: S50 / FLY_READY

## Owner decision

D151 independently accepted the S40 exit gate and explicitly reserved the
transition for a separate owner decision. The owner now replied:

`เอาเลย s50`

This is explicit authority to accept D151 and transition the sole active
LAB-002 experiment from S40 / BASELINES_READY to S50 / FLY_READY.

## Fresh transition verification

Immediately before recording the transition:
- committed D150 verifier passed with errors=[];
- 32 Code configs / 14,336 child runs remain pinned;
- frozen Code winner remains config 17;
- Code Pareto frontier remains [9,10,17];
- DEVELOPMENT observation/truth hashes remain the D135/D151 values;
- hard D150 CPU/RSS ceilings remain passed.

Code is immutable from S50 onward: no recalibration, reselection or rerun.

## S50 authority

Authorized now:
- implement Fly-inspired-32 exactly to frozen equations/state bounds;
- evaluate all 32 Fly tuples exactly once on the same fixed 448 DEVELOPMENT
  episodes with the same causal row bytes and policy-local 8-delivery quota;
- use the same frozen DEV objective and lower-index tie rule;
- freeze the Fly winner, all Fly DEV metrics/action hashes and reproducibility
  pins;
- after all Fly DEV points exist, apply the frozen complete Code-grid dominance
  veto and frozen Code frontier [9,10,17] to freeze A/B DEV condition
  dispositions/comparator pairs before any locked access.

Fly grid:
(eta, decay_milli, beta, novelty_weight, theta)
= {125,250} x {875,937} x {750,875} x {1,2} x {1200,2400}.

## Still prohibited

- no Code recalibration/reselection;
- no locked LAB-002 generation or inspection;
- no S60/S70 transition;
- no locked Code-vs-Fly benchmark/winner claim;
- no real social raw content or FlyWire/connectome dependency;
- no A5 modification;
- no protocol/schema/seed/split/DEV-corpus change.

## Exact next

Run a separate S50 implementation/conformance work block. Prove exact Fly-32
semantics and isolation/resource headroom first, then freeze a precommitted
one-pass 32x448 DEVELOPMENT plan before observing Fly selection outcomes.
After the one-pass DEV run, freeze Fly winner and A/B comparator dispositions,
then stop for fresh independent S50 exit review before any S60 transition.
