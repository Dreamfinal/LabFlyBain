# Decision Log

Append only. Record durable choices that affect interpretation, comparability, architecture, or future sessions.

## D-001 — State-machine operation
**Date:** 2026-10-01
**Decision:** Run the lab through explicit sequential states with `current_state.md` as the canonical handoff pointer.
**Reason:** Work will span multiple AI-agent sessions and must survive context loss.

## D-002 — First experimental field
**Date:** 2026-10-01
**Decision:** The first fly test will target temporal emerging-event / looming detection for investment-news streams.
**Reason:** This is deliberately chosen as a biologically plausible, non-semantic task before attempting harder editorial reasoning.

## D-003 — Strong simple baseline is mandatory
**Date:** 2026-10-01
**Decision:** Compare fly approaches against a strong classical-code detector, not only against an LLM.
**Reason:** A fly solution has no business value if simpler code dominates it.

## D-004 — No experiment yet
**Date:** 2026-10-01
**Decision:** Infrastructure and protocol must be prepared before running LAB-001.
**Reason:** Prevent moving targets, leakage, and post-hoc metric selection.

## D-005 — Durable roadmap
**Date:** 2026-10-01
**Decision:** `ROADMAP.md` is the canonical durable overview for company context, research goals, planned labs, and long-term development direction.
**Reason:** Future sessions must understand why the lab exists and where it is going without relying on chat history.
