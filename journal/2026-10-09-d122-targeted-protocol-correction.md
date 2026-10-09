# D-122 — S10 targeted blocker repair journal

Date: 2026-10-09 (Asia/Bangkok). Base: `ee0e045ba28bd7f9c07e98206cb03961ba3a3cad`.

## Startup and baseline

Read repository `AGENTS.md`, current state, roadmap, state machine, charter, append-only decisions, D121 review/journal/checkpoint, and D120 protocol/spec/plan/golden vectors/tests/readiness/report. Verified `HEAD == origin/main == ee0e045ba28bd7f9c07e98206cb03961ba3a3cad`. Existing untracked `docs/`, `third_party/`, `translations/`, and `journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded. Serena/Rex bridge tools were unavailable in this session; used the repository's RDC/CLI path.

## Work

Created versioned D122 protocol, generator/evaluator/mechanism spec, machine plan, golden vectors, static contract tests, freeze-readiness matrix, correction report, journal and checkpoint. D120 artifacts were not edited. Corrected false deliveries to 2 for 4 delivered minus 2 on-time successes, retained 5 requested = 4 delivered + 1 denied, and pinned a trace that distinguishes request falsehood from delivery falsehood. Added deterministic D122 comparator selection: per Fly candidate use highest-recall qualifying Code at matched ROUTE fraction for A and lowest-route qualifying Code at matched recall for B; then select the condition pair. Tolerances and 32+32 grids are unchanged, `NOT_MATCHED` is fail-closed, and locked evaluation reuses frozen DEV tuple IDs only.

## Verification

D122 focused 16/16; D120 9/9; D118 3/3; D108 13/13; social-radar 89/89: 130/130 total. JSON/schema checks, byte-size/SHA-256 pins and `git diff --check` pass. Exact final checkpoint SHA is written in the manifest after commit/push.

No policy/controller or generator run, synthetic episode/locked data, winner benchmark, social raw-content access, FlyWire dependency, A5 retune, protocol freeze, or S20 transition occurred. State remains LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 archived. Verdict: FREEZE_CANDIDATE for independent review; owner freeze is a separate decision.
