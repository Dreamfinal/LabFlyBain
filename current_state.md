---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: raw_news_arena_v4_technical_runtime_gate
last_updated: 2026-10-02T14:21:14+07:00
repo: Dreamfinal/LabFlyBain
local_path: C:\Users\Topkisser\Documents\AI_Workspace\Projects\LabFlyBain
---

# Current State

## Objective and owner constraints

D-049 remains binding: CODE-STRONG-v4 vs FLY-BIO-v4 vs **GPT-6 Luna High** independently discover relations/matrices, normality, WATCH and SIGNAL from identical chronological raw historical news. D-050 records the owner's explicit GPT-6 version selection. No local LLM substitution.

Use old-news archive replay; prospective HN/social collection is deferred Phase B and must not delay this POC. Referee supplies raw identity/time/source/title/URL only (text null when unavailable), never matrices/topics/embeddings/N/S/B/baselines/SignalScore/growth/novelty/WATCH/SIGNAL/SEC/market/future inputs. Code builds its own logic; Fly has an independent sensory frontend and pinned FlyWire v783 LPLC2-to-DNp01 per-edge circuit. WATCH is first-class; no route-minimization objective.

## Active state boundary

Remain **S10 LAB_READY**. Technical deliverables below are a reviewed proposal, not a frozen protocol or permission to implement contestants. No v4 raw story content, gold, tuning, benchmark or holdout has been opened/run.

Allowed now: finish technical freeze, metadata-only archive availability checks and synthetic Luna runtime feasibility. Do not implement raw replay before S20. Follow S10 -> S20 acquisition/replay -> S30 blind gold -> S40 Code + actual Luna -> S50 Fly -> S60 all-three fairness -> S70 untouched holdout once -> S80 analysis -> S90 decision.

## Verified completed work

- Latest offline recovery: 170 existing tests and 10 startup scientific pins pass; guard mechanics pass 59 checks plus native loopback mock, but final production review remains unapproved. Owner D-051 retires that path and selects simple direct native execution. See manifests/raw-news-v4-offline-recovery.json and journal/2026-10-02-s10-v4-offline-recovery.md.

- Mandatory startup read repository sources and referenced handoff/journals/manifests. Fetch origin succeeded; clean local main matched origin/main at startup commit 226a6511e5c35cb34ce97d5dfcb6341c7179761b.
- Existing unittest suite passed 170/170; git diff --check passed.
- Exact technical proposal: PROTOCOL_V4.md, ALGORITHM_SPEC_V4.md, GOLD_PROMPTS_V4.md, LUNA_PROMPT_V4.md, luna_output_schema_v4.json and technical_config_v4.json.
- Independent protocol review corrections addressed model pin, phase metadata, chunk costs, all-unmatched FP counting, equations/initialization/evidence ties, parser/source pins, blind reference prompts, byte/schema limits and queue-delay scoring.
- Conservative metadata-only inventory: 7,857 existing GDELT ZIP names / 331 date prefixes excluded or uncertain. Prior FNSPID 2018-2023 calendar range is excluded across corpora. Scientific ledger: manifests/raw-news-v4-contamination.json.
- Coverage-qualified historical dates: development 2024-01-26, tuning 2025-12-26, holdout 2026-06-23. The first deterministic-ranked eligible candidate in each period passed all 40 HEAD checks (120/120 HTTP 200). Exact timestamps and HEAD evidence are in manifests/raw-news-v4-selection.json. No content-based selection or replacement after content.
- Offline synthetic capture has requested gpt-6-luna, high and tools=[], but independent audit found inherited TopTeam/skills/context. Two real synthetic calls produced schema-valid causal outputs and exact private-state replay; they do NOT qualify the runtime gate. Their tool availability/effective settings and reproducible wall timings remain unresolved. No news was included in these calls.
- Fresh recovery now passes 15/15 independently rerun offline request-isolation checks: exact gpt-6-luna/high, exact prompt/schema, sole synthetic user input, tools=[], no inherited instruction messages and provider fallback disabled. CLI binary reports 0.159.2; do not mix it with the original 0.147.0 evidence. Scientific metadata: manifests/raw-news-v4-runtime-isolation.json. Actual authenticated inference remains unqualified.
- Native authentication works through its unchanged standard loader, but its local request builder adds a pinned global AGENTS header. The tested user_instructions override is explicitly ignored. A reviewed exact-header-only transport filter is now an unfrozen S10 proposal; independent static deletion checks preserve all canonical input/state and retained fields. The final guard now passes 34 direct and 8 network checks plus real native-app-server -> PID-bound guard -> loopback integration. Independent review passes complete retained-body/dynamic bindings and settled source pins; Actual provider qualification remains pending; the first real launch stopped before forwarding because three telemetry exact pins are unavailable in RPC. The explicit structural/freshness-only telemetry fallback now passes fresh source-bound mock/native integration and independent review, with zero future skew. The fresh real launch then failed at upstream WebSocket handshake (InvalidStatus); zero model completions, tick2 not attempted. URI/counter discrepancy audit is manifests/raw-news-v4-native-real-attempt.json. Further real attempts are stopped pending endpoint/source review. The unfrozen header pin was corrected to the reproducible 10,978-byte capture. Native authority was wire-denied; full upstream path remains source/config policy, not proven reachability. Audit: manifests/raw-news-v4-native-auth-audit.json.

