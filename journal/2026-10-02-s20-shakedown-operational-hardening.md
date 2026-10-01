# 2026-10-02 — S20 shakedown operational hardening

D-038 adds a resume-safe foreground shakedown supervisor around the frozen D-037 collector.

Added:
- src/labflybain/shakedown_supervisor_v3.py
- scripts/run_protocol_v3_shakedown.ps1
- tests/test_shakedown_supervisor_v3.py

The supervisor:
- derives shakedown start from HN initialized_at_utc;
- persists ignored local state;
- preserves the original 24-hour target on resume;
- does not reset the cursor;
- refreshes HN and GDELT through the existing frozen paths;
- does not daemonize;
- does not auto-freeze T0.

Verification:
- full unittest suite: 154 passed;
- scientific HN cursor remains uninitialized;
- no shakedown state/epoch exists.

Next action remains: commit D-038, then start the real foreground shakedown only when the collector can remain running continuously.
