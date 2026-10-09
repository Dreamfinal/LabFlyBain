# D-124 — S10 three-defect correction journal

Date: 2026-10-09 (Asia/Bangkok). Base: `1b855ec9db528961c425294ea42581c66f8b4013`.

## Startup and baseline

Followed repository `AGENTS.md` startup: current state first, roadmap, state machine, charter, append-only decisions, D123 review/journal/checkpoint, D122 protocol/spec/plan/vectors/tests/readiness, and handoff protocol. Verified `HEAD == origin/main == 1b855ec9db528961c425294ea42581c66f8b4013`. Existing unrelated untracked `docs/`, `third_party/`, `translations/`, and `journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded. Serena/Rex bridge tools are not exposed here; used the RDC/CLI path.

## Work

Created versioned D124 protocol, generator/evaluator/mechanism spec, machine plan, golden vectors, tests, freeze-readiness matrix, correction report, journal and checkpoint. D122 remains unchanged. C1 action input no longer asserts delivered/denied; a replay initializes eight tokens per episode, enforces chronological single-request ticks, derives metric categories and rejects impossible expected claims. C2 computes all-32 DEV Code frontier, applies global per-Fly weak-dominance veto before matching, restricts comparators to the frontier, freezes disposition/frontier/pair identities, and forbids locked reselection. C3 shares recipe addresses only on streams 1–6; stream 7 identity uses literal episode index and fails closed on collisions; sidecar join validates ID and address.

## Verification

D124 21/21; D122 16/16; D120 9/9; D118 3/3; D108 13/13; social radar 89/89: **151/151 total**. JSON/schema checks, D120 custody/batch/bootstrap consistency, 448-ID static check, artifact pins and `git diff --check` pass. Exact commit SHA is available after commit/push.

No experiment tape/data, controller, calibration, benchmark, locked set, social raw content, FlyWire dependency, A5 retune, protocol freeze or S20 transition occurred. Canonical state remains LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99 archived. Verdict: FREEZE_CANDIDATE for independent review only.
