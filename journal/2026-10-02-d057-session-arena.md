# D-057 — Repository brief and normal Luna High session

Owner explicitly requested a repository task/arena followed by a fresh Luna High session. Implemented `LUNA_SESSION_BRIEF.md` and `session_arena.py`; no new native transport, service or model API. The ordinary session analyzes the existing development news itself. The runner verifies the pinned feed, releases one round, validates/preserves a submission and replays its exact private state before releasing the next round. Rejected answers are retained and stop the run.

Forty development rounds, 686 records; unchanged feed SHA256 `9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7`. Outputs are external under `artifacts/session-arena-v1/luna-development`. Root preparation did not invoke a model or release a development round. No holdout access or gold reset.

Four synthetic checks pass in external `artifacts/session-arena-checks.py`: sequential release and exact memory replay; unknown/future evidence rejection with durable failed state; UTF-8 state byte cap; changed-feed rejection. Fixtures use temporary synthetic feeds, never the actual news arena.

Existing regression suite: `python -m unittest discover -s tests -q` passes 205/205. An initial pytest command found pytest absent; no package installation was needed. `session_arena.py status` reports READY, 0/40 accepted, with no news released. `git diff --check` passes.

D-057 allows this distinct development trial before frozen v4 gold completion. Frozen v4 remains S30, prior gold/diagnostic attempts are preserved, and conversation persistence/missing model-only resource measurements prevent treating this as its final comparable baseline. No winner or formal score is produced by the runner.

Created normal local chat `01a0fd6b-fe52-7c01-b190-48965edcc114`, “Luna High — ลงสนาม LabFlyBain”, with explicit `model: gpt-6-luna` and `thinking: high`. The app has no registered LabFlyBain project; existing Rex project metadata hosts the chat, and its task explicitly binds LabFlyBain's absolute path and BASE_MODEL. No Rex identity is loaded. The contestant-only brief replaces coordinator startup readings under the owner's D-057 scope; no gold/historical outcomes are supplied. This is an actual dispatched session, not a native transport probe.

Next: confirm accepted submissions from external receipts. No further login or native recovery is needed to prepare this route.

The first actual session turn read development round 1 and produced its own discoveries, then stopped on a malformed 63-character evidence ID (schema requires 64). Accepted rounds were 0. The answer is retained verbatim in `rejected-answer.json`, and the rejection was moved to `first-identity-copy-rejection.json`; no future round was released. This is a copying/serialization failure, not a native routing failure.

For the ordinary development trial, allow only malformed evidence-ID copying corrections using records from the already released round, preserving analysis. Follow-up sent to the same requested contestant session to copy IDs programmatically while writing its own JSON and continue. All other validation failures remain fatal. Runner archives subsequent rejected answers/reasons before permitting that narrow correction. An added synthetic check proves that malformed-ID correction retains the rejected output, keeps the same round, and advances only on a valid corrected submission. Focused checks now pass 5/5. The frozen v4 run is unaffected.
