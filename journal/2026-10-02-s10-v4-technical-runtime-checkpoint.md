# S10 v4 technical and runtime checkpoint

## Intent and startup

Continue the exact action in repository current_state.md. Read AGENTS, current state, ROADMAP, STATE_MACHINE, LAB_CHARTER, DECISIONS, referenced journals/manifests and CODEX_HANDOFF_V4. Git fetch succeeded; main and origin/main matched startup commit 226a6511e5c35cb34ce97d5dfcb6341c7179761b and the tree was clean. Full unittest suite: 170 tests passed using Python 3.14 with PYTHONPATH=src. External TopTeam context resolved for LabFlyBain; no team coordination files were created in this repository.

## Technical proposal deliverables

- PROTOCOL_V4.md: exact raw-feed boundary/identity, chronology, new coverage-only selection, matching, costs/transforms, gates and stopping rules.
- ALGORITHM_SPEC_V4.md: explicit Code families and independent Fly sensory/circuit equations, grids, initialization, ties, evidence selection and resource accounting.
- GOLD_PROMPTS_V4.md: two independent non-Luna high-reasoning reviews plus adjudication; evidence-only gold and blinded semantic matching, process/path isolation.
- LUNA_PROMPT_V4.md and luna_output_schema_v4.json: causal private state and bounded WATCH/SIGNAL output; no referee intelligence.
- technical_config_v4.json: machine-readable S10 proposal with source/ledger/topology pins; not frozen.
- manifests/raw-news-v4-contamination.json: conservative filename/old-manifest-only contamination ledger.

Owner explicitly selected GPT-6 Luna High in this session. D-050 records that choice. Historical news remains the acquisition/replay strategy; HN/live social collection is still deferred, and no new live-news collector was started.

## Evidence and independent checks

A read-only coverage investigation counted 7,857 ZIP filenames / 331 dates, using no new ZIP or sidecar content. Every startup cached date is excluded conservatively. Existing journal evidence shows FNSPID normalized millions of news titles during 2018–2023, so new dates must also avoid those calendar years. The local cache cannot supply an untouched continuous 8-hour scored window; availability checks for new historical archive dates are needed. Proposed windows use 2024/2025/2026-through-September-30 only, with deterministic hash ranking and HEAD-only coverage qualification.

Raw GDELT PAGE_TITLE is available in Extras; the old text_surface is only that title, not a historical article body. V4 text is null rather than filling it with current-page content or derived organizations/themes. The old source|URL|title content dedup and issuer partitions cannot be reused as referee preprocessing. V4 preserves distinct provider records and gives the same unpartitioned raw bytes to all contestants.

Independent protocol review found and corrected: stale Luna version, a Luna-only scoring phase flag, understated chunk call count, an FP loophole for ineligible predictions, ambiguous algorithm equations/evidence selection, missing guard/parser pins, cross-corpus contamination, schema/state limits, and queue-delay gaming. TimeScore now uses operational delay including simulated backlog and actual compute, with raw event delay reported separately. Cheap Code/Fly lexical relation output has an explicit semantic ceiling; judges must not enrich their outputs. Reviews are checks of the proposal, not gold construction or data inspection.

## Runtime investigation and remaining gate

CLI version 0.147.0 is installed and logged in using ChatGPT. Its catalog advertises GPT-6 Luna and High. CLI configuration supports replacement model instructions, no user config, ephemeral isolated cwd, disabled web, and feature disables. App-server dynamicTools=[] does not disable built-in native tools.

External-only offline synthetic capture of the outgoing Responses request confirms gpt-6-luna / high, but the first capture still contains request_user_input and apply_patch definitions. This capture uses a mock local provider with no real inference and no credentials in recorded request bodies. It is not proof of strict tool-off configuration. The runtime investigator is checking a custom model catalog/feature configuration to remove the remaining native definitions; a real synthetic Luna smoke follows only when that preflight passes. No model inference with new news has occurred.

External research artifacts are under the LabFlyBain external workspace artifacts directory, including coverage-v4.json and runtime-investigation/. Only scientific hash/selection metadata is stored here. Effective settings, zero exposed tools, inherited-instruction isolation, actual usage, byte limits and hostile-input behavior must be attested before closing S10.

## State and exact next action

Remain S10 LAB_READY. Complete strict GPT-6 Luna High tool-free/isolated synthetic transport attestation and metadata-only historical archive coverage selection. Resolve any remaining proposal discrepancies, then pin the full protocol/config/prompts/schema/ledger/timestamps, append a freeze decision and transition to S20. Only then implement raw acquisition/replay; S30 blind gold must precede S40 Code + actual Luna baselines, then S50 Fly and S60 fairness before one-shot holdout. Do not skip those gates.

