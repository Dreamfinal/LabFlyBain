# D-179 — Replacement Protocol V2 one-pass locked plan

Date: 2026-10-15 (Asia/Bangkok)
State: S70 / RUNNING
Protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2
Correction commit: `c4a241b`
Independent correction review: D178 / `63ea6c8`

## Verdict

**REPLACEMENT V2 PLAN FROZEN — generation pending.**

D179 replaces blocked D175 plan after D176/D177/D178.

The replacement plan is built directly from D175 and preserves all scientific,
custody, execution and sealing sections exactly.

## Only authority/pin changes

- decision ID: D175 -> D179
- implementation commit: `bd8e607` -> corrected `c4a241b`
- add D176 blocker / D177 correction / D178 review provenance
- recompute implementation source/test blob pins at `c4a241b`

D175 commitments are retained unchanged:
- A: `2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007`
- B: `07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95`

## Frozen execution

Unchanged from D175:
- fresh V2 batch IDs A/B
- Code9/Fly1 only
- B = NOT_MATCHED
- 448 episodes/batch
- fresh A/B generation, no replacement/top-up/exclusion
- one pass only
- manual rerun prohibited
- 600.0 s child CPU hard ceiling
- 64 MiB RSS hard ceiling
- 10 s tick watchdog = hang/safety only
- unchanged timer qualification
- generation seals before execution
- run-output + analysis-input seals before reveal
- no S80 inference in S70
- no V1 custody reuse/reveal

Machine comparison confirms all D175 scientific/execution sections are identical.

## Plan verification

Pinned CPython 3.14.4:
- JSON parse = PASS
- semantic sections = PASS
- `verify_plan()` = PASS
- tracked tree clean = PASS

Plan bytes: 12,552
Plan SHA-256:
`cfdc4ea99c545c8c8fc537e1604e0dbb45e1f4c7566e23915e68ec50ed707df0`

## Boundary

At D179:
- D175 external secrets still exist and are unrevealed
- commitments retained
- V2 A/B generated = NO
- V2 controller execution = NO
- S80 = NO

**Exact next:** commit/push D179. Only after `origin/main` contains D179 may
fresh V2 A/B be generated exactly once from the retained D175 commitments.
Seal generation hashes before controller execution.
