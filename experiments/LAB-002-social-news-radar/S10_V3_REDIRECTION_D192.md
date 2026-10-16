# D-192 — Reopen LAB-002 S10 for Protocol V3 dual-path redesign

Date: 2026-10-16 (Asia/Bangkok)
State before: S90 / DECISION
State after: S10 / LAB_READY
Prior protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2, preserved immutable
New protocol status: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT, UNFROZEN
Authority: D190 owner direction + D191 S90 REDESIGN_AS_NEW_PROTOCOL decision

## Purpose

Return LAB-002 to S10 to design one bounded new hypothesis:

> Can a Fly-inspired radar keep the low downstream ROUTE workload seen in V2
> while a separately predeclared fast transient channel recovers abrupt,
> short-deadline events without turning the system into a noisy always-alert
> controller?

This is a new protocol. It is not a repair or continuation of V2.

## V2 evidence boundary

Protocol V2 is immutable historical evidence.

V2 may be used only to motivate the new research question:
- Fly1 reduced pooled ROUTE by 50.4808% versus Code9;
- Fly1 lost 14.2857 percentage points pooled recall;
- the paired recall deficit was concentrated in F4 sudden change.

V2 locked A/B observations, labels, target rules, action traces and outcome values
are **forbidden for V3 tuning, threshold selection, grid selection, arbitration
selection or winner selection**.

The exact V2 F4 evaluator predicate must not be copied into the V3 controller.

## Minimal V3 architecture candidate

Keep the observable input surface causal and cheap: the same bounded numeric
group-count and group-intensity style of signals, unless S10 later documents a
necessary schema change before freeze.

### Path 1 — conservative primary Fly path

Retain the design intent that produced low ROUTE volume:
- habituating per-group state;
- novelty/recovery memory;
- high confidence before ordinary ROUTE.

V3 may revise its equations/grid only under a predeclared S10 search contract on
fresh development data.

### Path 2 — fast emergency/transient path

Add a small per-group fast channel that reacts to **positive surprise relative
to the controller's own causal baseline**, not to an evaluator family label.

Candidate concept:
- compute a causal positive residual from current intensity versus a slower
  habituating baseline;
- maintain a short-lived emergency score/state;
- permit an emergency ROUTE when that score crosses a separately frozen
  threshold;
- use the same episode ROUTE quota as the primary path;
- include a fixed cooldown/refractory rule so one spike cannot create an
  uncontrolled sequence of alerts.

This is deliberately general. S10 must not encode the literal F4 values,
deadline, median-of-three predicate or target label.

### Fixed arbitration principle

Before locked access, freeze an arbitration rule such as:

1. if any emergency channel qualifies, ROUTE its highest-scoring group;
2. otherwise apply the ordinary Fly path;
3. deterministic tie-break by lowest group index;
4. one action per tick and the common episode quota remain enforced.

Exact equation, threshold, cooldown and grid values are **not frozen by D192**.

## Fresh evidence requirement

V3 requires:
- a new development master/split;
- new locked masters/batches;
- no reuse of V2 locked A/B for tuning or final evaluation;
- varied sudden-change positive cases;
- matched non-emergency decoys and nuisance/noise cases that punish over-alerting;
- strong Code comparator selected fairly on the same fresh development surface;
- Fly V3 selected once on fresh development under a frozen search grid;
- locked analysis only after all selection and acceptance gates are frozen.

## Measurement direction

S10 must freeze exact definitions and numeric gates, but V3 should keep the
decision surface centered on:
- story/event recall;
- ROUTE fraction / downstream workload;
- false/extra emergency ROUTEs;
- family-level guardrails, especially adverse short-deadline cases;
- resource validity.

The central question is not “can emergency mode catch F4?” It is:

> can the new mechanism recover abrupt important events **without giving back
> most of the workload savings**?

## Anti-overfit / anti-overengineering rules

- no literal V2 F4 predicate in the controller;
- no V2 locked data for V3 tuning;
- no large model, embedding or semantic layer merely to rescue one family;
- keep the fast path local, causal, deterministic and cheap;
- no production pilot before a fresh locked protocol passes;
- keep the design small enough to compare directly against strong Code.

## D192 boundary

D192 opens S10 and records the redesign hypothesis only.

Not done:
- no final V3 protocol freeze;
- no implementation;
- no search grid freeze;
- no development selection;
- no locked generation;
- no benchmark claim.

## Exact next

Refine the V3 S10 contract into a freeze candidate:
1. choose the exact fast-channel equation/state;
2. define the small predeclared grid and DEV-only selection rule;
3. define fresh sudden-change/false-alarm generator variation without copying V2
   locked instances;
4. freeze Code/Fly fairness and route-budget semantics;
5. freeze numeric continuation/kill gates;
6. independently review the S10 package before any S20 transition.
