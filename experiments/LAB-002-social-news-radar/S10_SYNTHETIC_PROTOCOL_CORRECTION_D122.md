# D-122 — Targeted S10 freeze-blocker correction

Date: 2026-10-09 (Asia/Bangkok)
Base checkpoint: `ee0e045ba28bd7f9c07e98206cb03961ba3a3cad`
State before/after: **LAB-002 S10 / LAB_READY / UNFROZEN**; A5 **S99 archived**.
Verdict: **FREEZE_CANDIDATE** pending fresh independent review and separate owner freeze approval.

## Changes

### B1 — false-delivery conservation

Before, the D120 golden example declared 4 delivered, 2 on-time target deliveries and 1 false delivery. D122 defines `false_deliveries = delivered - on_time_delivered_targets`, so the corrected result is **2**. It also asserts `requested = delivered + denied`; the example remains 5 = 4 + 1. False requests and false deliveries are distinct: false requests include denied nonqualifying requests, while false deliveries count only delivered non-success routes. The D122 trace and classification examples demonstrate on-time success, denied first qualifying request, false/wrong-group delivery, duplicate, late, premature and wrong-group routes.

### B2 — strong Code comparator envelope

Before, all eligible Code/Fly pairs were ranked by Fly advantage, permitting a weaker Code tuple to be selected. D122 retains each 32-point development grid and the existing tolerances. For every Fly candidate, A now picks the qualifying Code point with highest recall at matched ROUTE fraction; B picks the qualifying Code point with lowest ROUTE fraction at matched recall. Only after this Code-envelope step does D122 select the condition-specific Fly comparison. Deterministic tie rules are explicit. No qualifying Code point yields `NOT_MATCHED`.

Independent per-policy objective winners remain a separate DEV-only summary selection. A/B are condition-specific matched comparisons over the same once-evaluated DEV grid; they add no search or tuning budget. Selected A/B tuples are frozen before locked evaluation and cannot be selected, interpolated or rematched after locked outcomes. Continuation gates and `CODE_DOMINATES` use those same frozen fair comparison points.

## Verification

- D122 focused static contract tests: **15/15 PASS**.
- D120 historical static fixtures: **9/9 PASS**.
- D118 fixtures: **3/3 PASS**.
- D108 browser mechanics: **13/13 PASS**.
- Social-radar regressions (`PYTHONPATH=src`): **89/89 PASS**.
- Total freshly run tests: **130/130 PASS**.
- D122 JSON/schema consistency and artifact pins: **PASS**.
- `git diff --check`: **PASS**.
- D120 files remain unchanged; D-122 appends to `DECISIONS.md`; pre-existing unrelated untracked assets remain untouched.

No controller or generator was implemented/run, no synthetic episode or locked dataset was generated, no Fly-versus-Code benchmark was run, and no social raw content, FlyWire source, or A5 controller was accessed or changed.

## Boundaries and next step

D122 closes the two D121 concrete blockers as a bounded S10 correction. It keeps Workstream B rights separate and unresolved, D103 No-Oracle, A5 S99, and S10/UNFROZEN. **Protocol freeze and S20 remain closed** pending fresh independent review and a distinct owner decision. See the D122 freeze-readiness matrix and checkpoint manifest for pinned evidence.