Validation so far: full existing tests 170/170 passed twice; git diff --check passed. No v4 data content, gold, tuning, contestant benchmark or holdout has been opened/run.

## Coverage qualification and runtime audit correction

The first eligible deterministic-ranked date for each split passed HEAD-only availability: development 2024-01-26, tuning 2025-12-26, holdout 2026-06-23. Every split has 40 available archive timestamps (120/120 HTTP 200), 14:15 through next-day 00:00 UTC. No selected ZIP GET, body, headline or v4 gold/result inspection occurred. Full metadata evidence is manifests/raw-news-v4-selection.json; status is still proposed until the S10 exit envelope pins it. Existing 2018/2019/2020 final dates remain excluded.

Subsequent offline configuration removed native tool definitions (tools=[]), but independent review demonstrated that its request input still contained TopTeam AGENTS, the skills catalog, permissions and environment context. Two actual default-provider synthetic ticks had completed before that audit; their request-isolation status must not be reported as passed. The investigator's original external attestation also admitted the union of tick1+tick2 IDs during its tick1 check and hard-coded approximate wall times; it is superseded for qualification by luna-v4-original-smoke-audit.json in the external runtime-investigation directory.

Root independently recomputed JSON Schema/UTF-8 byte limits, cumulative causal evidence (tick1 IDs only for tick1), actual datetime bounds, exact previous-state replay, usage and file hashes. Both observed outputs pass those output checks, and the second invocation replayed the first private state exactly (627 UTF-8 bytes). Observed usage: tick1 input 5,350 / output 500 (reasoning 92 included); tick2 input 5,480 / output 849 (reasoning 256 included), cached input 4,864. These are synthetic unqualified-runtime costs only, never benchmark or feasible-latency claims. No tool-call item appeared; that does not prove tool unavailability on actual calls. Startup fallback metadata for gpt-5.6-luna requires correction/explicit interpretation before qualification; no alternative model is authorized.

Recovery is offline first: sanitize the child process's Desktop bridge/session environment, disable host skill discovery, replace instructions and prove the outgoing request contains only the permitted inference envelope. Another real synthetic check is allowed only after that preflight. Persist actual monotonic elapsed measurements, validate each tick against its own observed prefix, and generate attestation directly from evidence rather than hard-coded placeholders. No scientific state transition occurred.

V4 scientific files now have explicit UTF-8/LF Git attributes to preserve exact pins across Windows checkouts; proposal hashes were refreshed after line-ending normalization. Existing parser/topology content is unchanged. Lifecycle snapshot tests were updated to allow valid subsequent v4 states while retaining historical artifact and owner-intent checks; they must not force every future checkpoint to remain the original S10 design-handoff status.

Corrected original-runtime preflight metadata is preserved as manifests/raw-news-v4-runtime-preflight.json, without inherited instruction bodies, auth, or raw execution logs. The source logs remain external. Root independently recomputed candidate calendars, exclusions and SHA-256 ordering: all three selected dates are the first eligible ranked date of their period. Full suite again passed 170/170 and proposal pins / 120 HEAD records passed integrity checks. These are preparation checks, not scientific performance results.

## Offline recovery checkpoint

Checkpoint 1ef855796124a2aa9cf5625bcfbaace6877e52b0 was committed/pushed; main matched origin/main and working tree was clean. Two offline recovery attempts subsequently narrowed the isolation issue: (1) sanitized child environment plus fresh CODEX_HOME, ignore-user-config/rules, skip_host_skill_discovery and project_doc_max_bytes=0 removed TopTeam/AGENTS but still injected skills, permissions and environment; request model gpt-6-luna/high/tools=[]; (2) fresh app-server with empty capability roots/environments/dynamic tools removed permissions/environment but retained skills and exposed multi_agent_v1/get_goal/create_goal/update_goal. Neither made a real provider/model call. Top-level include_skills_usage_instructions was explicitly ignored by app-server.

Preserved external evidence: runtime-investigation/recovery/offline-clean-request-summary.json, request-capture-recovery.json, appserver-request-capture.json and their runners. This disproves environment-only contamination; remaining host/session skill injection needs a supported control or direct request transport. Per external TopTeam session policy after two meaningful failed diagnostics, the rotation helper requested RECOVERY and a fresh Astra-medium context was assigned this bounded prerequisite. Its scope is offline only until a clean request is independently checked. The scientific contestant remains GPT-6 Luna High, and scientific state remains S10. No new news or holdout access is permitted by this recovery.

## Clean request recovered; actual-authentication gate remains

