# D-073 — Exact A5 Protocol V1 freeze and sole-active S20 transition

Date: 2026-10-05 (Asia/Bangkok). Transition: **S10 -> S20 — EXPERIMENT_LOCKED**.
Base: `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884` (D-072).

## Owner approval and checkpoint boundary

Owner/GPT final review passed. Owner explicitly approved freezing the exact D-072
A5 Protocol Candidate V1 as **A5 Protocol V1**, with no substantive changes,
and A5 as the sole active protocol/experiment for the canonical state machine.
Dedup/Novelty B is planned/deferred + unfrozen, without an active state. Returning
to Dedup requires new S10 protocol work. Owner also required this session to end
after the documentation/state checkpoint: no implementation starts here.

## Exact content identity

The [freeze manifest](../experiments/LAB-001-fly-characterization/manifests/a5-protocol-v1-freeze.json)
references the original [content](../experiments/LAB-001-fly-characterization/A5_PROTOCOL_CANDIDATE_V1.md),
without rewriting, renaming or modifying it.

| Pin | Value |
|---|---|
| D-072 commit | `9672f30f2fcbb3bb89c29af6dcc5a510a22a1884` |
| Git blob (SHA-1 object format) | `606ff3c418b1dd3bcb75d3cf348ae3c38352854d` |
| Raw blob SHA-256 | `797fc65bdd50e917424e8e56a114ad3723a2a637eff213d1a2aac4d492ecb739` |
| Byte count | 34,270 |
| Encoding / newline | UTF-8 / LF |

All substantive choices, including algorithm, stream recipe, calibration/threshold
procedure, budgets, metrics and gates, remain exactly those bytes. The filename,
candidate header, pending-approval wording and earlier S10 lifecycle statements
remain historical text. D-073 supersedes only that lifecycle/approval metadata;
it does not create a revised execution edition. The deferred Dedup planning text
does not establish a second active state. Canonical scope is in current_state and
STATE_MACHINE, with manifest reference, not the historical candidate status header.

## State and evidence meaning

S10 exit is satisfied by owner approval of the exact hypothesis, competitors,
dataset plan, metrics, resources and stop criteria. Canonical active experiment
is `LAB-001-A5-habituation-renovelty`, protocol `A5_PROTOCOL_V1`, state S20.
Other characterization hypotheses remain backlog; semantic Dedup stays unfrozen.
Luna and Code/EventGraph angle route remain paused. A5-Engineered is not a
contestant; LPLC2 v3.1 is not main A5-Fly or an added V1 third contestant.

**Protocol freeze is not a benchmark result. AL2020 local reproducibility has
not been proven. No comparative advantage or semantic dedup claim is made.**
Code/Fly implementations, calibration choices, dataset byte seals and runtime
conformance remain future deliverables at their sequential states.

## Startup, changes and completion evidence

Read mandatory repository startup and referenced D-070–D-072 checkpoints, plus
HANDOFF_PROTOCOL. External TopTeam bootstrap reported repo_files_created=0.
Startup clean main at D-072; fetch succeeded and divergence was 0/0. Read-only
Git extraction verified the D-072 blob and exact working-file byte equality.

Documentation/state changes only: freeze manifest, current_state, STATE_MACHINE,
ROADMAP, LAB_CHARTER, lifecycle notices on two broad D-070 plans, this journal,
append-only DECISIONS. Original protocol and D-070–D-072 journals/decisions are
unchanged. No model, generator, harness, contestant code, data, calibration,
test suite or benchmark executed/changed; no subagent/Luna invoked.

Completion verification: exact protocol bytes/blob/hash/size, documentation-only
diff, append-only decisions, historical artifacts unchanged, local links, sole
active scope, S20 metadata and whitespace. Commit/push and clean main/origin
equality close the checkpoint; final Git identity/check evidence is retained in
external `artifacts/a5-freeze-d073/documentation-audit.json` to avoid a self-referential
commit hash inside the committed journal.

## Exact next action — new Codex session

End the D-073 session after coherent commit/push. In a **new Codex session**, follow
mandatory startup, verify the manifest against the exact pinned Git blob and then
**S20: build the deterministic generator/schema/harness according to frozen A5
Protocol V1 only, without changing protocol choices**. Keep permitted shared
payload separate from raw vectors/labels, and generate/seal deterministic splits
as prescribed. S20 does not authorize contestant implementation or calibration.
Dataset/schema reproducibility is the S20 exit; S30 validation, S40 Code, S50 Fly,
S60 conformance and S70 benchmark remain sequential. If a frozen choice proves
contradictory, stop and record versioned protocol work rather than inventing a fix.
