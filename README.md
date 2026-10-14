# LabFlyBain

R&D workspace for testing whether fly-connectome / fly-inspired neural circuits can
improve the Cost–Time–Quality frontier of an AI investment-news pipeline.

## Canonical startup path

For every new agent/session, use exactly this path:

`AGENTS.md` → `current_state.md`

Then follow only the documents explicitly named by `current_state.md` for the
current checkpoint. Do not reconstruct the active task from chat history,
historical experiment folders, or old handoff references in Git history.

`current_state.md` is the single active-state pointer. `ROADMAP.md`,
`STATE_MACHINE.md`, `LAB_CHARTER.md`, and `DECISIONS.md` provide durable
context and lifecycle rules.

## Current program

The sole active canonical experiment is LAB-002 — Social News Radar. The exact
state, blockers, evidence, and next action change over time and are intentionally
not duplicated here; read `current_state.md`.

Historical LAB-001 work remains in the repository as evidence and must not be
mistaken for the active next action.