Fresh recovery succeeded with a combined change: explicitly disable discovered skills by path and apply the complete feature-disable map at thread creation. Root independently reran verify_preflight.py: 15/15 assertions pass. Exact model/effort gpt-6-luna/high, replacement Luna instructions, strict output schema, sole synthetic user message, no developer/system/history inputs, tools=[], no inherited instruction sources and provider fallback disabled. The installed binary now reports 0.159.2, whose SHA is preserved; runtime qualification must pin the current binary rather than mixing old-version evidence.

Scientific offline attestation is manifests/raw-news-v4-runtime-isolation.json. Reproducer/request/RPC/event evidence and RECOVERY_REPORT.md remain under external artifacts/fresh-runtime-recovery. The mock stream intentionally ends without response.completed; this is request-construction success, not inference success or a latency/token measurement. No credential, news, gold or holdout was read during recovery.

Next bounded action uses existing supported native login/authentication with an outgoing request guard, first reproducing the clean envelope without forwarding. Only then permit at most two actual synthetic Luna calls with monotonic elapsed measurements, provider-reported identity/usage where present, strict causal output checks and exact private-state replay. No global config/auth modification, copied credentials, internal-only auth RPC, alternate model or news input is authorized. S10 remains active until that real qualification and complete scientific pins pass.

## Native auth audit and explicit transport-filter proposal

Supported native loader supplies authentication (ChatGPT mode confirmed, no credential value copied/read into reports). Native WebSocket mock captures gpt-6-luna/high, exact scientific prompt/schema and tools=[], but adds the global AGENTS override as a second user item. A targeted user_instructions override is explicitly ignored by installed 0.159.2; no supported corresponding instruction-suppression input exists in the inspected schemas. All mock requests were rejected locally; no additional actual provider calls occurred. Scientific audit metadata: manifests/raw-news-v4-native-auth-audit.json; full rejected captures remain external.

Before freezing, the runtime proposal is amended to allow an explicit audited transport operation: remove exactly the known global-header input[0] after exact structure/text checks, then validate the complete outgoing request against the canonical input and strict scientific settings. This is a documented instruction removal, never news/state processing or silent correction of unexpected input. Root independently confirmed the static deletion on captured native data preserves canonical synthetic bytes and every other body field. Independent review conditionally accepted the design with exact pinned immutable content, current dynamic routing-id/time validation, full observed item/pre/post hashes, AST-only deletion, launched-client binding, fixed verified normal upstream, in-memory credential forwarding and fail-closed/no-unknown-retry behavior.

Remaining bounded implementation verifies default native routing using a deny-only preconnection with no turn/start, then runs a fresh guard mock and independent review before any real synthetic forwarding. No transplanted token into a different OAuth route, global AGENTS/auth edits, credential copy, new user sign-in or owner chat replacement is needed by this proposed path. Source/config/header pins and two actual synthetic calls remain pending, so S10 is unchanged. Owner asks to continue in this session; active work continues here with bounded fresh-context assistance.

## Fresh native guard mock and retained-body review

A fresh native-auth loopback capture reproduces a 10,978-byte global-header text, SHA-256 21c7453862839eb59828385714d1a72a9966e7705a991a18609af487c56625c7. The earlier 11,023-byte/dc8e2c6e proposal pin was not reproducible; the production guard correctly rejected it. This unfrozen proposal now uses the fresh observed pin. No content-based data selection or scientific result influenced this amendment.

The external guard report GUARD_MOCK_PASS_PIN_DISCREPANCY passes 23 mechanism checks, including exact input[0] deletion, trusted native RPC turn binding, precommit zero-forward, postcommit abort/no second forward, PID/path/one-use and a real WebSocket redirect test with zero connections to the redirect target. These are loopback mock checks, not provider inference. The default native authority chatgpt.com:443 was observed via denied CONNECT before turn/start; its full Responses path remains a source/configuration policy, not verified provider reachability.

Independent review found a remaining retained-body template gap: modified store/include/client_metadata values were accepted. The proposal now explicitly requires all retained fields and metadata keys to match their pinned template, with only enumerated trusted RPC/session-bound dynamic values permitted. The bounded external worker is correcting this and rerunning a fresh native production mock without fixture overrides. No additional real calls are authorized before that review passes. State remains S10, and no selected news content has been opened.

## Settled native guard mock passes independent review

Complete retained-body/dynamic binding corrections pass 25 direct and 8 network checks. The fresh native-app-server -> Windows TCP-owner PID guard -> loopback mock integration passes: prewarm rejected without upstream forwarding, one sanitized turn reaches the mock and completes, and authorization is recorded only as presence. Guard source SHA-256 b4219d30848685a8c5c11e83b6016ee7731463e204781262b1c58c003e6c4cb7 matches authoritative report and integration pins. Independent read-only review reproduces the formerly accepted mutations as rejections and clears the gate. Scientific metadata: manifests/raw-news-v4-native-guard-mock.json.

