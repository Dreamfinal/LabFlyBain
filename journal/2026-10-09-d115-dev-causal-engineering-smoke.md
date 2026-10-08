# D-115 — Development-only causal engineering smoke rights gate

Date: 2026-10-09, Asia/Bangkok; base commit: `daf2b2ab81f3bb90db3485bc6b639196d415c052`.
State before/after: LAB-002 S10 / LAB_READY / UNFROZEN; A5 S99.

## Intent

Start the owner-authorized D115 engineering smoke, first qualifying D099/D100
internal-use, retention/deletion, and Fly mechanism rights before opening any
raw social post content. Follow the D114 stop condition if the rights gate is
not cleared.

## Review performed

- Read project startup and lifecycle instructions plus D114, D113, D112, and
  D103 authorities and relevant D099/D100 declarations/provenance records.
- Confirmed the checkout was at the requested D114 base commit. Preserved
  pre-existing unrelated untracked `docs/`, `third_party/`, `translations/`,
  and `journal/2026-10-06-s40-b5-technical-vr-smoke.md`.
- Reviewed Bluesky's current Terms of Service and FlyWire's current public
  release guidance without accessing D099/D100 raw post payloads.
- Found no affirmative project-specific internal-use authorization or
  retention/deletion procedure in the reviewed repository evidence. FlyWire
  v783 is identified as CC BY-NC 4.0 in current official guidance; D113 also
  cites local CC BY-NC-SA 4.0 documentation. Neither establishes commercial
  newsroom rights.

## Outcome

**NO_GO at the first rights gate.** No raw post text, hidden labels, or
reference material was opened. No deterministic slice, shared encoder,
contestant, replay, action trace, resource measurement, human label, or test
was created/run. The checkpoint is an S10 documentation/evidence stop only;
there was no transition, freeze, benchmark, or A5 activity.

D099/D100 remain technically A-grade only for bounded local observed prefixes,
but are previously reviewed/judged development evidence, not a fresh blind
reference. DEV-only human-reference feasibility is NO_GO for these tapes under
the present rights and prior-judgment status; actual label supply was not
assessed.

## Files

- Added `experiments/LAB-002-social-news-radar/S10_D115_RIGHTS_GATE_NO_GO.md`.
- Added `experiments/LAB-002-social-news-radar/manifests/d115-dev-causal-engineering/evidence.json`.
- Added this journal and a D115 checkpoint manifest.
- Appended D-115 to `DECISIONS.md` and updated `current_state.md` with the
  rights blocker and exact next action.
- No code or tests changed.
- Independent GPT reviewer accepted the checkpoint after confirming the rights
  evidence, S10/A5 boundaries, current-state handoff, artifact pins, and clean
  diff. No actionable issues remain.

## Next action

Remain S10 / UNFROZEN. Obtain documented project-specific internal processing
rights and a workable retention/deletion procedure for retained social data.
Qualify an independently authored Fly-inspired temporal mechanism or a
commercially compatible license. Repeat the rights gate before opening any
raw post content. No code, tests, replay, benchmark, labels, or S20 work is
authorized by this checkpoint.
