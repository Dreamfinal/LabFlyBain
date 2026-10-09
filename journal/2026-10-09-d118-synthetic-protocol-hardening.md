# D-118 — Synthetic protocol hardening

Date: 2026-10-09 (Asia/Bangkok). Base: `03674d4d6d56ea0f22e808783f26216840e0ba58`.

## Intent and startup

Followed `AGENTS.md` mandatory startup: current state, roadmap, state machine,
charter, append-only decisions, handoff format, D117 review/report/checkpoint,
D116 protocol/generator/plan/rights matrix/journal, and D092 locked A5 analysis.
Confirmed repository `HEAD == origin/main == 03674d4d6d56ea0f22e808783f26216840e0ba58`.
Existing untracked `docs/`, `translations/`, `third_party/`, and
`journal/2026-10-06-s40-b5-technical-vr-smoke.md` were preserved and excluded.

## Work performed

Created D118 revised Protocol V0, generator/evaluator/mechanism specification,
machine-readable plan, freeze-readiness matrix, report, a static fairness
divergence fixture and no-network fixture checks. Added the D118 synthetic
equivalent mapping to `STATE_MACHINE.md`; updated `current_state.md`, roadmap/
charter active pointers, and appended D-118 to `DECISIONS.md`.

The observation schema has no quota, raw key, or novelty flag; predicates use
only group intensity/count/gap rows available to policies. Action-divergent
policies get the same canonical tape and separate local quotas. F1-F7 specify
prefix-only event predicates and deadlines. Both 32-point policy grids, state
bounds, route attempt/deny/delivery semantics, episode clock, resource scopes,
uncertainty and lifecycle equivalents are written down. Two evaluator-held
8-byte locked seed masters were generated only for external escrow; their
SHA-256 commitments are pinned in the protocol/plan. No episodes or tapes were
generated. D092's A5 negative result and transient request overload are cited
without edits.

## Scope and validation

No social raw data, new archive search, FlyWire material, generator output,
controller implementation/calibration, locked dataset, performance comparison,
winner claim, A5 retuning, protocol freeze, or S20 transition. The D118 fixture
is an authored static contract example only and does not represent an episode
or score.

Commands and outcomes (CPython 3.11.15):

- `python -m unittest discover -s tests/synthetic_attention_d118 -v`: 3/3 PASS.
  The initial run found one fixture vector of length 15; it was corrected to 16
  and the clean rerun passed.
- `python -m unittest discover -s tests/browser_scout_d108 -v`: 13/13 PASS.
- `PYTHONPATH=src python -m unittest discover -s tests/social_radar -v`: 89/89
  PASS. An initial invocation without `PYTHONPATH=src` failed collection for
  `labflybain`; the repository README specifies the import path used by the
  passing rerun.
- Machine plan and fairness fixture JSON parsing: PASS.
- `git diff --check`, final artifact pins and tracked/untracked scope: recorded
  after all edits in the D118 checkpoint.

## Final consistency pass

The final pass clarified that each episode uses a fresh contestant child process,
receiving one canonical row and returning one action before the next row is
sent. This prevents future-row preload and makes reset, wall, CPU and RSS scopes
explicit. Group intensity is a received-record sum bounded 0..4000 (four records
maximum at 1000 each), count is 0..4, and coverage remains 0..1000; the static
fixture includes a 1800/3 group row so F5/F7 predicates are within schema range.
The mechanism state bounds and plan schema reflect these values.

## Disposition and next action

LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived. D118 is a
freeze-readiness proposal, not freeze approval. Push the coherent documentation
checkpoint, then send its exact commit/artifacts to fresh independent Rex/GPT
review. Wait for review and the owner's separate freeze authorization before
any S20 transition. Workstream B rights remain separate.
