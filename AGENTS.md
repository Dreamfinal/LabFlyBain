# LabFlyBain — Agent Entry Point

This repository is a long-running R&D lab operated across multiple AI-agent sessions.

## Mandatory startup sequence

Every new session MUST do these steps before changing code, data, experiment parameters, or results:

1. Read `current_state.md` first.
2. Read `ROADMAP.md` for business context, research goals, planned labs, and long-term direction.
3. Read `STATE_MACHINE.md` and obey the allowed work for the current state.
4. Read `LAB_CHARTER.md`.
5. Read `DECISIONS.md`.
6. Read journal/checkpoint files referenced by `current_state.md`.
7. Inspect `git status` and the latest commit.
8. Continue from the recorded next action; do not reconstruct state from chat history.

## Source of truth

- Repository files are authoritative; chat history is not.
- `ROADMAP.md` is the durable project/business/research overview.
- `current_state.md` is the single canonical active-state pointer, not a diary.
- `DECISIONS.md` is append-only for durable decisions and rationale.
- `journal/` contains session/checkpoint detail and evidence.
- Raw proprietary datasets must not be committed unless explicitly approved.

## Execution tools

Use one primary path per task:
- **Serena** — repository/code structure, semantic inspection, and precise edits.
- **RDC Local** — filesystem, shell, processes, environment setup, and data-processing CLI work.
- **Rex Desktop** — GUI/UI Automation/vision only when structured tools or CLI are not appropriate.

Prefer semantic/structured operations over CLI, and CLI over GUI interaction.

## State discipline

Do not skip states. Transition only when the exit criteria in `STATE_MACHINE.md` are satisfied.
Update `current_state.md` after every state transition and any meaningful checkpoint another session would need.

## Checkpoint discipline

There are no separate active handoff documents. Do not look for or resume work from
historical `*HANDOFF*` files. If an old journal, decision, or manifest names one,
treat that reference as historical evidence recoverable from Git history, not as
current instructions.

Before ending a coherent work block:
- record evidence in `journal/`;
- update `DECISIONS.md` only for durable decisions;
- update `current_state.md` with the current state/status, what is complete,
  what is not complete, blockers/risks, exact next action, and only the
  journal/result files the next session actually needs;
- keep long reasoning and raw logs out of `current_state.md`;
- run state-appropriate completion checks;
- inspect Git status and preserve unrelated work;
- commit and push when the checkpoint is coherent.

On every new session, follow the mandatory startup sequence above and continue
only from the exact next action in `current_state.md`.