Production must use the reviewed Python GuardConfig API with allow_native_prewarm=True and allow_loopback_mock=False; the guard CLI default prewarm=False is unsuitable for the observed native client. The one local prewarm exception never reaches the provider or permits a second inference request. The mock native exit code is a harness/empty-mock-output result, not successful actual inference.

Root authorizes only two fresh actual synthetic ticks through the fixed normal native endpoint, standard untouched authentication and reviewed guard. A failed/unknown first attempt stops without retry. Tick2 must replay exact tick1 private-state bytes; runtime validation checks each causal prefix, schema/byte/datetime limits, provider usage and actual monotonic timings. No new news/gold/holdout or contestant benchmark is authorized in S10. Actual results remain pending at this entry.

## Real-launch constructor block before inference

The first real-mode launch stops before any provider request: context_window_id, stream-request-start-ms and turn_started_at_unix_ms are generated within the outgoing native request and are not available as exact trusted RPC pins. Old sourceb4219d's mock pass does not prove its strict real constructor can launch. No actual call, news access or scientific transition occurred.

Independent review permits a narrowly explicit require_trusted_telemetry=False constructor mode. Preserve exact RPC turn/session/thread/installation/window identities, complete static/body template, PID/one-use/no-redirect checks. Label the three fields native-observed and unverified; check UUIDv7/identity-distinction/uniqueness, fresh nonfuture launch bounds (900 seconds), finite integer/decimal milliseconds and at most60-second mutual stream/turn distance. These values never measure inference latency or provider identity. Persist actual monotonic clocks. Changed sources require fresh mutation/native mock and independent review before reactivating the maximum-two-synthetic-call authorization. The unfrozen proposal now documents this distinction explicitly.

## Explicit zero-skew telemetry fallback reviewed

Changed guard source9a798463da35f5e34d111520696382d4890d310fa06d01b0ef0a3961cd49855e passes34direct and8network checks plus fresh native PID-bound integration. Independent changed-source review passes. The three native-observed telemetry fields are not RPC-verified or inference-time measurements. Future skew is exactly0; deterministic+1ms mutations for each field reject. Fresh native values relative to mock capture were context-114ms, stream-1ms, turn-16ms, mutual stream/turn15ms. This integration observed0optionalprewarm frames; no claim of rejecting an absent frame. Zerooroneprewarm is permitted, with rejection before upstream ifpresent. Updated scientific metadata pins this exact source/report.

Root reactivates only the separately bounded two actual synthetic ticks through this reviewed Python API guard. No actual results are claimed at this entry; no new news content or state transition occurred.

## Real launch stops at upstream handshake; fresh-root handoff

One actual synthetic launch was attempted; zero model completions, no tick2. Guard removed exactly one pinned header locally, then WebSocket connect raised InvalidStatus. The guard blocks reconnects and stops. Source-flow audit places connect before upstream.send: no model body was sent. Original external report has inconsistent real_forward_performed flags (topfalse/ticktrue); the tick flag treats sanitization as forwarding and is rejected. The handshake itself contacted the provider. No HTTP status was retained, so do not guess404/auth failure, infer model usage/cost or claim successful inference. Actual monotonic launch elapsed31.2746661seconds is a failed transport diagnostic, never benchmark latency.

Root found guard/launcher URI /backend-api/codex/v1/responses differs from the documented /backend-api/codex/responses policy. The earlier deny-only authority probe did not verify a full path. Scientific audit: manifests/raw-news-v4-native-real-attempt.json. Exact next action is installed-native mirrored-default-base loopback path verification, source-bound correction/review/mocks and safe integer-status/body-send accounting BEFORE any fresh real qualification. No new news/gold/holdout was accessed and no protocol freeze or state advance occurs.

Per owner TopTeam lifecycle after two compactions, external fresh-root handoff was updated and the rotation helper requested RECOVERY (fresh Astra medium). No new owner chat was created. The owner need not manually create a Luna contestant chat: its protocol already uses fresh per-chunk native invocations with byte-exact private-state replay. This handoff concerns the root/controller session.

Independent final audit confirms InvalidStatus occurs before request-body send,5native reconnects are blocked with no additionalprovider forwards, and originalattempted_call_charged=true has no billing evidence. Corrected metadata explicitly records handshakeattempted=true/succeeded=false/body_sent=false/inference=false/charged=null. Offline endpoint path verification remains required; do not retry the currentv1 URI.
