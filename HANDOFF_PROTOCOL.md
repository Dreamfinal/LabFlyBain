# Handoff Protocol

## On session start

1. Follow `AGENTS.md`.
2. Confirm `current_state.md` agrees with git history/status.
3. Work only inside the active state's allowed scope.
4. If state and repository evidence conflict, stop the experiment path and repair the checkpoint first.

## During work

Create or append a dated file in `journal/` at meaningful checkpoints. Capture:
- intent of the work block;
- files/configs/data changed;
- commands or runs that matter;
- measured evidence;
- failures/blockers;
- decisions proposed or made.

Update `current_state.md` whenever a state transition occurs or a new session would otherwise have to rediscover meaningful work.

## Before handoff

`current_state.md` must contain:
- current state and status;
- what is complete;
- what is not complete;
- blockers/risks;
- exact next action;
- journal/result files that must be read next.

Do not place long reasoning or raw logs in `current_state.md`; link to the journal/result artifact instead.
