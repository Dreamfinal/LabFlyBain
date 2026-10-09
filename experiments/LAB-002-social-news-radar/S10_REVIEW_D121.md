# D-121 — Independent D120 freeze-candidate review

Date: 2026-10-09, Asia/Bangkok.
Reviewed exact commit: d18136cea7f9244d0694e02d712aeccc21cc6282.
Predecessor: ba00ab5ac650bff3e9b56b79a7d9f95daff27fc3.

**Verdict: ACCEPT D120 AS COHERENT S10 CONTRACT PROGRESS;
NOT FREEZE_READY IN ITS EXACT CURRENT BYTES (two proven contract defects).**

LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 S99 archived.
Synthetic-first Workstream A and its no-social/FlyWire-dependency boundary
remain intact. Workstream B real-social rights remain separate and unresolved.
D121 does NOT approve freeze or S20; no locked data or controller was run.

## 1. Independent scope and verification

Reviewed D120 protocol, generator/evaluator/mechanism specification,
machine plan, canonical observation schema, freeze matrix, report,
golden vectors, two-consumer fixture/test, journal and checkpoint against
the full D119->D120 single-commit diff. Confirmed local HEAD and origin/main
both equal the reviewed SHA; unrelated original untracked files untouched.

Verified **27/27** committed Git blobs against D120 checkpoint
(15 current artifact pins + 12 unchanged-reference pins), with exact
sizes/SHA-256. Verified D120 DECISIONS append-only and git diff --check.

Fresh regressions: D120 tests 9/9 PASS; D118 3/3 PASS; D108 mechanics
13/13 PASS; social radar 89/89 PASS. Overall **114/114 PASS**.
These prove included assertions pass, NOT that omitted invariants hold.

D120's high-entropy locked seed/salt commitment design, S10 design vs S20
implementation pin boundary, seven-field common tape, family recipes and
two-batch estimator are materially improved. No source/rights research,
synthetic corpus, policy calibration, scoring benchmark or A5 change occurred.

## 2. BLOCKER B1 — the golden metric vector contradicts scoring semantics

The D120 Protocol §4 and plan define a false delivery as ANY delivered
route not counting as the first on-time successful delivery for a previously
unhit target. Therefore for an evaluation population with one route
delivery mapping to at most one unique target:

    false_deliveries = delivered - on_time_delivered_targets

The authoritative golden vector states:
- delivered = 4
- on_time_delivered_targets = 2
- false_deliveries = 1

But its definition requires false_deliveries = **4 - 2 = 2**.
The vector additionally reports one late target, which is necessarily a
non-successful/false delivery under the declared primary metric.

The D120 unit test checks recall, route fraction, false REQUEST rate and
objective, but does NOT check false DELIVERIES or this conservation identity.
This is an actual failing expected scoring example, not a stylistic edit.

**Targeted fix:** correct the vector to 2 (or rewrite ALL related example
counts with a consistent explicit per-action trace), pin the conservation
identity and a denied/duplicate/late-route test. Sync specification, plan,
golden vector and tests; document one final executable definition.

## 3. BLOCKER B2 — matched A/B pair selection is biased against strong Code

D120 Protocol §4 and the machine plan choose condition A from ALL
Code/Fly development grid pairs with matching route fraction by maximizing
**Fly-minus-Code recall**. Condition B chooses from ALL pairs with matching
recall by maximizing **Code-minus-Fly route fraction**.

Those are reproducible rules, but they do NOT protect the declared strong
Code comparator. The pair search may deliberately pick a weaker Code
configuration when a strictly stronger one exists in the same 32-grid
and meets the same match tolerance. Independent per-policy dev-objective
selection is also declared; it does not constrain or reconcile these
A/B all-pair maxima.

Counterexample A, all with route fraction 0.03:
- Code_1 recall 0.90; Code_2 recall 0.50; Fly recall 0.80.
- Current A picks Code_2 and reports Fly +0.30.
- Strongest same-budget Code_1 actually beats Fly by 0.10.

Counterexample B, all with macro recall 0.80:
- Code_1 route fraction 0.02; Code_2 0.08; Fly 0.04.
- Current B picks Code_2 and reports Fly route reduction 0.04.
- Strongest same-recall Code_1 routes only 0.02, better than Fly.

A locked confirmation against selected weak Code would not establish
Fly's claimed competitive advantage over a strong classical baseline.
This affects the core research question and thus blocks protocol freeze.

### Required fair operating-point correction

Keep exactly the original 32 DEV evaluations per arm, frozen route quotas,
generator design, two precommitted locked batches and no additional tuning.

For A, for every eligible Fly configuration and route fraction, compare it
against the **best available Code recall** at the same predeclared tolerance;
never choose a dominated Code solely to enlarge Fly's delta.

For B, at each Fly recall, compare it against the **lowest Code route
fraction** among Code configurations with matching recall; never choose
a needlessly expensive Code. Resolve ties deterministically with other
predeclared DEV-only metrics and configuration indices.

Predeclare how a single independent per-policy optimum (max objective) relates
to any A/B Pareto-frontier selection; they must not silently conflict.
Freeze ALL comparator/configuration choices on DEV only and keep NOT_MATCHED
when fair comparators are absent. Locked evaluation must never rematch or
choose a favorable point. Add the two explicit counterexamples above as
small static regression fixtures; assert dominated Code choices are rejected.

Other fair, rigorously declared strong-Code frontier formulations are
acceptable if equivalent and checked independently, but the current
maximize-Fly-advantage all-pair rule is NOT.

## 4. Nonblockers and what should remain intact

- D120's exact seven-field wire schema, source-free synthetic generator
  architecture, causal-prefix/no-future rule, action-local quotas,
  32-config family sizes and process/resource scope need not be redesigned.
- F6 actual post-drop witness requirement and F5/F7 nuisance matching are
  declared; full generator/population implementation conformance belongs
  at S20/S30, not to another speculative S10 research round.
- The new >=32-byte evaluator secret, exactly 32-byte independent salt and
  domain-separated locked commitments are appropriately specified.
- Pooled two-batch bootstrap with strict A/B direction gates is now
  explicitly specified. Experimental power remains directional only.
- D120 report says 8/8 tests while current committed test suite contains
  9 tests; this is bookkeeping only, not a scientific blocker. Correct in
  the narrow patch without rebuilding the research plan.

D120 is NOT a real Code/Fly experiment result. The D092 historical A5
negative outcome remains binding and unmodified. Results of later synthetic
tests cannot be interpreted as real social-news or browser-scout results.

## 5. Verdict and exact next action

**HOLD Freeze for exactly B1 and B2.** Accept all other resolved D119
contract areas provisionally subject to later S20 implementation conformance.
Do not launch another multi-part replan, additional external source search
or 42-day capture.

Recommend ONE narrow **D122 S10 targeted patch**: correct the inconsistent
false-delivery golden example and conformance assertion; replace advantage-
maximizing A/B dev pair selection with an explicitly fair strong-Code
comparator envelope, freeze tie/NOT_MATCHED policy, and add minimal
counterexample tests. Synchronize Protocol/spec/plan/fixture/test/readiness
and pins. Re-run focused and inherited tests and return a binary review
packet. No S20, freeze, controller tuning, locked outputs or A5 retune in D122.

After this bounded patch receives an independent review, the owner may
explicitly authorize Protocol V0 freeze, then a SEPARATE S20 checkpoint can
implement generator/encoder/evaluator and verify runtime hashes and locked
isolation before any corpus generation.

This D121 review changes documentation/state/evidence only and is NOT itself
a synthetic generator implementation, policy, benchmark or freeze.