## Remaining gates / blockers

- D-051 replaces the custom guard/proxy with direct native execution using a dedicated clean profile and default endpoint. The profile is prepared but not logged in. Use supported native login once, rerun the existing small clean request-isolation check, then two synthetic ticks with exact state, causal schema validation, usage and monotonic timing. No credential copy or existing owner auth/config edits. Historical full-path evidence remains inconclusive and does not need further investigation for the default-native path. No actual successful qualified v4 inference yet.
- Freeze exact qualified timestamps BEFORE reading selected raw content. No qualified date may be replaced based on stories/results.
- Pin complete final protocol/config/prompts/schema/ledger/runtime/selection hashes and record the S10 exit decision. Until this passes, state stays S10.

Primary scoring remains Recall, Precision, MatrixMatchQuality, F2=5PR/(4P+R), DiscoveryScore=100*F2*MatrixMatchQuality. Proposal freezes Overall=70% Discovery +15% Time +15% Cost, operational delay including backlog/compute, explicit illustrative cost conversion and sensitivity, with raw CPU/RAM/calls/tokens/USD always reported. Unknown billing is null, not free. Exact transforms/stop rules are in technical files.

## Exact next action

1. Follow D-051's simple runtime path: the owner logs in once via the prepared external `artifacts/luna-direct/login.ps1` (dedicated profile only). Use direct native app-server/default endpoint, reuse the verified isolated configuration and perform offline preflight after login. Then explicitly authorize at most two fresh synthetic GPT-6 Luna High ticks with exact private state, own-prefix evidence, byte/schema/datetime checks, total usage and perf_counter_ns. Stop on a failed/unknown attempt; no automatic retry, custom proxy, auth copy, alternate model or raw-news access.
2. Retain the completed metadata-only HEAD selection and freeze its exact timestamps with the full S10 envelope.
3. Resolve any remaining technical proposal discrepancy, freeze all scientific pins, append the freeze decision, update this state to S20, journal/test/commit/push and verify clean main==origin/main.
4. In S20 implement/acquire/materialize identical raw replay only; keep holdout raw/gold out of tuning access. S30 blind gold precedes S40 baselines; do not repeat the skipped-Luna gate from v3.1.
5. Continue sequentially to one NEW untouched holdout only after S60; no holdout tuning, no post-result retuning or rerun. Produce the owner Qty/Quality/Time/Cost/Overall report only from complete valid measurements.

## Read next

All experiment-relative paths below are under experiments/LAB-001-market-loom/:
- CODEX_HANDOFF_V4.md and S10_RAW_NEWS_SIGNAL_ARENA_V4.md (owner intent)
- PROTOCOL_V4.md, ALGORITHM_SPEC_V4.md, GOLD_PROMPTS_V4.md
- LUNA_PROMPT_V4.md, luna_output_schema_v4.json, technical_config_v4.json
- manifests/raw-news-v4-contamination.json
- manifests/raw-news-v4-selection.json
- manifests/raw-news-v4-runtime-preflight.json (rejected original runtime qualification; output checks passed)
- manifests/raw-news-v4-runtime-isolation.json (15/15 clean offline checks; actual inference pending)
- manifests/raw-news-v4-native-auth-audit.json (historical rejected unfiltered native request)
- manifests/raw-news-v4-native-guard-mock.json (historical source-bound mock pass; does not qualify real upstream)
- manifests/raw-news-v4-native-real-attempt.json (failed real handshake, URI/counter discrepancy and exact offline recovery action)
- manifests/raw-news-v4-offline-recovery.json (retired guard; owner simplification)
- journal/2026-10-02-s10-v4-offline-recovery.md
- DECISIONS.md — D-049, D-050 and D-051
- journal/2026-10-02-s10-v4-technical-runtime-checkpoint.md
- journal/2026-10-02-s10-raw-news-arena-v4-redesign.md

Historical v3.1 and D-046 are preserved as exploratory/audit evidence only. Never reuse final dates 2018-10-17, 2019-08-21 or 2020-02-18 for final v4 windows, use v3.1 results to tune v4, or resume D-048 local Gemma semantic execution.
