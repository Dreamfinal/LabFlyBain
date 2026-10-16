---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-002-social-news-radar
active_protocol: LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT
state_id: S10
state: LAB_READY
status: d192_v3_s10_dual_path_redesign_open
last_updated: 2026-10-16
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# Current state

**LAB-002 S10 / LAB_READY / Protocol V3 DRAFT UNFROZEN. D192 executes the D191 redesign decision by returning LAB-002 from S90 to S10. Historical Protocol V2 remains immutable with INCONCLUSIVE disposition. The V3 hypothesis is a minimal dual-path Fly-inspired radar: retain conservative low-ROUTE primary behavior and add a small causal fast emergency/transient path based on positive surprise relative to internal baseline, with fixed pre-locked arbitration and the same common ROUTE quota. V2 locked A/B is forbidden for V3 tuning. No V3 implementation or benchmark has started. A5 remains S99 archived.**

## Preservation D193 — durable state/winner snapshot before local cleanup (2026-10-16)

A durable preservation snapshot is committed at:
- `experiments/LAB-002-social-news-radar/PRESERVATION_SNAPSHOT_D193.md`
- `experiments/LAB-002-social-news-radar/manifests/d193-project-preservation/checkpoint.json`

It pins the current V3 state, historical V2 result, **best DEVELOPMENT Code17**, **best DEVELOPMENT Fly18**, the distinct locked matched pair **Code9/Fly1**, exact source/result paths and hashes, public V2 regeneration material, and local-cleanup safety notes.

Important cleanup boundary: D180 V2 generated observations/truth are regenerable from the public D183 reveal, but the exact original D181 `A-actions-resources.json` and `B-actions-resources.json` remain local-only raw action/resource/timing traces at D193. Their hashes/seals/results are in Git, but their byte-for-byte raw files were not uploaded because local Rex Desktop Bridge access was unavailable during D193. Do not delete those two files if exact raw-trace preservation is required.

## Active D192 — Protocol V3 S10 dual-path redesign opened (2026-10-16)

D192 executes the D191 S90 decision and transitions **S90 / DECISION -> S10 / LAB_READY** for a new unfrozen protocol.

Active protocol status: **LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT / UNFROZEN**.

The bounded V3 hypothesis is:
- preserve conservative low-ROUTE Fly-inspired primary behavior;
- add one small causal emergency/transient path driven by positive surprise relative to the controller's own baseline;
- freeze arbitration before locked access;
- use the same common ROUTE quota with no hidden extra capacity;
- predeclare cooldown/refractory behavior to bound alert bursts;
- require fresh V3 development and locked material.

**Anti-overfit boundary:** V2 locked A/B may motivate the research question and document the failure, but cannot tune V3 equations, thresholds, grids, arbitration or selection. The literal V2 F4 evaluator rule may not be hardcoded into the controller.

D192 is design-only. No final V3 equation/grid/gate is frozen and no V3 implementation or benchmark has started.

**Exact next:** refine the V3 S10 contract into a freeze candidate with exact fast-channel equations, a small predeclared DEV-only search grid, fresh varied sudden-change/false-alarm generation, fair Code comparator rules, metrics and numeric continuation/kill gates; then independently review before S20.

D192 evidence:
- experiments/LAB-002-social-news-radar/S10_V3_REDIRECTION_D192.md
- experiments/LAB-002-social-news-radar/manifests/d192-v3-s10-redesign-open/checkpoint.json
- journal/2026-10-16-d192-v3-s10-redesign-open.md

## Historical D191 — S90 decision: REDESIGN_AS_NEW_PROTOCOL; fulfilled by D192 S10 reopen (2026-10-16)

D191 chooses the redesign option from the frozen D189 evidence and D190 owner direction.

**Decision: REDESIGN_AS_NEW_PROTOCOL.** Do not pilot Protocol V2 as-is because condition A fails, F4 fails the family guard, and the frozen continuation disposition is INCONCLUSIVE. Do not stop Fly research because Fly1 still reduces pooled ROUTE by 105/208 = 50.4808% and the paired recall deficit is localized to F4.

The new hypothesis is a dual-path Fly-inspired radar:
- conservative primary path preserves low-ROUTE/habituating behavior;
- a separate fast emergency/transient path handles abrupt high-value changes;
- arbitration is frozen before locked access;
- fresh DEV and fresh locked material are required;
- V2 locked A/B is forbidden for tuning or model selection;
- the new controller may not hardcode the literal V2 F4 evaluator rule.

Exact equations, thresholds, grids and new acceptance gates are intentionally deferred to S10.

Protocol V2 remains immutable. D191 performs no retuning, new benchmark or V3 implementation.

**Historical exact next, fulfilled by D192:** LAB-002 returned to S10 for unfrozen Protocol V3 design.

D191 evidence:
- experiments/LAB-002-social-news-radar/S90_DECISION_D191.md
- experiments/LAB-002-social-news-radar/manifests/d191-s90-redesign-decision/checkpoint.json
- journal/2026-10-16-d191-s90-redesign-decision.md

## Historical D190 — Owner accepts D189 and opens S90 / DECISION; fulfilled by D191 decision (2026-10-16)

After D189 independently accepted S80 exit evidence, the owner replied เอาสิ in direct response to the proposed next direction: keep Fly's strong workload reduction but redesign a future version with a separately predeclared emergency/sudden-change path.

This authorizes **S80 / ANALYZING -> S90 / DECISION**.

**Transition-only boundary:** D190 changes no D186/D189 scientific result; it performs no controller rerun, retuning, rematching, protocol implementation, new benchmark or pilot. Protocol V2 remains immutable evidence.

S90 may now choose ship/pilot, redesign as a new protocol, or stop. Any material redesign must return through S10 before implementation, and the V2 locked batches may not be used to tune the new protocol.

**Historical exact next, fulfilled by D191:** S90 selected REDESIGN_AS_NEW_PROTOCOL. A separate S90 -> S10 lifecycle transition is now pending.

D190 evidence:
- experiments/LAB-002-social-news-radar/manifests/d190-owner-accept-d189-open-s90/checkpoint.json
- journal/2026-10-16-d190-owner-accept-d189-open-s90.md

## Historical D189 — Independent acceptance of corrected S80 analysis; fulfilled by D190 owner transition (2026-10-15)

D189 reviews exact committed D188 checkpoint 200d4a5f98e0cc55a0ee34fff1aa9dc19bcdb061 from a new detached Git-clean worktree.

The D187 checkout-byte blocker is closed: D186 analysis worktree SHA, Git-blob SHA and canonical JSON SHA all reproduce 050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c under text eol=lf.

A separately materialized stdlib-only reviewer that does not import the D186 analyzer independently recomputes all locked scoring/bootstrap evidence. Verdict: PASS_ACCEPT_D188_CORRECTION_AND_D186_S80_ANALYSIS with scientific_errors=[] and errors=[].

Scientific result remains:
- Batch A: Code 59/112 vs Fly 43/112.
- Batch B: Code 54/112 vs Fly 38/112.
- pooled: Code 113/224 vs Fly 81/224.
- Fly-minus-Code pooled recall = -1/7.
- 95% CI = [-1/7,-1/7].
- pooled Fly ROUTE reduction relative to Code = 105/208 = 50.4808%.
- F4 = Code 32/32 vs Fly 0/32 and fails the family guard.
- condition A fails; condition B remains NOT_MATCHED.
- CODE_DOMINATES=false.
- continuation disposition = INCONCLUSIVE.

**Independent decision: ACCEPT S80 EXIT EVIDENCE SATISFIED.**

Historical boundary fulfilled by D190: the owner accepted D189 and opened **S90 / DECISION**.

No controller rerun, regeneration, retuning, rematching or new inference is authorized.

D189 evidence:
- experiments/LAB-002-social-news-radar/S80_REVIEW_D189.md
- experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/independent-review.json
- experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/checkpoint.json
- experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/tests.json
- journal/2026-10-15-d189-independent-s80-correction-review.md

## Historical D188 — D186 S80 analysis checkout-EOL pin corrected; accepted by D189 (2026-10-15)

D188 implements only the narrow correction authorized by D187. The exact D186 analysis path is now governed by:

experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json text eol=lf

The D186 analysis raw/canonical SHA remains 050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c. No analysis content or scientific result is changed.

D186 scientific result remains INCONCLUSIVE: pooled Code recall 113/224 vs Fly 81/224; Fly-Code -1/7 with CI [-1/7,-1/7]; F4 guard failure; A fails; B remains NOT_MATCHED; CODE_DOMINATES=false.

**Boundary:** D188 is a reproducibility correction, not S80 exit acceptance. No controller rerun, regeneration, retuning or rematching occurs. S90 remains closed.

**Historical exact next, fulfilled by D189:** fresh independent review passed and accepted the corrected S80 analysis. Owner S90 transition decision is now pending.

D188 evidence:
- experiments/LAB-002-social-news-radar/S80_ANALYSIS_PIN_CORRECTION_D188.md
- experiments/LAB-002-social-news-radar/manifests/d188-s80-analysis-eol-pin-correction/checkpoint.json
- experiments/LAB-002-social-news-radar/manifests/d188-s80-analysis-eol-pin-correction/tests.json
- journal/2026-10-15-d188-s80-analysis-eol-pin-correction.md

## Historical D187 — Independent S80 analysis review BLOCKED on D186 EOL byte pin; corrected by D188 (2026-10-15)

D187 reviews exact committed D186 checkpoint d96938c1816621630baf78e0cc843735798ec9cd from a fresh detached Git-clean worktree with a separately authored stdlib-only scorer/bootstrap implementation that does not import the D186 analyzer.

Scientific recomputation matches D186 exactly: scientific_errors=[], pooled Fly-minus-Code recall -1/7, 95% CI [-1/7,-1/7], F4 guard failure, condition A fails, condition B remains NOT_MATCHED, CODE_DOMINATES=false, continuation disposition INCONCLUSIVE.

**Blocker:** D186 pinned raw analysis SHA 050c9d...5079c. That is the committed Git-blob/canonical-LF SHA, but fresh Windows checkout bytes are CRLF with SHA 65152c...b64e5. The semantic JSON is unchanged; the defect is byte-level EOL reproducibility.

**Verdict: BLOCK S80 EXIT ON D186 ANALYSIS WORKTREE EOL PIN.**

No controller rerun, batch regeneration, retuning, rematching or scientific result change is authorized. S90 remains closed.

**Historical exact next, fulfilled by D188:** the narrow LF/EOL checkout-byte pin correction is now applied; fresh independent review remains required.

D187 evidence:
- experiments/LAB-002-social-news-radar/S80_REVIEW_D187.md
- experiments/LAB-002-social-news-radar/manifests/d187-independent-s80-analysis-review/independent-review.json
- experiments/LAB-002-social-news-radar/manifests/d187-independent-s80-analysis-review/checkpoint.json
- experiments/LAB-002-social-news-radar/manifests/d187-independent-s80-analysis-review/tests.json
- journal/2026-10-15-d187-independent-s80-analysis-review.md

## Historical D186 — Protocol V2 S80 locked analysis complete; blocked by D187 EOL-pin review (2026-10-15)

D186 analyzes only the already sealed Protocol V2 evidence under the D185 owner authority. External D180 visible/truth bytes and D181 A/B action/resource outputs reproduce every frozen hash; D183 reveal and D184 exit evidence remain pinned.

Locked quality result:
- Batch A: Code 59/112 recall vs Fly 43/112; Fly-Code = -1/7.
- Batch B: Code 54/112 recall vs Fly 38/112; Fly-Code = -1/7.
- Pooled: Code 113/224 vs Fly 81/224; Fly-Code = -1/7.
- Pooled Code route = 1248/229376; Fly route = 618/229376.
- Fly pooled route reduction relative to Code = 105/208 = 50.4808%.

The fixed 10,000-draw addressed bootstrap gives pooled 95% CI `[-1/7,-1/7]`. F4 is Code 32/32 vs Fly 0/32 with pooled exact McNemar `1/2147483648`; it fails the <= -0.10 family guard. Other family paired recall differences are exactly zero.

Condition A fails the recall, CI, batch-direction, 5/7-family and family-guard gates. Condition B remains the DEV-frozen `NOT_MATCHED` and cannot be promoted. `CODE_DOMINATES` is not established because Code also has a higher route fraction on A and B is not a second matched operating point. Frozen continuation disposition: **INCONCLUSIVE**.

All V2 hard resource gates remain valid. CPU comparison remains UNQUALIFIED (0/448 CPU-qualified episodes for both policies in both batches), so no CPU-speed claim is made.

D186 analysis SHA: `050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c`. A deterministic repeat is byte-identical and frozen D124 contract tests pass 22/22.

**Boundary:** D186 is analysis, not an S90 decision. No real-world effectiveness claim follows from this synthetic result.

**Historical exact next, fulfilled by D187:** D186 was committed/pushed and independently recomputed; review found a narrow EOL byte-pin blocker requiring correction before S80 exit.

D186 evidence:
- `experiments/LAB-002-social-news-radar/S80_V2_LOCKED_ANALYSIS_D186.md`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/tests.json`
- `journal/2026-10-15-d186-s80-v2-analysis.md`

## Historical D185 — Owner accepts D184 and opens S80 / ANALYZING; fulfilled by D186 analysis (2026-10-15)

The owner explicitly replied `โอเคงั้นต่อ s80 เลย` after D184 independently accepted the Protocol V2 S70 exit gate. This authorizes the canonical transition **S70 / RUNNING -> S80 / ANALYZING** only.

**Transition-only boundary:** D185 performs no controller rerun, batch regeneration, Code/Fly change, locked quality metric, bootstrap, continuation, dominance or winner analysis. Condition A remains frozen Code9/Fly1; condition B remains frozen NOT_MATCHED.

**S80 authority after D185 is committed/pushed:** analyze only the already sealed Protocol V2 evidence pinned by D181/D183/D184; reproduce the V1 section 5 inference contract retained by V2; compute batch and pooled recall/route metrics, the fixed 10,000-draw addressed bootstrap, nearest-rank confidence intervals, family guards and the predeclared continuation disposition. Protocol V2 resource validity remains 600s child CPU / 64 MiB RSS; comparative CPU remains unqualified where the frozen timer rule fails.

**Still prohibited:** controller reruns; batch regeneration/replacement; Code/Fly/hybrid retuning, reselection or rematching; promoting condition B; inventing new metrics/thresholds; S90 before S80 analysis plus independent review are frozen.

**Historical exact next, fulfilled by D186:** D185 was committed/pushed and the sealed Protocol V2 S80 analysis is complete. Independent review is now required before S90.

D185 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d185-owner-accept-d184-open-s80/checkpoint.json`
- `journal/2026-10-15-d185-owner-accept-d184-open-s80.md`

## Historical D184 — Independent V2 reveal review PASS; S70 EXIT ACCEPTED, fulfilled by D185 owner transition (2026-10-15)

D184 reviews exact committed D183 checkpoint `fe55385` from a fresh detached clean worktree without importing the D183 verifier or V2 adapter. Using stdlib plus the frozen S20 generator only, it independently parses the public reveal, recomputes both V2 commitments and 64-bit PRNG masters, regenerates all 448 episodes per batch, reconstructs presentation order and serializes contestant-visible bytes plus evaluator truth sidecars.

Independent verdict: **PASS_ACCEPT_D183_REVEAL_REPRODUCIBILITY**, `errors=[]`. A visible/truth hashes reproduce `d0a852b5...8b830` / `e98964ef...4f712`; B reproduces `3d6c6c82...45c9d` / `688db426...c3dff`. Seeds, salts and derived masters are distinct across A/B. Reveal SHA remains `b6d1a5f7...c5f53`.

D182->D183 has no `src/scripts/tests/data` diff; review worktree is clean; no controller rerun, locked quality metric or S80 inference occurs. Historical V1/D166/D167 remains unchanged and V1 secrets remain unrevealed.

**Independent decision: ACCEPT S70 EXIT GATE SATISFIED.** This review does not open S80 automatically.

**Historical exact next, fulfilled by D185:** owner accepted D184 and opened **S80 / ANALYZING**. D185 must be committed/pushed before any locked inference begins.

D184 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_REVEAL_REVIEW_D184.md`
- `experiments/LAB-002-social-news-radar/manifests/d184-independent-v2-reveal-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d184-independent-v2-reveal-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d184-independent-v2-reveal-review/independent-review.json`
- `journal/2026-10-15-d184-independent-v2-reveal-review.md`

## Historical D183 — V2 post-seal reveal + deterministic regeneration PASS; accepted by D184

D183 follows committed D182 reveal authority `89c4769`. The retained D175 V2 seed/salt material is now intentionally published for reproducibility after generation, run-output and analysis-input hashes were already sealed and independently accepted.

Reveal artifact SHA is `b6d1a5f7...c5f53`. Commitment recomputation matches D175/D179 for both batches. Derived PRNG masters are A `0x726B9702EBD0757F` and B `0x0A46084F38BA9BCE`.

Deterministic regeneration from the public reveal reproduces the pre-sealed D180 hashes exactly: A visible `d0a852b5...8b830`, A truth `e98964ef...4f712`; B visible `3d6c6c82...45c9d`, B truth `688db426...c3dff`. Each regenerated batch contains 448 episodes, 112 pair checks and nuisance BA 0.5. D181 analysis-input SHA remains `de36a2cb...69c2`.

D183 verifier verdict: **PASS_REVEAL_AND_REGENERATION, errors=[]**. No controller rerun, no locked quality metric and no S80 inference occurred. Historical V1 secrets remain unrevealed and unused.

**Historical exact next, fulfilled by D184:** fresh independent review accepted the V2 reveal/reproducibility and S70 exit gate. A separate owner S70 -> S80 / ANALYZING decision is now required.

D183 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_SECRET_REVEAL_D183.md`
- `experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal.json`
- `experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal-verification.json`
- `experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/checkpoint.json`
- `journal/2026-10-15-d183-v2-secret-reveal.md`

## Historical D182 — V2 sealed execution independently accepted; reveal authority fulfilled by D183

D182 reviewed exact committed D181 checkpoint `21c21de` from a fresh detached clean worktree. The committed D181 verifier rerun passes `errors=[]`; a separate stdlib-only reviewer independently recomputes both external raw output hashes, all 448 contestant-visible tape/action/resource rows per batch, lane/input parity, AppContainer/one-core/hard resource gates, run-seal summaries, D180->D181 scientific diff and analysis-input manifest bytes/hash.

Independent verdict: **PASS_ACCEPT_D181_SEALED_EXECUTION**, `errors=[]`. A raw output SHA remains `e1c0f73e...6b21b`; B remains `a60c70a2...ff94f`; analysis-input manifest SHA remains `de36a2cb...69c2`.

D182 independently accepts the preserved B pre-controller CLI import event as non-scientific: no controller startup/output/seal existed for that event; the subsequent B controller run is the single scientific B execution.

The review reads no evaluator truth, computes no locked quality metric, finds no D180->D181 `src/scripts/tests/data` diff and finds no tracked secret-reveal artifact. CPU comparison remains UNQUALIFIED because 0/448 episodes qualify for both policies in both batches.

**Reveal boundary:** Protocol V2's generation, run-output and analysis-input hashes are now sealed and independently accepted. Post-seal V2 seed/salt reveal is authorized **only after D182 is committed/pushed**. S80 inference remains closed.

**Historical exact next, fulfilled by D183:** V2 seed/salt reveal was published after D182 commit and both batches regenerate exactly to the pre-sealed D180 hashes. Fresh D184 independent review is now required before S80.

D182 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_EXECUTION_REVIEW_D182.md`
- `experiments/LAB-002-social-news-radar/manifests/d182-independent-v2-execution-review/clean-d181-verifier.json`
- `experiments/LAB-002-social-news-radar/manifests/d182-independent-v2-execution-review/independent-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d182-independent-v2-execution-review/checkpoint.json`
- `journal/2026-10-15-d182-independent-v2-execution-review.md`

## Historical D181 — V2 A/B execution + analysis-input sealed; accepted by D182

Batch A completed one scientific controller execution: 448 episodes / 896 fresh children; raw output SHA `e1c0f73e...6b21b`; max Code/Fly child CPU `0.078125/0.078125s`; hard 600s/64MiB gates pass.

Batch B completed one scientific controller execution: 448 episodes / 896 fresh children; raw output SHA `a60c70a2...ff94f`; max Code/Fly child CPU `0.078125/0.0625s`; hard gates pass. A prior CLI invocation with an unnecessary `PYTHONPATH=src` failed at import before `verify_plan()` or any controller process; that pre-controller event is preserved separately and did not consume B scientific one-pass authority.

The sealed analysis-input manifest SHA is `de36a2cb8234fcf422dcdd67d4802061d7a88e1d04799577cb8b7dd97d8969c2` and binds D180 visible/truth hashes, D175/D179 commitments and D181 A/B run-output hashes.

Independent D181 execution verification reads no evaluator truth content and recomputes no locked quality metric. It validates all 448 ordinals per batch, contestant-visible tape hashes, lane assignment, raw action bytes/action hashes, input/consumed SHA parity, AppContainer identity, one-core affinity, 600s/64MiB hard gates, run-seal resource summaries and analysis-input seal. Verdict: **PASS, errors=[]**.

CPU-qualified episodes remain 0/448 for both policies in both batches, so comparative CPU remains **UNQUALIFIED** and no speed advantage claim is made.

**Boundary:** raw locked observations/truth and raw action/resource traces remain evaluator-only outside Git; seed/salt/derived masters remain unrevealed; locked recall/route/continuation/dominance/winner metrics are not computed; S80 remains closed.

**Historical exact next, fulfilled by D182:** independent review accepted the sealed execution. After D182 commit/push, post-seal V2 seed/salt reveal and deterministic regeneration are authorized; S80 remains closed.

D181 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_LOCKED_EXECUTION_D181.md`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/run-A-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/run-B-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/analysis-input-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/execution-verification.json`
- `experiments/LAB-002-social-news-radar/manifests/d181-v2-locked-execution/checkpoint.json`
- `journal/2026-10-15-d181-v2-locked-execution.md`

## Historical D180 — V2 locked A/B generated and sealed; fulfilled by D181 execution

After D179 was committed/pushed, V2 A and B were generated exactly once from the retained D175 evaluator secrets. No retry, replacement, top-up, exclusion or outcome-based batch choice occurred.

Batch A visible SHA `d0a852b5...8b830`; truth SHA `e98964ef...4f712`. Batch B visible SHA `3d6c6c82...45c9d`; truth SHA `688db426...c3dff`. Both batches contain 448 episodes / 114,688 rows, 112 pair checks, max nuisance BA 0.5 and contestant/evaluator manifest protocol IDs = V2.

Independent generation-seal verification confirms commitments, bytes, manifest hashes, internal generation hashes/quality and distinct A/B outputs with `errors=[]`. Secret bytes and derived masters were not emitted.

**Boundary:** raw V2 observations/truth remain external evaluator-only; secrets unrevealed; controller execution=false; S80=false.

**Historical exact next, fulfilled by D181:** D180 was pushed; Code9/Fly1 executed exactly once on V2 A/B, and raw run-output plus analysis-input hashes are sealed. D182 independent review is now required before secret reveal.

D180 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_LOCKED_GENERATION_D180.md`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/generation-A-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/generation-B-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/generation-verification.json`
- `experiments/LAB-002-social-news-radar/manifests/d180-v2-locked-generation/checkpoint.json`
- `journal/2026-10-15-d180-v2-locked-generation.md`

## Historical D179 — Replacement V2 one-pass plan frozen; fulfilled by D180 generation seal

D179 replaces blocked D175 plan. It changes only implementation/provenance authority: implementation commit `bd8e607 -> c4a241b`, adds D176/D177/D178 evidence pins, and retains all D175 scientific/custody/execution/sealing sections exactly.

D175 commitments remain unchanged and unrevealed: A `2c614e08...aa7007`; B `07815c71...1ab95`.

Pinned rules remain Code9/Fly1, B=NOT_MATCHED, fresh V2 A/B, 448 episodes/batch, one-pass/no-manual-rerun, `600.0s` child CPU, `64 MiB` RSS, 10 s tick watchdog as safety only, generation seals before execution, run/analysis-input seals before reveal and no S80 inference.

Machine comparison confirms D175 scientific/execution sections identical. Plan JSON and `verify_plan()` pass. Plan SHA `cfdc4ea99c545c8c8fc537e1604e0dbb45e1f4c7566e23915e68ec50ed707df0`.

**Boundary:** V2 A/B generated=false; execution=false; secrets unrevealed; S80 closed.

**Exact next:** commit/push D179. Only after `origin/main` contains D179 may V2 A/B be generated exactly once and generation hashes sealed before controller execution.

D179 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_REPLACEMENT_PLAN_D179.md`
- `experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d179-v2-replacement-plan/checkpoint.json`
- `journal/2026-10-15-d179-v2-replacement-plan.md`

## Historical D178 — D177 correction independently accepted; fulfilled by D179 replacement plan

D178 reviewed exact committed D177 checkpoint `3ac3dd5` from a clean detached checkout without using the D177 relabel helper as its own proof.

Independent review confirms scientific source scope is exactly `src/lab002_s70_v2.py` plus `tests/synthetic_attention_s70_v2/test_protocol_v2.py`, with no later `src/scripts/tests/data` drift. It regenerates the full deterministic dummy batch via frozen S20 + historical V1 `build_material()`, manually applies the expected V2 label rule, and reproduces D177 visible/truth hashes exactly: `60c9f4ad...a9fab` / `1a83a2db...7386`.

D177 DEV probe entries independently match frozen D150 Code9 / D155 Fly1 action hashes for ordinals 0,1,223,447; CPU scope remains `0.1 -> 600 -> 0.1`. Review verdict: **PASS_ACCEPT_D177_CORRECTION**, `errors=[]`.

D175 commitments remain unchanged/secret. No V2 locked batch exists. D175 plan remains blocked because it pins `bd8e607` rather than corrected `c4a241b`.

**Historical exact next, fulfilled by D179:** replacement plan is frozen. Commit/push D179 before any V2 generation.

D178 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_MANIFEST_CORRECTION_REVIEW_D178.md`
- `experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/independent-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d178-independent-v2-manifest-correction-review/tests.json`
- `journal/2026-10-15-d178-independent-v2-manifest-correction-review.md`

## Historical D177 — V2 manifest-label correction validated; accepted by D178

D177 correction commit `c4a241b` changes only V2 generation metadata handling: after inherited V1 materialization returns, V2 copies the contestant/evaluator manifests and sets only their `protocol_id` fields to `LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V2`.

From a clean detached `c4a241b` checkout under pinned CPython 3.14.4, V2 tests pass **6/6**. Full dummy 448-episode proof shows `visible_bytes_identical=true`, `truth_bytes_identical=true`, deterministic regeneration 448/448, 112 pair checks, nuisance BA 0.5, inherited manifest IDs V1/V1 and corrected IDs V2/V2 with every other manifest field unchanged.

A real DEV-only AppContainer probe on ordinals 0,1,223,447 reproduces frozen Code9/Fly1 action hashes, passes parity/isolation/resource gates and restores CPU scope `0.1 -> 600 -> 0.1`; `errors=[]`.

No V2 locked batch exists. D175 commitments/secrets remain valid and unrevealed. D175 plan stays blocked because it pins `bd8e607` rather than corrected `c4a241b`.

**Historical exact next, fulfilled by D178:** independent review accepted D177. Replacement V2 plan referencing `c4a241b` is now authorized; generation remains closed until that plan is committed/pushed.

D177 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_MANIFEST_CORRECTION_D177.md`
- `experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/metadata-bytes-proof.json`
- `experiments/LAB-002-social-news-radar/manifests/d177-v2-manifest-label-correction/dev-execution-probe-clean.json`
- `journal/2026-10-15-d177-v2-manifest-label-correction.md`

## Historical D176 — V2 pre-generation manifest-label blocker (fulfilled by D177 correction)

D175 was committed/pushed, but pre-generation audit found that `src/lab002_s70_v2.py` calls historical V1 `build_material()`, which hard-codes `protocol_id=LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` in both contestant and evaluator manifests. The V2 public generation seal would report V2, yielding inconsistent locked-corpus metadata.

No V2 locked batch was generated and no controller run/outcome exists. External custody contains only the still-secret D175 A/B secret files. D175 commitments remain valid because commitment/PRNG derivation is unaffected and no data/outcome was observed.

**Disposition:** D175 plan is BLOCKED and must not execute.

**Historical exact next, fulfilled by D177 correction:** V2-local manifest relabeling and conformance evidence now pass. Fresh D178 independent review is required before a replacement plan.

D176 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_PREGEN_BLOCKER_D176.md`
- `experiments/LAB-002-social-news-radar/manifests/d176-v2-pregeneration-blocker/checkpoint.json`
- `journal/2026-10-15-d176-v2-pregeneration-blocker.md`

## Historical D175 — Fresh V2 commitments + one-pass plan frozen; blocked before generation by D176

Two new independent V2 seed masters and exactly-32-byte salts were CSPRNG-generated under evaluator-only external custody after D174 acceptance. Secret bytes/derived masters were not emitted to Git or conversation; ACL custody is restricted. Second-pass library verification returns `A_match=true`, `B_match=true`.

Published commitments: A `2c614e08ceab4263ab75b5e8fa270c90e75acd48f48c3fbc35ce811f07aa7007`; B `07815c71758b31dd47e652629f85b379db249db0c3fc5dff5a01ad5419c1ab95`.

The D175 plan pins V2 implementation commit `bd8e607`, D174 review, frozen generator/Code/Fly/S60/V1 historical artifacts, fresh batch IDs `LAB002-V2-LOCKED-A/B`, V2 commitment/PRNG domains, Code9/Fly1 only, B=NOT_MATCHED, exactly 448 episodes/batch, one-pass/no-manual-rerun, `600.0s` CPU, `64 MiB` RSS, 10 s tick watchdog as safety only, generation seals before execution and run/analysis-input seals before reveal. Plan `verify_plan()` passes.

**Boundary:** fresh V2 secrets exist external=YES; commitments frozen=YES; derived masters revealed=NO; V2 locked batches generated=NO; controller execution=NO; S80=NO. V1 batches/secrets are not reused or revealed.

**Historical exact next, blocked by D176:** D175 was pushed, but pre-generation metadata audit blocked the pinned implementation before any V2 batch existed. Replacement implementation/review/plan is required.

D175 evidence:
- `experiments/LAB-002-social-news-radar/S70_V2_COMMITMENT_FREEZE_D175.md`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/commitments.json`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d175-v2-commitment-freeze/checkpoint.json`
- `journal/2026-10-15-d175-v2-commitment-freeze.md`

## Historical D174 — V2 implementation independently accepted; fulfilled by D175 commitment freeze

D174 reviewed final committed D173 checkpoint `0246498` from a fresh detached clean worktree. Review verdict: **PASS_ACCEPT_V2_IMPLEMENTATION**, `errors=[]`.

Independent source audit confirms D173 implementation commit `bd8e607` adds only four V2 files, leaves frozen V1 Code/Fly/S60/S20/S70 files unchanged, pins Protocol V2 `600.0s` CPU and `64 MiB` RSS gates, includes scoped CPU set/restore paths, and continues to source frozen Code9/Fly1 through inherited S60 mechanics.

Without importing the V2 adapter, D174 independently recomputed the full-DEV replay triplet digest directly from raw contestant DEV tape bytes plus frozen D150 Code9 and D155 Fly1 per-episode action hashes. Independent SHA-256 `4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17` exactly matches D173. D173 replay also passes 448/448 Code hashes, 448/448 Fly hashes, input/consumed parity, 896 fresh children and CPU scope `0.1 / 600 / 0.1`.

No V2 commitment, secret, locked-generation or locked-execution artifact existed at review time. Historical V1/D166/D167 remains immutable.

**Historical exact next, fulfilled by D175:** fresh V2 commitments and exact one-pass plan are frozen. D175 must be committed/pushed before any V2 locked generation.

D174 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_V2_IMPLEMENTATION_REVIEW_D174.md`
- `experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/independent-implementation-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d174-independent-v2-implementation-review/tests.json`
- `journal/2026-10-15-d174-independent-v2-implementation-review.md`

## Historical D173 — V2 implementation/conformance PASS; accepted by D174

D173 adds only new V2 source/runner/tests and evidence. Frozen V1 Code/Fly/S60/S20 files are unchanged. The V2 runner scopes the inherited isolation CPU validity limit from `0.100s` to `600.0s` while active and restores it to `0.100s` on close/failure; RSS remains `64 MiB`; the existing 10 s per-tick watchdog remains a hang/safety watchdog rather than a scientific latency budget.

From clean detached commit `bd8e607`, V2 unit/conformance tests pass **5/5**. A full DEV-only replay covers all **448 tapes / 896 fresh AppContainer children** with exact 224/224 lane balance: Code9 action hashes match frozen D150 `448/448`, Fly1 action hashes match frozen D155 `448/448`, input/consumed parity passes, AppContainer/one-core gates pass, CPU limit before/inside/after is `0.1 / 600 / 0.1`, max Code CPU `0.078125s`, max Fly CPU `0.0625s`, max RSS about 11 MiB, and `errors=[]`. Replay triplet SHA-256 is `4af9135ca71f0553bcce1c976887eeff6178244e327cd24c6279c490c365db17`.

Inherited D150 Code, D155 Fly and D160 shared-harness verifiers all pass from the same clean V2 implementation checkpoint. CPU-qualified episodes remain zero, so no comparative CPU claim is made.

**Boundary:** V2 implementation exists; V2 secrets/commitments/batches/run remain false; S80 closed. Historical V1/D166/D167 remains immutable.

**Historical exact next, fulfilled by D174:** independent implementation review accepted D173. Fresh V2 evaluator commitment-only custody may now begin before any locked generation.

D173 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_V2_IMPLEMENTATION_D173.md`
- `experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d173-v2-implementation/full-dev-replay.json`
- `journal/2026-10-15-d173-v2-implementation.md`

## Historical D172 — Protocol V2 freeze independently accepted; fulfilled by D173 implementation

D172 clean-review verdict: **PASS_ACCEPT_V2_FREEZE**, `errors=[]`. D169 and D171 scientific semantics are identical after removing only correction/pin metadata; all 8 historical pins verify from Git-clean committed blobs; D170->D171 has no `src/scripts/tests/data` diff; owner D168 authority is valid; no V2 locked data or secret artifact existed before activation.

Protocol V2 is now active for recovery work. V2 child process-CPU hard validity ceiling is `600.0s/episode`; RSS remains `64 MiB`; condition A remains Code9/Fly1; B=NOT_MATCHED; frozen policies/generator/schema/causal/isolation/quota/measurement/qualification/inference/one-pass rules remain unchanged.

Historical V1 remains immutable: D166 INVALID at `0.109375s > 0.100000s`, D164 consumed, no V1 reuse/reveal.

**Boundary:** V2 source=false; secrets/commitments/batches/run=false; S80 closed.

**Historical exact next, fulfilled by D173:** versioned V2 adapter implementation/conformance passes. Independent D174 implementation review is now required before V2 locked custody.

D172 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_REVIEW_D172.md`
- `experiments/LAB-002-social-news-radar/manifests/d172-independent-v2-freeze-review/independent-protocol-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d172-independent-v2-freeze-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d172-independent-v2-freeze-review/tests.json`
- `journal/2026-10-15-d172-independent-v2-freeze-review.md`

## Historical D171 — V2 Git-clean pin correction frozen; accepted by D172

D171 copies D169 scientific V2 rules unchanged and changes only historical evidence pin representation. All tracked historical artifacts now pin Git-clean committed blob byte length, SHA-256 and Git blob SHA-1 at pin base commit `2d5c39e`; verification must use `git cat-file`/`git rev-parse`, not checkout bytes.

Unchanged from D169: V2 `600.0s` child CPU hard ceiling, `64 MiB` RSS, Code9/Fly1 A, B=NOT_MATCHED, no retuning/reselection/rematching/hybrid, generator/schema/causal/isolation/quota rules, measurement/timer qualification, inference/continuation, hard-breach=>INVALID, one-pass/no-manual-rerun, fresh V2 batch identities/domains/custody and no V1 reuse/reveal.

**Boundary:** V2 active=false; source=false; secrets/commitments/batches/run=false; S80 closed.

**Historical exact next, fulfilled by D172:** corrected V2 freeze passed independent review and is now active. Versioned V2 execution adapter implementation/conformance is next.

D171 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_PIN_CORRECTION_D171.md`
- `experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/protocol-v2.json`
- `experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/build_corrected_spec.py`
- `experiments/LAB-002-social-news-radar/manifests/d171-protocol-v2-pin-correction/checkpoint.json`
- `journal/2026-10-15-d171-v2-pin-correction.md`

## Historical D170 — V2 freeze review blocker fulfilled by D171 pin correction

D170 confirms owner authority, exact allowed change set, `600.0s` CPU validity ceiling, `64 MiB` RSS, Code9/Fly1, B=NOT_MATCHED, fresh V2 batch identities/custody, preserved V1 INVALID history, empty D168->D169 scientific diff and absence of V2 locked artifacts.

Review failed because D169 historical tracked-artifact pins were expressed as checkout/worktree bytes. Git EOL normalization makes that representation non-portable. Initial mismatches appeared for `synthetic-attention-plan-d124.json` and D166 `failure.json`; follow-up confirmed the robust rule is Git-clean blob bytes/hash for all tracked historical pins.

**This is evidence normalization only.** No V2 scientific rule, CPU ceiling, policy, generator, inference, custody or one-pass rule is rejected or changed.

**Boundary:** V2 active=false; source=false; secrets/commitments/batches/run=false; S80 closed.

**Historical exact next, fulfilled by D171:** Git-clean historical pin correction is frozen. Fresh D172 independent review is now required before V2 activation.

D170 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_REVIEW_D170.md`
- `experiments/LAB-002-social-news-radar/manifests/d170-independent-v2-freeze-review/independent-protocol-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d170-independent-v2-freeze-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d170-independent-v2-freeze-review/tests.json`
- `journal/2026-10-15-d170-v2-freeze-review-blocker.md`

## Historical D169 — V2 freeze candidate blocked by D170 pin-normalization review

D169 converts D168 authority into a machine-readable and human-readable V2 freeze candidate. The **only scientific validity change** is the child process-CPU hard ceiling: `0.100s` in historical V1 -> `600.0s` in V2. This is a safety validity ceiling, not a performance target.

Unchanged: Code9/Fly1 condition A, B=NOT_MATCHED, frozen policy source/tuples, no retuning/reselection/rematching/hybrid, generator equations/draw addressing/schema, causal release/private state/8-token quota, fresh one-core AppContainer isolation, 64 MiB RSS hard ceiling, CPU/wall/RSS measurement, timer qualification, inference/continuation gates, hard-breach=>INVALID and one-pass/no-manual-rerun discipline.

The 10 s per-tick watchdog remains a fail-closed hang/safety watchdog and is explicitly **not** a scientific latency budget.

V2 requires fresh identities `LAB002-V2-LOCKED-A/B`, fresh independent evaluator-only secrets, V2-specific commitment/PRNG domains, commitments before generation, fresh A/B batches, no replacement/top-up/outcome selection, exact Code9/Fly1 one-pass execution, run/analysis-input sealing before reveal. Historical V1 A/B/secrets are not reused or revealed.

**Boundary:** V2 protocol candidate frozen=true; V2 active=false pending D170; V2 source=false; secrets/commitments/batches/run=false; S80 closed.

**Historical exact next, blocked by D170:** independent review found a historical pin-representation blocker. D171 Git-clean pin correction is required before another review.

D169 evidence:
- `experiments/LAB-002-social-news-radar/S70_RECOVERY_PROTOCOL_V2_D169.md`
- `experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/protocol-v2.json`
- `experiments/LAB-002-social-news-radar/manifests/d169-protocol-v2-freeze/checkpoint.json`
- `journal/2026-10-15-d169-protocol-v2-freeze.md`

## Historical D168 — Owner authorized Protocol V2 recovery; fulfilled by D169 freeze candidate

The owner explicitly authorized `versioned recovery V2` with a **10-minute (600 s) child process-CPU hard validity ceiling per episode**, while requiring V1/D166 to remain fully preserved and new rules to be frozen before the next locked run.

**Historical V1 remains immutable:** D166 remains INVALID at `0.109375s > 0.100000s`; D164 one-pass authority remains consumed; no same-plan retry is permitted and D167's review remains authoritative.

**Authorized V2 scope:** change only the CPU validity ceiling to `600.0s`; retain frozen condition A Code9/Fly1, B=NOT_MATCHED, no retuning/reselection/rematching/hybrid, 64 MiB RSS ceiling, causal input/isolation/one-core rules, CPU measurement and qualification semantics, statistical inference/continuation gates, and one-pass/no-manual-rerun discipline.

V2 must use **fresh independent commitments and fresh locked batches**. V1 locked A/B and V1 secrets are not reused or revealed. The per-tick watchdog remains a safety/hang detector and is not a scientific latency budget.

**Boundary:** D168 is authorization-only. V2 protocol frozen=false; V2 source=false; V2 secrets/commitments/batches/run=false; S80 closed.

**Historical exact next, fulfilled by D169 freeze candidate:** Protocol V2 recovery rules are frozen for review. Independent D170 acceptance is required before implementation or locked custody.

D168 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d168-owner-authorize-v2-recovery/checkpoint.json`
- `journal/2026-10-15-d168-owner-authorize-v2-recovery.md`

## Historical D167 — D166 INVALID classification independently accepted; fulfilled by D168 recovery decision

D167 reviewed exact committed D166 checkpoint `d9345cd` without rerunning any locked controller. The numeric `0.109375s` failure is treated as a preserved process observation; D167 independently verifies the rules that govern that observation rather than attempting to reproduce it.

Independent review confirms D164 `one_pass_only=true`, `manual_rerun_prohibited=true`, child CPU hard ceiling `0.100s`, Protocol V1 `hard ceiling breach => INVALID`, executable isolation `CPU_LIMIT_SECONDS=0.100` with two fail-closed CPU check paths, and S70 Code-future-first ordering consistent with the preserved Code9 attribution. Review verdict: **PASS, errors=[]**.

D165 generation A/B seals remain pinned and unchanged. D165->D166 has no `src/scripts/tests/data` diff. Committed Git contains no accepted A/B `actions-resources` output, run seal, analysis-input manifest or secret-reveal artifact. Accessible workspace/temp filesystem search also found no accepted action-output artifact, though permission-restricted locations are not used as sole proof.

**Disposition:** accept D166 as **INVALID / incomplete S70**. D164 execution authority is consumed. Same-plan retry is not authorized; batch B may not start under D164; the 100 ms ceiling may not be weakened; Code/Fly may not be retuned/replaced; secrets remain unrevealed; S80 remains closed.

**Historical exact next, fulfilled by D168:** owner chose a new versioned V2 recovery. V2 rules must now be frozen and independently reviewed before any new locked execution.

D167 evidence:
- `experiments/LAB-002-social-news-radar/S70_REVIEW_D167.md`
- `experiments/LAB-002-social-news-radar/manifests/d167-independent-d166-failure-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d167-independent-d166-failure-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d167-independent-d166-failure-review/independent-failure-review.json`
- `journal/2026-10-15-d167-independent-d166-failure-review.md`

## Historical D166 — Locked condition-A execution INVALID; classification accepted by D167

After D165 generation seals were committed/pushed, the first and only authorized locked condition-A execution attempt began on batch A using frozen Code9/Fly1. The process terminated with `lab002_synthetic_isolation.ChildFailure: EPISODE_CPU_LIMIT_EXCEEDED:0.109375s` against the frozen per-policy/configuration/episode hard ceiling `0.100000s`.

The exception arose from the Code future before the Fly future was accepted, so the failing policy is frozen **Code-9**. Protocol V1 classifies a hard resource-ceiling violation as **INVALID**; this is distinct from an unqualified timer-resolution result, which only forbids comparative speed claims.

**Atomic-output boundary:** accepted batch-A raw run output is absent; A output seal is absent; batch B execution was not started; B output/seal are absent. No partial scientific controller output is accepted for analysis.

**No-rerun boundary:** D164 freezes `one_pass_only=true` and `manual_rerun_prohibited=true`. The D164 execution authority is therefore consumed. D166 performs no retry, does not continue to B, does not change the 100 ms ceiling, and does not retune or replace Code/Fly.

**Custody:** valid D165 generation seals remain preserved. Seed/salt and derived PRNG masters remain unrevealed because the required run-output and analysis-input seals were not completed. No locked recall/route/continuation/dominance/winner metric has been computed and S80 remains closed.

**Historical exact next, fulfilled by D167:** fresh independent failure review accepted D166's INVALID classification. Owner decision is now required for termination/archive or a new versioned recovery authority.

D166 evidence:
- `experiments/LAB-002-social-news-radar/S70_LOCKED_EXECUTION_INVALID_D166.md`
- `experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/failure.json`
- `experiments/LAB-002-social-news-radar/manifests/d166-s70-locked-execution-invalid/tests.json`
- `journal/2026-10-15-d166-s70-locked-execution-invalid.md`

## Historical D165 — Locked A/B generated and sealed; execution attempt failed at D166

After D164 was committed/pushed, batch A and batch B were generated exactly once from the precommitted evaluator secrets. No retry, replacement, top-up or outcome-based selection occurred.

Batch A: 448 episodes / 114,688 rows; visible SHA `3902d93e...87d9`; truth SHA `c4c62df9...1658`; 112 pair checks; max nuisance BA `0.5`.

Batch B: 448 episodes / 114,688 rows; visible SHA `63e04289...6138`; truth SHA `c5c0732e...8d78`; 112 pair checks; max nuisance BA `0.5`.

Independent generation-seal verification reads external custody without emitting seed/salt/master bytes and confirms commitments, visible/truth bytes, contestant/evaluator manifests, internal generation hashes/quality and deterministic 448/448 regeneration. Verdict: **PASS, errors=[]**. A/B visible and truth hashes differ as required.

**Custody:** raw locked observations/truth remain external evaluator-only; seed/salt/master unrevealed; Git contains only commitments and hashes.

**Boundary:** controller execution started=false; raw action outputs absent; S80 analysis started=false.

**Historical exact next, consumed by D166:** D165 was pushed and the single D164-authorized batch-A execution attempt began. It failed hard on Code9 CPU before an accepted atomic output existed; B was not started.

D165 evidence:
- `experiments/LAB-002-social-news-radar/S70_LOCKED_GENERATION_D165.md`
- `experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/generation-A-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/generation-B-seal.json`
- `experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/generation-verification.json`
- `experiments/LAB-002-social-news-radar/manifests/d165-s70-locked-generation/checkpoint.json`
- `journal/2026-10-15-d165-s70-locked-generation.md`

## Historical D164 — Real locked commitments frozen; fulfilled by D165 generation seal

Two independent 32-byte seed masters and two independent exactly-32-byte salts were generated with local CSPRNG under evaluator-only external custody. Secret bytes and derived PRNG masters were not printed/read into the conversation and are absent Git/contestant context. ACL inheritance was removed and custody restricted to local user + SYSTEM.

Published commitments:
- A `62c059b7c8c6032498d48e757a3806105dffb277f1c284aed8b959ac675d2538`
- B `78dbe657ae23eb2b84f3ce8056a2aaa3acedc0f9977264609366ff89368e40b7`

A second library-based check recomputed both commitments from external custody and returned `A_match=true`, `B_match=true`. D164 plan JSON parses and `verify_plan()` passes under pinned CPython 3.14.4.

The plan pins exact S70 implementation commit `8749d51`, D163 evidence `64f9027`, frozen S20/Code/Fly/S60/protocol artifacts, batch IDs A/B, no-retry/no-top-up rules, condition A Code9/Fly1 only, B=NOT_MATCHED, one-pass raw-action retention, hard resource/timer rules, generation seals before execution and output/analysis-input seals before secret reveal.

**Boundary:** real secrets exist externally=YES; commitments frozen=YES; derived masters revealed=NO; locked A/B generated=NO; controller execution=NO; S80 analysis=NO.

**Historical exact next, fulfilled by D165:** D164 was pushed and both precommitted locked batches were generated/sealed exactly once. D165 must be pushed before controller execution.

D164 evidence:
- `experiments/LAB-002-social-news-radar/S70_COMMITMENT_FREEZE_D164.md`
- `experiments/LAB-002-social-news-radar/manifests/d164-s70-commitment-freeze/commitments.json`
- `experiments/LAB-002-social-news-radar/manifests/d164-s70-commitment-freeze/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d164-s70-commitment-freeze/checkpoint.json`
- `journal/2026-10-15-d164-s70-commitment-freeze.md`

## Historical D163 — S70 locked adapter validated; fulfilled by D164 commitment freeze

D163 adds only new S70 generation/execution/sealing source and tests; frozen S20 generator, Code, Fly, S60 harness, Protocol V1 and DEVELOPMENT bytes are unchanged.

Clean detached worktree at exact implementation commit `8749d51` passes S70 conformance **5/5**, including fixed commitment/PRNG-master vectors, fail-closed secret shapes, a complete dummy-secret 448-episode locked generation/quality validation, deterministic regeneration, public-seal secret-exclusion and exact materialization compatibility with D135 observations/truth hashes.

A DEV-only S70 execution probe on ordinals `0,1,223,447` through real AppContainer lanes retains 256 raw actions/episode and reproduces frozen D150 Code9 / D155 Fly1 action hashes exactly with `errors=[]`. D150/D155/D160 verifiers also pass from the same clean implementation checkpoint.

**Custody remains unopened:** real seed generated=false; real salt generated=false; real commitments published=false; locked batches generated=false; locked execution started=false.

**Historical exact next, fulfilled by D164:** real evaluator commitments and exact frozen S70 plan are prepared. D164 must be committed/pushed before any locked generation.

D163 evidence:
- `experiments/LAB-002-social-news-radar/S70_IMPLEMENTATION_D163.md`
- `experiments/LAB-002-social-news-radar/manifests/d163-s70-implementation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d163-s70-implementation/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d163-s70-implementation/dev-execution-probe-clean.json`
- `journal/2026-10-15-d163-s70-implementation.md`

## Historical D162 — Owner opened S70 / RUNNING; fulfilled by D163 implementation

The owner explicitly replied `เอาเลยลุย` after D161 independently accepted the S60 exit gate. This authorizes the canonical transition **S60 / BENCHMARK_READY -> S70 / RUNNING** only.

Fresh transition verification immediately before D162 reran committed D150 Code, D155 Fly and D160 S60 verifiers with `errors=[]`; frozen Code/Fly results, frozen condition A Code9/Fly1 pair and S60 harness evidence remain unchanged. Code/Fly/harness are immutable in S70.

**Transition-only boundary:** D162 generates no locked secrets, commitments, data, controller outputs or analysis. `locked_seeds_generated=false`, `locked_commitments_published=false`, `locked_batches_generated=false`, `locked_execution_started=false`.

**S70 authority after D162 is committed/pushed:** generate two independent >=32-byte seed masters and exactly-32-byte salts under evaluator-only custody outside Git/shared workspace; publish both domain-separated commitments for `LAB002-D120-LOCKED-A/B` before any locked generation; commit/push that commitment-only checkpoint and exact generation/execution pins; then generate exactly two 448-episode locked batches with no replacement/top-up/outcome selection; run only frozen condition A Code9/Fly1 under the frozen S60 harness; seal tape/output/result/log hashes before secret reveal.

**Still closed in D162:** condition B locked execution; any Code/Fly/hybrid retuning/rematch; batch replacement/top-up; S80 inference/continuation decision; real social raw content; FlyWire; A5.

**Historical exact next, partially fulfilled by D163:** S70 implementation is validated. D164 must publish commitments and frozen plan before any locked generation.

D162 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d162-owner-accept-d161-open-s70/checkpoint.json`
- `journal/2026-10-15-d162-owner-accept-d161-open-s70.md`

## Historical D161 — Independent S60 exit ACCEPTED; fulfilled by D162 owner transition

D161 reviewed exact committed D160 checkpoint `f9f7ead` from a fresh detached clean worktree. The committed D160 verifier passed with `errors=[]`, result SHA `70fdcd1d...ecbab`, deterministic harness SHA `1456a8b2...ecd58`, exact 224/224 lane balance, frozen Code9/Fly1 action-hash replay, input/consumed parity, AppContainer identity and hard resource gates.

A separately authored stdlib-only reviewer that imports no S60 harness implementation independently recomputed all 448 contestant-visible DEV tape hashes, every frozen Code9/Fly1 action hash, lane assignment, per-child input/consumed SHA parity, AppContainer/one-core/resource gates, encoder/child/end-to-end CPU arithmetic, encoder/end-to-end wall ordering, summary maxima, CPU qualification, source/data pins and deterministic harness hash. Review verdict: `PASS`, `errors=[]`.

Independent protocol/boundary cross-check confirms the D159 S60 DEV-only purpose, frozen condition A Code9/Fly1 pair, B=NOT_MATCHED, no hybrid, no D159->D160 `src/scripts/tests/data` diff, no changes to frozen D150 Code or D155 Fly source/results, and no LAB-002 locked path present.

D160 resource gates remain valid: max encoder CPU `0.015625s`, Code/Fly child CPU `0.078125s`, Code/Fly end-to-end CPU `0.09375s`, Code RSS `11,010,048`, Fly RSS `11,014,144` bytes. CPU-qualified episodes remain 0/448 for both, so comparative CPU remains **UNQUALIFIED** and no speed advantage claim is made.

**Independent verdict: ACCEPT S60 EXIT GATE SATISFIED.** This review does not open S70.

**Historical exact next, fulfilled by D162:** owner accepted D161 and opened S70 / RUNNING. A separate commitment-only checkpoint is now required before any locked generation.

D161 evidence:
- `experiments/LAB-002-social-news-radar/S60_REVIEW_D161.md`
- `experiments/LAB-002-social-news-radar/manifests/d161-independent-s60-exit-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d161-independent-s60-exit-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d161-independent-s60-exit-review/independent-artifact-review.json`
- `experiments/LAB-002-social-news-radar/manifests/d161-independent-s60-exit-review/protocol-crosscheck.json`
- `journal/2026-10-15-d161-independent-s60-exit-review.md`

## Historical D160 — Full DEV shared-harness readiness PASS; S60 EXIT CANDIDATE (accepted by D161)

The one D160 run completed all **448 DEV tapes / 896 fresh AppContainer children** under committed D159 plan `a6a9229`. Frozen condition A only: Code9/Fly1. Lane assignment exactly balanced 224/224 per policy/lane. No manual rerun, hybrid, evaluator-truth replay input or locked data.

Independent verifier recomputes all 448 contestant tape hashes, all frozen Code9/Fly1 action hashes, lane assignment, input/consumed SHA parity, AppContainer/one-core/resource gates, summary maxima, CPU qualification, all five DEV artifact pins, run-log sequence and deterministic harness hash. Verdict: **PASS, errors=[]**.

Result SHA-256 `70fdcd1d848a5e04e15d52e6753af8265811aab4765ca67622d966d1febecbab`; deterministic harness SHA-256 `1456a8b20910028417cf481e34ddfe34b7240b61861d176f5cf6293d203ecd58`.

Max child CPU Code/Fly = `0.078125s`; max end-to-end CPU Code/Fly = `0.09375s`; max RSS Code=`11,010,048`, Fly=`11,014,144` bytes. Hard ceilings pass. CPU-qualified episodes are 0/448 for both, so comparative CPU is correctly `UNQUALIFIED` and no speed advantage claim is made.

Frozen Code/Fly remain unchanged. No hybrid, locked data, benchmark winner claim or S70 execution occurred.

**Verdict: S60 EXIT CANDIDATE.**

**Historical exact next, fulfilled by D161:** fresh independent S60 exit review accepted the D160 gate. A separate owner S60 -> S70 / RUNNING decision is now required.

D160 evidence:
- `experiments/LAB-002-social-news-radar/S60_DEV_READINESS_D160.md`
- `experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/shared-dev-readiness.json`
- `experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/result-audit.json`
- `experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d160-s60-dev-readiness/tests.json`
- `journal/2026-10-15-d160-s60-dev-readiness.md`

## Historical D159 — Full-448 DEV shared-harness plan frozen; fulfilled by D160 (2026-10-15)

D159 pins S60 implementation commit `3f24f28`, D158 evidence commit `a599fd3`, all S60/frozen contestant/isolation source blobs, all five DEVELOPMENT artifact hashes, frozen D150/D155 result hashes, CPython 3.14.4, hard resource ceilings and the shared measurement contract.

The D160 certifying readiness run is predeclared as exactly **448 DEV tapes × Code9/Fly1 = 896 fresh AppContainer children**, one pass only, no manual rerun. Lane assignment alternates by presentation ordinal for an exact 224/224 balance per policy/lane. Replay must reproduce every frozen Code9/Fly1 action hash, input/consumed SHA parity, AppContainer identity, one-core affinity and hard CPU/RSS ceilings.

CPU comparison remains subject to the frozen timer-step qualification rule; an unqualified result forbids comparative CPU claims but is not itself a hard failure. No hybrid is retained.

The D159 plan parses and passes `verify_plan()` against current Git/source/data pins; the D160 output path is absent. No full DEV readiness outcome has been observed.

**Historical exact next, fulfilled by D160:** the single D159-authorized full DEV readiness run completed and produced audited S60 EXIT CANDIDATE evidence. Fresh independent S60 exit review is now required.

D159 evidence:
- `experiments/LAB-002-social-news-radar/S60_DEV_READINESS_PLAN_D159.md`
- `experiments/LAB-002-social-news-radar/manifests/d159-s60-dev-readiness-plan/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d159-s60-dev-readiness-plan/checkpoint.json`
- `journal/2026-10-15-d159-s60-dev-readiness-plan.md`

## Historical D158 — S60 shared harness implementation/conformance validated; fulfilled by D159 plan

D158 adds only S60 shared-harness source/test/runner at implementation commit `3f24f28`; frozen Code/Fly source/results, Protocol V1 and DEVELOPMENT bytes remain unchanged.

The shared harness replays only frozen condition A **Code 9 / Fly 1**; condition B remains `NOT_MATCHED`. It loads DEV tapes only from contestant manifest/observations, validates each canonical tape once before both children, releases the same raw row bytes causally, keeps separate private policy/quota state, and alternates lane assignment in the planned full run so each policy uses each AppContainer lane 224 times.

Measurement contract is explicit: encoder CPU=`process_time_ns`, encoder wall=`perf_counter_ns`, child CPU=`GetProcessTimes` launch-through-exit, child wall=monotonic launch-through-exit, end-to-end CPU=encoder+child, end-to-end wall=encoder start through child completion, RSS=whole-child peak. Comparative CPU is qualified only by the frozen timer-step rule; unqualified timing is not a hard-ceiling failure.

Clean commit evidence passes S60 5/5, S40 12/12, S50 10/10, D124 22/22, S30 6/6, D150 Code verifier and D155 Fly verifier; S20 15/15 passed before source freeze. Lane-swap AppContainer smoke passes byte parity, AppContainer identity, one-core affinity, no capabilities and hard CPU/RSS ceilings. CPU comparison is correctly `UNQUALIFIED`.

**Historical exact next, fulfilled by D159:** the full-448 DEV shared-harness plan is frozen and verified. Exactly one D160 certifying readiness run is now the active next action.

D158 evidence:
- `experiments/LAB-002-social-news-radar/S60_SHARED_HARNESS_D158.md`
- `experiments/LAB-002-social-news-radar/manifests/d158-s60-shared-harness/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d158-s60-shared-harness/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d158-s60-shared-harness/smoke-clean-worktree.json`
- `journal/2026-10-15-d158-s60-shared-harness.md`

## Historical D157 — Owner opened S60 / BENCHMARK_READY (fulfilled by D158 implementation)

The owner explicitly replied `ลุยต่อเลย` after D156 independently accepted the S50 exit gate. This authorizes the canonical transition **S50 / FLY_READY -> S60 / BENCHMARK_READY** only.

Fresh transition verification immediately before D157 reran the committed D150 Code and D155 Fly verifiers with `errors=[]`; frozen Code winner/config/frontier/result hashes and frozen Fly winner/comparator dispositions/result hashes remain unchanged. Code and Fly are immutable from S60 onward.

**S60 authority:** DEVELOPMENT-only shared harness/conformance/measurement readiness. Prove identical permitted canonical row bytes and causal order, common runtime/parser/guard/logging/isolation boundaries, separate policy/quota state, fresh-child one-core AppContainer parity, hard CPU/RSS ceilings, wall/CPU/RSS measurement ordering and timing qualification, and pin the S70-ready source/config/runtime/input/output/logging contract.

No LAB-002 Code+Fly hybrid is retained or authorized; none was frozen by Protocol V1 or S40/S50 development evidence. S60 may not invent a new contestant.

**Still closed:** Code/Fly retuning/reselection/source change; hybrid rescue; locked seed/salt generation; locked batch/tape generation or inspection; S70 execution; benchmark winner/superiority claims; protocol/schema/seed/split/DEV corpus changes; real social raw content; FlyWire; A5.

**Historical exact next, fulfilled by D158 implementation:** the DEV-only shared harness and measurement contract are validated. A precommitted D159 full-DEV plan is now required before the certifying readiness run.

D157 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d157-owner-accept-d156-open-s60/checkpoint.json`
- `journal/2026-10-15-d157-owner-accept-d156-open-s60.md`

## Historical D156 — Independent S50 exit ACCEPTED; fulfilled by D157 owner transition

D156 reviewed exact committed D155 checkpoint `2581ae2` from a fresh detached clean worktree. The committed D155 verifier passed with `errors=[]`, recomputed winner 18, tie `[18,26]`, A=MATCHED Fly 1 vs Code 9, B=NOT_MATCHED, exact result/selection hashes, and clean tracked worktree.

A separately authored stdlib-only reviewer that imports neither `lab002_fly_s50` nor the D155 selector replayed **Fly 1, 18 and 26** over all 448 DEVELOPMENT episodes: **344,064 policy ticks**. It reconstructed the frozen h/z/age equations and 8-token route ledger directly from DEV bytes/evaluator truth. Tuple identity, request accounting, exact metrics/family scores, all 448 action hashes/config and combined digests match D155 with `replay_errors=[]`.

Independent all-32 exact-metric/comparator recomputation again gives winner **18**, exact objective tie `[18,26]`, 12 surviving Fly tuples after the complete Code weak-dominance veto, **A=MATCHED Fly 1 ↔ Code 9 with recall difference `-1/7`**, and **B=NOT_MATCHED**.

A separate frozen-protocol cross-check confirms the Fly grid/order/objective/tie rule, the frozen comparator dispositions, no D154->D155 `src/scripts/tests/data` diff, and no change to frozen D150 Code source/result. No Code rerun or locked data was used.

D155 hard resource gates remain valid: max process CPU `0.078125s <= 0.10000s`, max RSS `11,128,832 <= 67,108,864` bytes. CPU comparative timing remains unqualified; D156 makes no speed advantage claim and S60 retains measurement-validity duties.

**Independent verdict: ACCEPT S50 EXIT GATE SATISFIED.** This review does not open S60.

**Historical exact next, fulfilled by D157:** owner accepted D156 and opened S60 / BENCHMARK_READY. DEV-only shared harness/conformance/measurement-readiness is now the active next work; S70 remains closed.

D156 evidence:
- `experiments/LAB-002-social-news-radar/S50_REVIEW_D156.md`
- `experiments/LAB-002-social-news-radar/manifests/d156-independent-s50-exit-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d156-independent-s50-exit-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d156-independent-s50-exit-review/independent-replay.json`
- `experiments/LAB-002-social-news-radar/manifests/d156-independent-s50-exit-review/protocol-crosscheck.json`
- `journal/2026-10-15-d156-independent-s50-exit-review.md`

## Historical D155 — Fly-inspired-32 frozen; S50 EXIT CANDIDATE (accepted by D156)

The single official D155 run completed all **32 Fly configs x 448 DEVELOPMENT episodes = 14,336 fresh AppContainer children** under committed D154 plan `f4289a6`. No manual selection rerun occurred. Frozen Code was read-only and was not recalibrated or rerun.

Frozen Fly winner is **config 18**: `(eta=250, decay_milli=875, beta=750, novelty_weight=2, theta=1200)`. Exact DEV objective is `2029851/2293760` (`0.8849448067801339`), macro recall `25/28`, route fraction `2551/114688`. Config 26 is an exact objective/action-digest tie; the frozen lower-index rule selects 18.

DEV comparator dispositions are frozen from all 32 Fly points against the complete frozen 32-point Code grid and immutable Code frontier `[9,10,17]`: **A = MATCHED (Fly 1 ↔ Code 9)** with Fly-minus-Code recall `-1/7` and route gap `41/14336`; **B = NOT_MATCHED**. Twelve Fly tuples survive the global weak-dominance veto. These are DEV-only operating-point dispositions, not a locked winner claim.

A stdlib-only result verifier independently recomputes all 32 Fly tuple identities/order, action-hash aggregates, exact metrics/objectives, Fly winner/tie, complete all-Code dominance veto, A/B matching/tie rules, deterministic selection SHA, frozen Code result pins, resource hard gates, post-run DEV pins and run-log sequence. Audit verdict: **PASS, errors=[]**. Result SHA-256 is `96870c12cbcadcc816cfdb47f59428e6417a0e9b9a87b108b01da06a3e46c9b5`; selection SHA-256 is `0e5b6c38fd035cc898105277dc22994319830f046568cedae276f6f97e8f4305`.

Resource hard gates pass across all children: max process CPU `0.078125s <= 0.10000s`, max RSS `11,128,832 <= 67,108,864` bytes. CPU comparative timing remains unqualified (`cpu_qualified_episodes=0`), so no Code-vs-Fly speed claim is made; S60 retains measurement-validity duties.

No Code recalibration/rerun, locked LAB-002 data, benchmark or S60 transition occurred. Canonical DEVELOPMENT bytes remain unchanged.

**Verdict: S50 EXIT CANDIDATE.**

**Historical exact next, fulfilled by D156:** fresh independent S50 exit review accepted the D155 gate. A separate owner S50 -> S60 / BENCHMARK_READY decision is now required.

D155 evidence:
- `experiments/LAB-002-social-news-radar/S50_FLY_BASELINE_D155.md`
- `experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json`
- `experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/result-audit.json`
- `experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/tests.json`
- `journal/2026-10-15-d155-s50-fly-baseline.md`

## Historical D154 — Fly-inspired-32 one-pass plan frozen; fulfilled by D155 (2026-10-15)

D154 pins Fly implementation commit `4d3c217`, D153 evidence commit `a43ca74`, Fly source/test/runner blobs, inherited immutable S40/S20 dependencies, all five corrected DEVELOPMENT artifacts, CPython 3.14.4, AppContainer isolation and unchanged 100 ms CPU / 64 MiB RSS hard ceilings.

The official D155 attempt is predeclared as exactly **32 Fly configs x 448 DEVELOPMENT episodes = 14,336 fresh child runs**, one pass only, no manual rerun for selection. Frozen Fly grid/equations/objective/lower-index tie rule remain unchanged.

Frozen D150 Code result is pinned and immutable: winner config 17, Code frontier `[9,10,17]`, result SHA `5cfd2d4d...270bb3`, selection SHA `428eaee6...05608e`. After the Fly grid completes, D155 must apply the all-32-Code weak-dominance veto and frozen A/B comparator matching/tie rules before any locked access.

D153 prerequisite evidence is S50 10/10, S40 12/12, D124 22/22, S20 15/15, S30 6/6, D150 verifier PASS, exact 32,768-tick Fly equivalence, 128-child clean resource PASS (max CPU 0.0625 s), and clean two-lane S50 smoke PASS.

The D154 plan passes `verify_plan()` and the predeclared D155 result path is absent. No Fly DEV winner/comparator disposition has been observed.

**Historical exact next, fulfilled by D155:** the single D154-authorized D155 sweep completed, froze Fly winner/comparator dispositions, and produced audited S50 EXIT CANDIDATE evidence. Fresh independent S50 exit review is now required.

D154 evidence:
- `experiments/LAB-002-social-news-radar/S50_FLY_PRERUN_D154.md`
- `experiments/LAB-002-social-news-radar/manifests/d154-s50-fly-prerun/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d154-s50-fly-prerun/checkpoint.json`
- `journal/2026-10-15-d154-s50-fly-prerun.md`

## Historical D153 — Fly-inspired-32 implementation/conformance validated; fulfilled by D154 plan

D153 implements the frozen Fly-inspired-32 `(eta, decay_milli, beta, novelty_weight, theta)` 32-point grid in new S50-only source while leaving frozen S40 Code source/result unchanged. The child updates all 16 groups every tick using the frozen h/z/age equations and the inherited delimiter-safe causal AppContainer runner.

Exact independent reference ↔ optimized child proof covers **32 configs x 4 tapes = 32,768 policy ticks** with identical actions and full `h/z/age` state. A clean detached worktree at implementation commit `4d3c217` runs 128 fresh AppContainer stress children across all configs/two lanes: max CPU `0.0625s < 0.1000s`, max RSS `11,014,144 < 67,108,864` bytes, one-core/hash/isolation invariants pass. Fresh two-lane S50 smoke also passes with max CPU `0.046875s`.

Inherited gates pass: S50 10/10, S40 12/12, D124 22/22, S20 15/15, S30 6/6, and committed D150 frozen-Code verifier PASS/errors=[]. D152→D153 changes only new Fly/S50 implementation/test/probe files; S40 Code source/script and DEVELOPMENT data remain unchanged.

Comparator logic implements the frozen all-32-Code dominance veto, immutable Code frontier `[9,10,17]`, A route-gap band/ties, B recall-gap band/ties, and NOT_COMPETITIVE/NOT_MATCHED/MATCHED dispositions. No comparator is frozen yet because official Fly DEV outcomes have not been observed.

**Historical exact next, fulfilled by D154:** D153 evidence is committed/pushed and a verified one-pass Fly DEV plan is frozen. Exactly one D155 official attempt is now the active next action.

D153 evidence:
- `experiments/LAB-002-social-news-radar/S50_IMPLEMENTATION_D153.md`
- `experiments/LAB-002-social-news-radar/manifests/d153-s50-implementation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d153-s50-implementation/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d153-s50-implementation/probe-clean-worktree.json`
- `journal/2026-10-15-d153-s50-implementation.md`

## Historical D152 — Owner opened S50 / FLY_READY (fulfilled by D153 implementation)

The owner explicitly replied `เอาเลย s50` after D151 independently accepted the S40 exit gate. This authorizes the canonical transition **S40 / BASELINES_READY -> S50 / FLY_READY** only.

Fresh transition verification immediately before D152 passed the committed D150 verifier with `errors=[]`; Code winner remains config 17 `(250,64,750,16,2048)`, Code Pareto frontier remains `[9,10,17]`, D150 result/selection hashes remain pinned, and canonical DEVELOPMENT observation/truth hashes remain unchanged.

**Code is immutable from S50 onward:** no Code recalibration, reselection or rerun.

**S50 authority:** implement/evaluate/freeze the frozen **Fly-inspired-32** path on DEVELOPMENT only. Fly tuple order is `(eta, decay_milli, beta, novelty_weight, theta)` with grid `{125,250} x {875,937} x {750,875} x {1,2} x {1200,2400}`. Evaluate all 32 tuples exactly once on the same 448 DEV episodes with the same causal row bytes and 8-delivery episode quota; select maximum frozen DEV objective with lower-index tie break; freeze Fly winner/all DEV results/reproducibility pins.

After all Fly DEV points exist, apply the frozen complete 32-point Code-grid dominance veto and frozen Code frontier `[9,10,17]` to compute/freeze A/B DEV condition dispositions/comparator pairs before any locked access.

**Still closed:** locked LAB-002 generation/inspection; S60/S70 transition; locked Code-vs-Fly benchmark/winner claims; real social raw content; FlyWire/connectome dependency; A5 changes; protocol/schema/seed/split/DEV-corpus changes.

**Historical exact next, partially fulfilled by D153:** Fly implementation/conformance and resource headroom are validated. A precommitted one-pass Fly DEV plan is now required before any Fly selection outcome.

D152 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d152-owner-accept-d151-open-s50/checkpoint.json`
- `journal/2026-10-15-d152-owner-accept-d151-open-s50.md`

## Historical D151 — Independent S40 exit ACCEPTED; fulfilled by D152 owner transition

D151 reviewed exact committed D150 checkpoint `ec68910` from a fresh detached clean worktree. The committed D150 verifier passed with `errors=[]`, recomputed winner 17, tie `[17,19]`, frontier `[9,10,17]`, exact result/selection hashes, and clean tracked worktree.

A separately authored stdlib-only reviewer that imports neither `lab002_code_s40` nor the D150 selector replayed configs **9, 10, 17, 19** over all 448 DEVELOPMENT episodes: **458,752 policy ticks**. It reconstructed the frozen Code equations and 8-token route ledger directly from DEV bytes and evaluator truth. Tuple identity, request accounting, exact metrics/family scores, all 448 action hashes/config and combined digests match D150 with `replay_errors=[]`.

Independent global exact-metric recomputation again gives winner **17**, objective tie `[17,19]` and Code Pareto frontier **[9,10,17]**. A separate frozen-protocol cross-check confirms the 32-point grid/order, objective, lower-index tie rule and Pareto rule, and finds no D149->D150 `src/scripts/tests/data` diff. No Fly or locked data was used.

D150 hard resource gates remain valid: max process CPU `0.09375s <= 0.10000s`, max RSS `11,067,392 <= 67,108,864` bytes. CPU comparative timing remains unqualified; D151 makes no speed advantage claim and S60 retains measurement-validity duties.

**Independent verdict: ACCEPT S40 EXIT GATE SATISFIED.** This review does not open S50.

**Historical exact next, fulfilled by D152:** owner accepted D151 and opened S50 / FLY_READY. Fly-inspired-32 DEVELOPMENT-only implementation/conformance is now the active next work; S60 remains closed.

D151 evidence:
- `experiments/LAB-002-social-news-radar/S40_REVIEW_D151.md`
- `experiments/LAB-002-social-news-radar/manifests/d151-independent-s40-exit-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d151-independent-s40-exit-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d151-independent-s40-exit-review/independent-replay.json`
- `experiments/LAB-002-social-news-radar/manifests/d151-independent-s40-exit-review/protocol-crosscheck.json`
- `journal/2026-10-15-d151-independent-s40-exit-review.md`

## Historical D150 — Code-32 baseline frozen; S40 EXIT CANDIDATE (accepted by D151)

The single official D150 run completed all **32 configs x 448 DEVELOPMENT episodes = 14,336 fresh AppContainer children** under committed D149 plan `a285a5c`. No manual selection rerun occurred.

Frozen Code winner is **config 17**: `(alpha=250, kappa=64, lambda_milli=750, repeat_weight=16, theta=2048)`. Exact DEV objective is `390179/458752` (`0.8505227225167411`), macro recall `6/7`, route fraction `1417/114688`. Config 19 ties the exact objective; the frozen lower-index rule selects 17. Frozen Code Pareto frontier is **[9,10,17]**.

A stdlib-only result verifier independently recomputes all 32 tuple identities/order, 448 action hashes/config and combined digests, metric conservation, exact objectives, winner/tie handling, full Pareto frontier, deterministic selection SHA, resource hard gates, post-run DEVELOPMENT pins and run-log sequence. Audit verdict: **PASS, errors=[]**. Result SHA-256 is `5cfd2d4d0f52e122c9351684f9f634d43ee7359d0f3337214b6e46657f270bb3`; deterministic selection SHA-256 is `428eaee64b45aafa9dd936e9fff38d82043ffe666bf4e2531fa6be327c05608e`.

Resource hard gates pass across all children: max process CPU `0.09375 s <= 0.10000 s`, max RSS `11,067,392 <= 67,108,864` bytes, one-core and input/consumed hash invariants pass. CPU timer qualification is insufficient for comparative speed claims (`cpu_qualified_episodes=0`); S60 retains comparative resource measurement-validity duties.

No Fly evaluation, locked LAB-002 data, benchmark or S50 transition occurred. Canonical DEVELOPMENT bytes remain unchanged.

**Verdict: S40 EXIT CANDIDATE.**

**Historical exact next, fulfilled by D151:** fresh independent S40 exit review accepted the D150 gate. A separate owner S40 -> S50 / FLY_READY decision is now required.

D150 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_BASELINE_D150.md`
- `experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json`
- `experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/result-audit.json`
- `experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/tests.json`
- `journal/2026-10-15-d150-s40-code-baseline.md`

## Historical D149 — Replacement Code-32 one-pass plan frozen; fulfilled by D150 (2026-10-15)

D149 replaces consumed plans D143 and D146 and references D148 correction commit `2571b31b7410a30cce10964929d7d9b663933f99`. It pins the corrected S40 source/test/runner blobs, inherited S20 source blobs, all five corrected DEVELOPMENT artifact hashes, CPython 3.14.4, two AppContainer lanes, delimiter-safe `S`/`R00`..`R15` framing, one-core affinity, and the immutable 100 ms CPU / 64 MiB RSS ceilings.

The official D150 attempt is predeclared as exactly **32 configurations x 448 DEVELOPMENT episodes = 14,336 fresh child runs**, one pass only, no manual rerun for selection. Grid/order, exact objective, lower-index tie rule and Code recall/route Pareto rule remain frozen. D148 prerequisite evidence is S40 12/12, D124 22/22, S20 15/15, S30 6/6, exact 32,768-tick action/full-state equivalence, 128-child clean AppContainer resource PASS with max CPU 0.0625 s, and groups-0..15 transport PASS.

The D149 plan passes `verify_plan()` against current Git/source/data pins and the predeclared D150 result path is absent. No Code-32 selection result, winner or Pareto frontier has been observed in D149.

**Historical exact next, fulfilled by D150:** the single D149-authorized D150 sweep completed, froze Code winner/frontier, and produced audited S40 EXIT CANDIDATE evidence. Fresh independent S40 exit review is now required.

D149 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_PRERUN_D149.md`
- `experiments/LAB-002-social-news-radar/manifests/d149-s40-code-prerun/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d149-s40-code-prerun/checkpoint.json`
- `journal/2026-10-15-d149-s40-code-prerun.md`

## Historical D148 — Semantics-preserving Code CPU correction validated; fulfilled by D149 plan

D148 preserves the frozen Code-32 equations, grid, action semantics, scoring, objective, tie rule, Pareto rule and the 100 ms hard ceiling. It optimizes only S40 child execution overhead: canonical-byte extraction replaces generic JSON decoding in the child, fixed arithmetic/max tracking is inlined, and the delimiter-safe D145 bootstrap uses fixed inherited nonce/tick offsets plus precomputed `R00`..`R15` payloads.

Exact equivalence passes across all 32 configs on four independent 256-tick synthetic tapes: 32,768 ticks with identical actions and full `m/c/a/d/prior_nonzero` state at every tick. Clean detached-worktree AppContainer stress covers 128 fresh children across all 32 configs and both lanes with max process CPU 0.0625 s < frozen 0.1000 s, max RSS 11,091,968 bytes < 64 MiB, one-core affinity and input/consumed hash parity. Clean transport smoke still routes groups 0..15 including group 10 correctly.

Fresh inherited gates pass S40 12/12, D124 22/22, S20 15/15 and S30 6/6. Correction source is committed at `2571b31`. No official Code-32 DEV selection retry occurred, so there is still no Code winner or Pareto frontier. D146 remains consumed and must not be rerun.

**Historical exact next, fulfilled by D149:** D148 evidence is committed/pushed and a new verified D149 one-pass plan is frozen. Exactly one D150 official attempt is now the active next action.

D148 evidence:
- `experiments/LAB-002-social-news-radar/S40_PERFORMANCE_CORRECTION_D148.md`
- `experiments/LAB-002-social-news-radar/manifests/d148-s40-performance-correction/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d148-s40-performance-correction/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d148-s40-performance-correction/probe-clean-worktree.json`
- `journal/2026-10-14-d148-s40-performance-correction.md`

## Historical D147 — Replacement Code-32 run BLOCKED on 100 ms CPU ceiling (fulfilled by D148 correction)

The committed D146 plan at `8fb4826` was pushed before launch, the new D147 output path was absent, and the second official one-pass Code-32 DEVELOPMENT attempt then began.

Before configuration 0 aggregate completion, one isolated child failed closed in `child.finish()` with `EPISODE_CPU_LIMIT_EXCEEDED:0.109375s`. The frozen Protocol V1 hard ceiling is 0.100000 s process CPU per policy/configuration/episode child. The result file remains absent; no configuration summary, winner or Code Pareto frontier exists.

This is a hard resource gate, not a comparative timer-qualification warning. The 100 ms ceiling is immutable. D146 is consumed historical run authority and **must not be rerun**.

**Historical exact next, fulfilled by D148:** a versioned semantics-preserving S40 performance correction now passes exact action/state equivalence, inherited gates and clean-worktree AppContainer resource headroom. A new D149 plan is required before any retry.

D147 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_RUN_BLOCKER_D147.md`
- `experiments/LAB-002-social-news-radar/manifests/d147-s40-code-baseline/run-failure.json`
- `experiments/LAB-002-social-news-radar/manifests/d147-s40-code-baseline/checkpoint.json`
- `journal/2026-10-14-d147-s40-code-run-blocker.md`

## Historical D146 — Replacement one-pass plan (official attempt blocked by D147)

D146 replaces the failed D143 run plan and references the D145 correction source commit `89e83b5bd0b27e4c666c49bb00c4da0acacf1ca5`. The plan pins the corrected S40 source blobs, inherited S20 source blobs, all five corrected DEVELOPMENT artifact hashes, CPython 3.14.4, two-lane Windows AppContainer isolation, exact Code-32 grid/order, exact DEV objective/tie rule, and Code Pareto rule.

The new official attempt is predeclared as exactly **32 configurations x 448 episodes = 14,336 fresh child runs**, one pass only, no manual rerun for selection. Output is a new D147 result path; D143/D144 output is not reused.

Fresh pre-run gates remain S40 11/11, D124 22/22, S20 15/15, S30 6/6 plus D145 real groups-0..15 AppContainer transport PASS. The uncommitted D146 plan also passed `verify_plan()` before this checkpoint.

**No D146 Code configuration result, winner or Pareto frontier has been observed yet.**

**Historical exact next, attempted by D147:** D146 was committed/pushed and the single D147 sweep was launched. It failed closed on the 100 ms CPU hard ceiling before config 0 aggregate completion. D146 must not be rerun.

D146 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_PRERUN_D146.md`
- `experiments/LAB-002-social-news-radar/manifests/d146-s40-code-prerun/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d146-s40-code-prerun/checkpoint.json`
- `journal/2026-10-14-d146-s40-code-prerun.md`

## Historical D145 — S40 action transport corrected (fulfilled by D146 replacement plan)

D145 preserves frozen S20 source and fixes only the S40-local child action framing that blocked D144. S40 now encodes SKIP as ASCII `S` and ROUTE groups as fixed-width ASCII `R00`..`R15`; malformed actions remain fail-closed. This removes the group-10/LF collision without changing Code-32 equations, grid, scoring, objective, tie or Pareto rules.

Exhaustive pure framing tests cover groups 0..15 and malformed payloads. Real two-lane AppContainer smoke forces groups 0..15 in order and confirms group 10 arrives correctly in both lanes, all 256 actions match, input/consumed tape hashes match, one-core affinity holds, no capabilities are granted, and no tape/truth files are exposed.

Fresh post-timeout verification passes S40 11/11, D124 22/22, S20 15/15 and S30 6/6. Fresh transport smoke again passes with max child CPU 0.015625 s and max peak RSS 10,854,400 bytes.

**No official Code-32 DEV retry has started. D143 must never be rerun.**

**Historical exact next, fulfilled by D146:** D145 evidence is committed and a new D146 one-pass plan is frozen. The D147 official attempt is now gated only on committing/pushing D146.

D145 evidence:
- `experiments/LAB-002-social-news-radar/S40_ACTION_TRANSPORT_CORRECTION_D145.md`
- `experiments/LAB-002-social-news-radar/manifests/d145-s40-action-transport/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d145-s40-action-transport/transport-smoke.json`
- `experiments/LAB-002-social-news-radar/manifests/d145-s40-action-transport/post-timeout-verification.json`
- `journal/2026-10-14-d145-s40-action-transport.md`

## Historical D144 — Official Code-32 run BLOCKED on action framing (fulfilled by D145 transport correction)

The committed D143 plan verified successfully at `72b60ab`, then the first official one-pass DEV sweep failed before configuration 0 completed with `CHILD_EXTRA_OR_EARLY_RESPONSE`. No configuration summary line was printed and no `code32-dev-result.json` file was created.

Root cause is the inherited S20 child-action wire: ROUTE is encoded as `b"R" + bytes((group,)) + b"\n"`, while the parent terminates the response at the first LF. Requested group 10 is raw byte `0x0A` (LF), so the payload self-terminates before the actual record terminator and the parser fails closed.

This is an action-transport implementation defect, not a DEVELOPMENT data, Code equation, scoring/objective or frozen protocol semantics defect. Some config-0 child episodes began, but **zero aggregate config metrics, zero winner and zero Pareto frontier** were produced or persisted.

**D143 will not be rerun.** Any new selection attempt must follow a versioned S40-local transport correction with exhaustive route-group 0..15 tests and a new precommitted run plan. Frozen S20 source/data pins remain untouched.

**Historical exact next, fulfilled by D145:** the S40-local framing correction and groups-0..15 AppContainer proof are complete. A new D146 one-pass plan is now required before any retry.

D144 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_RUN_BLOCKER_D144.md`
- `experiments/LAB-002-social-news-radar/manifests/d144-s40-code-baseline/run-failure.json`
- `experiments/LAB-002-social-news-radar/manifests/d144-s40-code-baseline/checkpoint.json`
- `journal/2026-10-14-d144-s40-code-run-blocker.md`

## Historical D143 — Code-32 pre-run freeze (official run blocked by D144)

The frozen Code-32 implementation is committed at `58c3865cab0959e6a2f829b7ad089717fe5a33d8`. D143 pins that source plus inherited isolation/scoring dependencies, the corrected five-file DEVELOPMENT corpus, CPython 3.14.4 runtime, exact 32-tuple grid/order, exact-rational objective selection, lower-index tie rule and Code recall/route Pareto rule.

Pre-run conformance passed: S40 9/9 + D124 22/22 + S20 15/15 + S30 6/6. A concurrent two-lane synthetic AppContainer smoke also passed: both fresh one-core children consumed identical 256-row tape bytes, returned the same action digest, stayed under 100 ms CPU / 64 MiB RSS hard ceilings, and received no truth/tape files.

**No official Code-32 DEVELOPMENT grid outcome has been observed yet.** The committed run plan predeclares exactly 32 configs x 448 episodes = 14,336 fresh child runs, one pass only, with no manual rerun for selection.

**Historical outcome:** the official D143 run was attempted once and blocked by D144 before config 0 aggregate completion. D143 is immutable historical evidence and must not be rerun.

D143 evidence:
- `experiments/LAB-002-social-news-radar/S40_CODE_PRERUN_D143.md`
- `experiments/LAB-002-social-news-radar/manifests/d143-s40-code-prerun/run-plan.json`
- `experiments/LAB-002-social-news-radar/manifests/d143-s40-code-prerun/checkpoint.json`
- `journal/2026-10-14-d143-s40-code-prerun.md`

## Historical D142 — Owner opened S40 / BASELINES_READY (fulfilled by D143 pre-run freeze)

The owner explicitly replied `อนุมัติ` after D141 independently accepted the S30 exit gate. This authorizes the canonical transition **S30 / DATA_READY -> S40 / BASELINES_READY** only.

Fresh `verify-dev` immediately before this checkpoint still reproduces 448 DEVELOPMENT episodes / 114,688 rows with observations SHA-256 `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d` and truth SHA-256 `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`. D142 changes lifecycle state/documentation only; no source, implementation pin, seed, split rule or corpus byte changed.

**S40 authority:** implement, evaluate, calibrate and freeze the frozen **Code-32** baseline on DEVELOPMENT only. Evaluate all 32 lexicographically ordered tuples exactly once using the frozen objective `macro_recall - 0.25*route_fraction - 0.10*min(false_requests_per_1000/1000,1)`; ties select the lower tuple index. Record/freeze the full DEV Code Pareto frontier required by Protocol V1. `Route-All -> LLM` remains a downstream workload/cost reference, not a separate LLM radar contestant.

**Still closed:** Fly-inspired-32 until S50; locked LAB-002 batch generation/inspection; benchmark/winner claims; S50/S60/S70 transition; real social raw content; FlyWire; A5 changes; protocol/schema/seed/split/DEV corpus changes.

**Historical exact next, partially fulfilled by D143:** Code-32 implementation and one-pass plan are frozen before outcomes; the official one-pass DEV grid execution is now the exact active action.

D142 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d142-owner-accept-d141-open-s40/checkpoint.json`
- `journal/2026-10-14-d142-owner-accept-d141-open-s40.md`

## Historical D141 — Independent S30 exit ACCEPTED; fulfilled by D142 owner transition

D141 reviewed exact final D140 commit `7706a62` from a fresh detached clean worktree with the corrected DEVELOPMENT corpus copied in read-only. The committed D140 broad validator returned S30 EXIT CANDIDATE with 0 failure reasons; EOL/Git-clean regression passed; truth/pair cross-check passed; S30 unit tests passed 6/6; and the unchanged mask checker found 0 mask/tick and 0 internal coverage mismatches.

Fresh D141 broad measurements, EOL regression and truth/pair outputs are semantically identical to the committed D140 clean-worktree evidence. The broad result again covers 448 episodes / 114,688 rows, 112/112 matched pairs, 112 positive earliest prefixes/deadlines, 336 negative zero-witness checks, 820 nuisance columns, maximum one-column balanced accuracy 0.50 and zero missingness/coverage mismatch rows.

D141 also adversarially modified one implementation-pinned source file only inside the detached review worktree. The corrected validator correctly failed closed with `IMPLEMENTATION_WORKTREE_GIT_CLEAN_MISMATCH`; the mutation was restored and the worktree returned clean. Thus D140 tolerates legitimate checkout EOL differences but still rejects real content drift.

Git scope review confirms D139 -> final D140 changes no canonical `src/`, `scripts/`, `tests/` or `data/`. All five canonical DEVELOPMENT hashes remain unchanged.

**Independent verdict: ACCEPT S30 EXIT GATE SATISFIED.** D141 is review-only and does not open S40.

**Historical exact next, fulfilled by D142:** owner accepted D141 and opened S40 / BASELINES_READY. Code-32 DEVELOPMENT-only baseline work is now the active next action; Fly remains closed until S50.

D141 evidence:
- `experiments/LAB-002-social-news-radar/S30_REVIEW_D141.md`
- `experiments/LAB-002-social-news-radar/manifests/d141-independent-s30-exit-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d141-independent-s30-exit-review/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d141-independent-s30-exit-review/adversarial-pin-probe.json`
- `journal/2026-10-14-d141-independent-s30-exit-review.md`

## Historical D140 — Validator reproducibility repaired; S30 EXIT CANDIDATE (accepted by D141)

D140 changes validation tooling/evidence only. The D138 broad validator's raw checkout-byte comparison was replaced with path-aware Git-clean hashing (`git hash-object --path=<path> --stdin`) against the pinned Git blob id. No DEVELOPMENT corpus byte, scientific source, implementation pin, seed, split rule, contestant code or benchmark input changed.

A dedicated EOL regression now respects repository attributes: `-text` paths retain exact raw/blob semantics, while text-normalized paths must map both LF and CRLF representations to the same pinned blob. All five implementation-pinned files pass.

The corrected validator source was committed first at `6b6d59b`. Fresh validation on both the canonical tree and a detached clean worktree at that exact commit returns the same result: **S30 EXIT CANDIDATE**, failure reasons 0, 448 episodes / 114,688 rows, 112/112 matched pairs, pair mismatches 0, maximum one-column balanced accuracy 0.50, and missingness/coverage mismatches 0. EOL regression, truth/pair cross-check and S30 unit tests 6/6 pass in both environments. Canonical and clean-worktree outputs are semantically identical and the clean worktree remains Git-clean.

The unchanged D133 mask checker again reports 0 mask/tick and 0 wire-internal coverage mismatches. All five canonical DEVELOPMENT hashes remain exactly D135/D136/D138, proving no data write occurred.

**Verdict: D139 validator reproducibility blocker CLOSED. D140 = S30 EXIT CANDIDATE.** This is not S30 exit acceptance.

**Exact next:** fresh independent S30 exit review of D140 evidence from the committed checkpoint. If accepted, request a separate owner decision before S30 -> S40 / BASELINES_READY. Do not open S40 automatically.

D140 evidence:
- `experiments/LAB-002-social-news-radar/S30_VALIDATOR_REPRO_CORRECTION_D140.md`
- `experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/tests.json`
- `experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/measurements-canonical.json`
- `experiments/LAB-002-social-news-radar/manifests/d140-s30-validator-repro-repair/measurements-clean-worktree.json`
- `journal/2026-10-14-d140-s30-validator-repro-repair.md`

## Historical D139 — S30 exit review blocked on validator reproducibility (fulfilled by D140 correction)

D139 reviewed exact D138 commit `1d581fc` from a fresh detached clean worktree. The corrected DEVELOPMENT corpus was copied in for read-only review. The committed D138 truth/pair cross-check passed and S30 validator unit tests passed 6/6, but the committed broad validator failed with `IMPLEMENTATION_WORKTREE_BYTES_MISMATCH`.

The failure is isolated to Windows checkout EOL representation. Two pinned files are committed as LF Git blobs but clean-checkout as CRLF: `src/lab002_synthetic_isolation.py` (+847 CR bytes) and `tests/synthetic_attention_d128/test_isolation.py` (+237 CR bytes). CRLF->LF normalization reproduces the pinned Git blobs exactly for all five implementation-pinned files.

**Finding:** no new corpus/data defect is demonstrated. The blocker is D138 validation-tool reproducibility: raw checkout bytes were compared directly to Git blob bytes, making the validator environment-dependent. Applying the lab's clean-checkout reproducibility standard, D139 cannot accept D138 S30 exit yet.

**Historical exact next, fulfilled by D140:** validator-only reproducibility correction completed with canonical/clean semantic-equivalent reruns. Fresh independent S30 exit review of D140 is now required; S40 remains closed.

D139 evidence:
- `experiments/LAB-002-social-news-radar/S30_REVIEW_D139.md`
- `experiments/LAB-002-social-news-radar/manifests/d139-independent-s30-exit-review/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d139-independent-s30-exit-review/clean-worktree-rerun.json`
- `experiments/LAB-002-social-news-radar/manifests/d139-independent-s30-exit-review/eol-diagnostic.json`
- `journal/2026-10-14-d139-independent-s30-exit-review.md`

## Historical D138 — S30 data validation EXIT CANDIDATE (blocked by D139 review)

D138 validated the corrected D135 DEVELOPMENT corpus without importing the S20 generator/encoder/evaluator. A versioned validator snapshot derived from the D133 checker changed only corrected file/provenance pins and D138 evidence paths; its validation logic was not relaxed. The exact derivation diff is preserved.

The broad audit checked 448 episodes / 114,688 rows, 448/448 per-episode hashes and unique identities, 112 positive / 112 paired decoy / 224 background-negative roles, 112/112 positive earliest causal prefixes/deadlines, 336/336 negative zero-witness checks, all 112 target/decoy pairs, 820 nuisance columns, 20/20 fail-closed boundary vectors, 10/10 frozen source pins and 5/5 current implementation pins.

Results: pair mismatches 0; maximum one-column nuisance balanced accuracy 0.50 <= frozen 0.55 threshold; missingness/coverage mismatches 0 in every family; failure reasons none. A separately authored truth/pair checker found 0 truth errors, 0 audit/wire errors and 0 pair errors. The unchanged standalone D133 mask checker found 0 mask/tick and 0 internal coverage mismatches.

All five canonical DEVELOPMENT file hashes were rechecked after validation and remain exactly D135/D136. No corpus byte, source, pin, seed or split rule changed. No locked LAB-002 data, contestant work or benchmark occurred.

**Verdict: S30 EXIT CANDIDATE.** This is not S30 exit acceptance.

**Historical exact next, attempted by D139:** independent S30 exit review found a clean-checkout validator reproducibility blocker. D138 remains historical candidate evidence; S40 stays closed.

D138 evidence:
- `experiments/LAB-002-social-news-radar/S30_DATA_VALIDATION_D138.md`
- `experiments/LAB-002-social-news-radar/manifests/d138-s30-validation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d138-s30-validation/measurements.json`
- `experiments/LAB-002-social-news-radar/manifests/d138-s30-validation/tests.json`
- `journal/2026-10-14-d138-s30-validation.md`

## Historical D137 — Owner reopened S30 / DATA_READY (fulfilled by D138 validation)

The owner explicitly replied `อนุมัติ เปิดเลย` after D136 independently accepted the corrected S20 exit gate. This is authority to transition LAB-002 from S20 / EXPERIMENT_LOCKED to **S30 / DATA_READY** only.

Fresh transition `verify-dev` passed immediately before this checkpoint: 448 episodes / 114,688 rows, observations SHA-256 `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d`, truth SHA-256 `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`. These are the exact corrected D135 bytes accepted by D136. D137 changes lifecycle documentation/state only; no source, implementation pin, seed, split rule or corpus byte changed.

**S30 scope:** fresh independent DEVELOPMENT data-quality/reference validation only. Validate schema/provenance/hashes, evaluator truth, causal prefixes/deadlines, 112 target/decoy pairs, nuisance/leakage controls, split/address identity, corrected missingness/coverage and fail-closed behavior. Do not repair or regenerate data during S30; any material defect blocks S30.

**Historical exact next, fulfilled by D138:** fresh full independent S30 validation completed and returned S30 EXIT CANDIDATE. Fresh independent S30 exit review is now required; S40 remains closed.

D137 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d137-owner-accept-d136-open-s30/checkpoint.json`
- `journal/2026-10-14-d137-owner-accept-d136-open-s30.md`

## Historical D136 — Independent S20 exit ACCEPTED; fulfilled by D137 owner transition

D136 independently reviewed D134-D135 without trusting the prior report as proof. Fresh Gate 1 passed on the canonical tree and again in a clean detached worktree at exact D135 commit `6160542` with no DEV corpus present: 15/15 S20 implementation, 7/7 Windows AppContainer isolation, 22/22 D124 contract, and 10/10 frozen-source pins. The clean worktree remained Git-clean.

Fresh inherited regressions pass 130/130. Fresh `verify-dev` reproduces 448 episodes / 114,688 rows with observations SHA-256 `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d` and truth SHA-256 `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`. A new temporary full DEV generation outside the repository is byte-identical to canonical data/manifests.

A reviewer-authored checker that imported neither the generator nor prior D133/D135 checkers independently reconstructed frozen opaque-key mask positions and found 0 mask/tick mismatches, 0 coverage mismatches, exactly 158 old/new changed rows, and no unexpected changed observation fields. A separate schema/provenance audit found 0 canonical JSON/schema/bounds/order/manifest errors and verified all 448 unique addresses/IDs.

**Independent verdict: ACCEPT S20 EXIT GATE SATISFIED.** This review does not reopen S30.

Non-blocking findings:
- **P1 process:** candidate fix `38b5823` was developed on an isolated branch before D134 owner authorization while canonical state was still S30. Canonical main/pins/corpus were untouched until after D134; do not repeat this lifecycle pattern.
- **P2 hygiene:** `tests/test_raw_news_signal_arena_v4.py` is stale and still asserts D-049. It is not part of the LAB-002 S20 gate and should be retired or rewritten separately.

**Historical exact next, fulfilled by D137:** owner explicitly accepted D136 and authorized S20 -> S30. Full independent S30 data validation is now the active next action; S40 remains closed.

D136 evidence:
- `experiments/LAB-002-social-news-radar/S20_REVIEW_D136.md`
- `experiments/LAB-002-social-news-radar/manifests/d136-independent-s20-exit-review/checkpoint.json`
- `journal/2026-10-14-d136-independent-s20-exit-review.md`

**Repository navigation cleanup (2026-10-14):** separate human/agent handoff
documents and the stale `PROJECT_PROGRESS_TH.md` summary were retired from the
working tree so new sessions have one unambiguous route. Checkpoint rules now
live directly in `AGENTS.md`. The startup path is `AGENTS.md -> current_state.md`;
follow only evidence explicitly named by the current checkpoint. Historical
machine `handoff-seal.json` files and `a5_*_handoff.py` scripts remain because
they are experiment evidence/code, not session instructions.

## Historical D135 — S20 missingness repair EXIT CANDIDATE (fulfilled by D136 review)

D134 owner authority was committed before source correction. D135 then integrated the minimal opaque-key mask-order mapping fix, added a regression over all 7 families x 32 paired-role addresses, passed Gate 1 (15 S20 + 7 AppContainer + 22 D124; 10/10 frozen source pins), refreshed implementation pins, and built a deterministic replacement DEVELOPMENT corpus under unchanged Protocol V1 seed/address/split rules.

Canonical replacement DEV verifies at 448 episodes / 114,688 rows with observation SHA-256 `2f71a15d3aa43d2617ee430f9b60f4e413dd439a22240dba280abb079e18ea7d` and truth-sidecar SHA-256 `09faa9a88f798d45b4a61bfc8b970696d6a2b2aa41d574ac3403262a936a1b32`. The unchanged standalone D133 mask checker now finds 0 sorted-mask-to-tick mismatches and 0 wire coverage-formula mismatches (previously 158 and 86). Old-versus-new observations differ on exactly 158 rows and only in `missing_count` / `coverage_milli`; target truth and address/role identity are unchanged.

The invalid D126 corpus remains byte-preserved at `data/processed/lab002_s20_dev_d126_invalid_d133` with its D133 hashes reverified. Inherited D122/D120/D118/D108/social-radar regressions pass 130/130; combined unique total with Gate 1 is 174/174 PASS.

**Historical exact next, fulfilled by D136:** fresh independent S20 exit review of D134-D135, followed by a separate owner decision before any S30 reopening. D136 accepted the S20 exit gate; owner transition remains pending.

D135 evidence:
- `experiments/LAB-002-social-news-radar/S20_MISSINGNESS_CORRECTION_D135.md`
- `experiments/LAB-002-social-news-radar/manifests/d135-s20-missingness-repair/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d135-s20-missingness-repair/mask-crosscheck.json`
- `experiments/LAB-002-social-news-radar/manifests/d135-s20-missingness-repair/corpus-delta.json`
- `journal/2026-10-13-d135-s20-missingness-repair.md`

## Historical D134 — Owner-authorized return S30 -> S20 for D133 repair (2026-10-13)

The owner explicitly approved the previously proposed return from S30 to S20 after D133 independently blocked S30 on 158 per-tick missingness/coverage mismatches. This is a bounded implementation/data-replacement authorization, not a protocol rewrite or permission to open S40.

Protocol V1, the D124 normative bytes, master seed, split rules, role counts, AppContainer isolation design, and all later-stage restrictions remain frozen. The invalid D126 DEVELOPMENT corpus must be preserved as historical D133 evidence before any canonical replacement. S20 may now correct only the sorted opaque-key mask-position-to-tick mapping, refresh implementation pins after Gate 1, generate a deterministic replacement DEVELOPMENT corpus under the unchanged frozen address/seed rules, and return fresh S20 evidence for independent review.

**Historical exact next, fulfilled by D135:** integrate the bounded fix after the D134 transition commit, run Gate 1, refresh implementation pins, preserve the D126 corpus, generate/verify replacement DEV, and stop for independent S20 exit review.

D134 evidence:
- `experiments/LAB-002-social-news-radar/manifests/d134-owner-return-s20-d133-repair/checkpoint.json`
- `journal/2026-10-13-d134-owner-return-s20-d133-repair.md`

## Historical D133 — Independent S30 data validation blocked (2026-10-12)

S30 validation independently recomputed the four canonical corpus file sizes
and SHA-256 pins, historical D126 generation-source/runtime pins, current D130
implementation pins, 448 per-episode hashes, all 114,688 wire rows, episode
identity/order, role counts, assigned-family prefix truth, all 112 pair checks,
and the 50/50 one-column nuisance leakage audit. These checks passed except
per-tick missingness/coverage accounting. **S30 EXIT is BLOCKED; the corpus
remains unchanged.**

The frozen D124 recipe-index mask maps 158 dropped recipe records to ticks that
do not match `missing_count` in the DEV observation stream. The same 158 rows
also fail the frozen scheduled/received coverage relation; received group
counts still match the independently reconstructed schedule. For example,
presentation ordinal 0, row ordinal 62 / tick 62 has 2 scheduled and 2
received records, but reports `missing_count=1` and `coverage_milli=500`
(expected 0 and 1000). At row ordinal 67 / tick 67, 1 of 2 scheduled records
is masked, but reports `missing_count=0` and coverage 1000 (expected 1 and
500). The D126 generator code counts `recipes[i].tick` using original recipe
order after the mask indices were defined over records sorted by opaque key.
A second standalone D124 mask-to-tick reconstruction, without importing the
primary checker or S20 code, independently confirmed the same 158 mismatches.
This is an implementation/data invalidity finding, not a reason to rewrite
Protocol V1 or repair this corpus in S30.

**Historical exact next, fulfilled by D134:** preserve the local DEV corpus and
frozen source until a separately authorized, versioned return through the state
machine. D134 records that owner-authorized return; the D133 corpus remains
historical invalid evidence and S40 remains closed.

D133 evidence:
- `experiments/LAB-002-social-news-radar/S30_DATA_VALIDATION_D133.md`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/checkpoint.json`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/measurements.json`
- `experiments/LAB-002-social-news-radar/manifests/d133-s30-validation/tests.json`
- `scripts/lab002_s30_validation.py`
- `tests/synthetic_attention_s30/test_validation.py`
- `journal/2026-10-12-d133-s30-data-validation.md`

## Historical D132 — Owner-approved S20 Exit and S30 entry (2026-10-10)

Owner explicitly approved S20 exit and opening S30 after D131 independent
S20 acceptance. The sole active canonical experiment has transitioned
S20 / EXPERIMENT_LOCKED -> **S30 / DATA_READY**. S20 is CLOSED and
ACCEPTED; **S30 data validation is OPEN, but its exit is NOT YET MET**.
The exact D125/D124 Protocol V1 remains FROZEN; A5 remains S99 ARCHIVED.

**Historical next action, completed by D133:** S30 independent DATA QUALITY/REFERENCE VALIDATION ONLY,
under the D132 checkpoint/journal scope.
Independently verify 448-episode DEVELOPMENT wire/schema/hash provenance,
112 positives and their 112 decoys, 224 negatives, 7-family causal
witness/deadline truth, pair nuisance matching, split boundaries and
label/oracle leakage guards. Only existing DEV; no locked corpus/outcomes.
Do not implement/tune Code/Fly, modify source/seed/data, open social
raw content or FlyWire, retune A5, or enter S40 prematurely.

**D132 transition evidence:**
- `experiments/LAB-002-social-news-radar/manifests/d132-owner-s20-exit-open-s30/checkpoint.json`
- `journal/2026-10-10-d132-owner-approve-s20-exit-open-s30.md`

Fresh D132 entry audit: D131 Git review pins 5/5 PASS and `verify-dev`
448 episodes/114688 rows with unchanged observation/truth SHA. D131 had
independently accepted S20 with 173/173 conformance and regression tests.
This D132 transition was documentation/state only; no S30 QA was run in that checkpoint.

## Historical D131 independent S20 Exit acceptance (fulfilled by D132)

**D131 independently ACCEPTED the S20 EXIT gate after D130; owner transition
decision is still PENDING.** No material S20 blocker remains on current
reproducibility/isolation evidence. D131 independently validated exact
D128 historical erratum 10/10, D130 current Git pins 10/10, frozen
source pins 10/10, implementation pins 5/5, DEV artifacts 4/4, and
fresh verify-dev 448 episodes / 114,688 rows. In a new detached
FINAL-D130-commit worktree with NO DEV corpus, actual Gate 1 passed
S20 14/14 + D128 AppContainer 7/7 + D124 22/22; generated pins
matched the committed Git blob exactly, and the worktree was removed.
Inherited fresh regressions passed 130/130; total 173/173.
Protocol V1 remains FROZEN, A5 S99 archived and S30 CLOSED.

R2: a versioned D130 erratum audits all 10 D128 artifact pins against exact committed Git blob bytes at D128 commit ef313b29107a4dcf65dfef9dff8c206d6200a3d7. Eight existing claims match. The two corrected report/journal pins use committed LF blobs; CRLF normalization matches exactly. The historical D128 checkpoint is preserved.

R3: D128 isolation tests create temporary synthetic protected canary files in the trusted parent before the AppContainer children start. Parent reads and verifies exact canary bytes. The probes still require denied absolute, extended, traversal and inheritable-handle access. A fresh isolated Git worktree at source commit 1ac4d80926e02941f804ad44fd3227abaffe779c passed the actual Gate 1 command and post-Gate-1 pin generation with no DEV corpus; generated pin bytes matched the committed blob.

Verification: 173/173 tests pass (the 172-test inherited set plus the D130 EOL pin regression), D125 frozen source pins 10/10, Git-clean implementation pins pass, clean-workspace Gate 1 and post-Gate-1 pinning pass, verify-dev passes, and all four accepted local DEVELOPMENT artifact byte/hash pins match. No S20 production mechanism or frozen protocol changed; the existing corpus remains byte-identical.

**Historical D131 next action fulfilled by D132:** the owner approved
S20 exit / S30 opening. D131 itself was review-only; D133 above the D132
transition records the active S30 disposition. Do not confuse historical
D131 pending language with current lifecycle authority.

D131 accepted independent S20 exit evidence:
- experiments/LAB-002-social-news-radar/S20_REVIEW_D131.md
- journal/2026-10-09-d131-rex-d130-s20-exit-review.md
- experiments/LAB-002-social-news-radar/manifests/d131-rex-s20-exit-review/checkpoint.json

Historical D130 candidate evidence:
- experiments/LAB-002-social-news-radar/S20_REPRODUCIBILITY_CORRECTION_D130.md
- experiments/LAB-002-social-news-radar/manifests/d130-d128-pin-correction/d128-artifact-pin-erratum.json
- experiments/LAB-002-social-news-radar/manifests/d130-s20-correction/checkpoint.json
- experiments/LAB-002-social-news-radar/manifests/d130-s20-correction/clean-workspace-gate1.json
- journal/2026-10-09-d130-s20-reproducibility-repair.md

Active D129 evidence:
- `experiments/LAB-002-social-news-radar/S20_REVIEW_D129.md`
- `journal/2026-10-09-d129-rex-d128-s20-review.md`
- `experiments/LAB-002-social-news-radar/manifests/d129-rex-s20-review/checkpoint.json`

Historical D128 candidate packet:
- `experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D128.md`
- `journal/2026-10-09-d128-s20-isolation-repair.md`
- `experiments/LAB-002-social-news-radar/manifests/d128-s20-isolation-repair/checkpoint.json`

Active D127 evidence:
- `experiments/LAB-002-social-news-radar/S20_REVIEW_D127.md`
- `journal/2026-10-09-d127-rex-d126-s20-review.md`
- `experiments/LAB-002-social-news-radar/manifests/d127-rex-s20-review/checkpoint.json`

**Historical D126** reported S20 EXIT CANDIDATE; D127 accepts its data
claims but qualifies its Gate 1 isolation and therefore holds S20 exit.

**D125 OWNER FREEZE and S20 opening are now the active authority.**
The owner explicitly approved Freeze D124 and proceeding to S20 on 2026-10-09.
Independent D124 review had accepted FREEZE_CANDIDATE at
`54e64a30c4aadd2601de1a5e482d2a9938810356`; accepted normative
D124 Git blob bytes are identical in the final evidence commit
`badde387b315dae7c9f3fed7f7829582e21cb2b6`.
D125 freezes exactly those bytes under
`LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V1` without rewriting any D124
candidate content. Historical D124 S10/pending language is superseded
ONLY for lifecycle authority by the D125 freeze manifest.

**Active freeze source of truth:**
`experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json`.
See the D125 checkpoint and journal.

**Exact next S20 work:** implement and pin the frozen original synthetic
generator, causal encoder, evaluator-only sidecar and deterministic
replay/harness. Prove conformance to every frozen PRNG, schema, fixture,
consumer-parity, leak/isolation and failure vector BEFORE any synthetic DEV
corpus generation. S20 may then create its predefined 448-episode DEV
source if fully valid, and stop for independent S20-exit review. No Code/Fly
contestants or calibration, locked competition, real social content,
FlyWire or A5 retuning are authorized. No scientific winner is known.

**Historical D124:** C1/8-token replay, C2/global Code Pareto veto and
C3/unique episode IDs passed independent review. D124 tests/regressions
were 152/152 PASS; D124 current/reference pins 22/22 PASS at the
owner-freeze baseline. These support the design freeze only, not
generator implementation or a Fly advantage claim.

**Historical D117 independently ACCEPTS D116 SYNTHETIC-FIRST STRATEGY, not its
readiness for Protocol freeze or S20.** D116 is documentation only:
no generated synthetic tape, tests, Code/Fly implementation or benchmark.
Fresh inherited mechanics and radar regression tests pass 13+89;
D116 pins pass 9/9. Workstream B real-data rights remain separate.

D118 is one bounded S10 protocol-hardening checkpoint to resolve:
- F1: remove policy-dependent remaining ROUTE allowance from byte-identical
  shared observations; use policy-local quota and action-state;
- F2: exact per-family causal target/decoy sufficiency rules and no-oracle
  feature-label shortcut controls;
- F3: explicit strong Code/Fly-inspired equations, resource scopes, action
  attempt/deny/deliver logs, and tick/event scheduling semantics;
- F4: explicit falsifiable distinction from archived A5 and sensible
  uncertainty/inconclusive handling for potentially 112 locked targets
  if the development target prevalence is reused;
- F5: synthetic episode/reference mapping to S10 lifecycle gates, seed/split
  custody, and reproducible no-network conformance fixtures.

**D118 may not start S20, generate locked data, implement/tune
controllers, claim advantage, open D099/D100 posts or retune A5.**
After independent review and explicit owner freeze authorization, a
separate checkpoint may advance S10->S20. D117 report/journal/checkpoint
are authoritative next startup evidence.

**Historical D114:** previously accepted D113 NO_GO for formal S20/blind benchmarking.
D113 does NOT demonstrate that Fly cannot be tested in a controlled
development engineering probe. Existing witnessed D099/D100 data remain
potentially useful for DEV-only causal mechanics under qualified internal-use,
deletion and Fly-source rights. Previous primary issuer ROUTE=0 is not a claim
that all residual traffic contains no news.

D113's static reset-every-post whole-brain proposal is not an accepted test
of Fly's stateful temporal/browser attention potential. D114 recommends a
separately authorized small D115 DEV-only causal engineering smoke, with no
semantic reference, tuning, comparative winner, S20 or locked claims.
See D114 review and journal before acting.

## Prior active decision: D-112 — Backtest-first fast screening

Owner directs a small retrospective social-evidence POC **before** any large
prospective browser/newsroom capture.

> First find out whether Fly has any cheap, fair attention-selection advantage
> over strong Code on the same reproducible historical evidence. Only invest
> in long live capture/active navigation if evidence justifies it.

The pending D111 -> D112 metadata/rights/synthetic 24-lane prerequisite is
superseded as the immediate next action. D110's proposed 24-author watchlist,
7-day dev + 7-day embargo + 28-day locked acquisition and 3,200 ROUTE-story
power target are **not mandatory gates for this distinct exploratory POC**.
They are preserved **unfrozen historical proposals** for a larger confirmatory
causal study. The small POC cannot claim their 95% lower-bound/1pp
noninferiority/15-minute detection benchmarks.

D107's browser-as-body / Code-Fly-as-controller / LLM-after-ROUTE product
architecture remains the future target, not what the first static backtest proves.
D103 no-oracle, equivalent Code/Fly evidence, blind reference, A5 S99 and
sequential state-machine gates remain binding.

## Critical data honesty

Classify retrospective evidence BEFORE any semantic labels:

- A — contemporaneous first-observed tape with locally witnessed clock: causal
  prefix and conditional local observed latency possible if coverage permits.
- B — contemporaneously saved snapshots with acquisition clock/order: limited
  witnessed-prefix claims according to known gaps.
- C — later snapshot of older posts without revision/first-observed history:
  **static SKIP/ROUTE triage only**, NO early-detection/15m news latency claim.
- REJECT — provenance/rights/history/leakage not good enough even for screening.

Never use future engagement/replies/revisions/market outcomes, hidden labels or
LLM News Value scores as contestant input. Unknown historical features are
masked equally. Code and Fly see identical allowed evidence and routing budgets.

D101 has 101,583 raw social frames in a bounded contemporary recording and
28,757 English scored cards but ZERO primary ROUTE stories. D108 is a short
20-item Reuters mechanics tape, also not a ready quality holdout.
Reuse permitted retained bytes for feasible **development** screening; previous
opened/judged samples cannot become fresh locked data.

Candidate bounded POC: around 500–2,000 naturally sampled presentations,
20–30 distinct definite ROUTE stories if actually available, and at least
200 non-ROUTE presentations. These are **candidate directional screening
figures**, not observed counts or powered certification. Missing supply means
INCONCLUSIVE / NO_GO, not selective window replacement.

## Superseded historical next action: D-113

Stay S10 / UNFROZEN. Codex takes one bounded historical-data feasibility block:

1. Verify startup baseline and inventory existing D099-D101/D108 retained
   content provenance, source rights, witnessed timestamp quality and supply
   warnings; do not repurpose judged holdout evidence.
2. If no credible internal corpus, inspect at most TWO $0 external social
   archive candidates, then make a GO/NO_GO source recommendation.
3. Grade evidence A/B/C/REJECT and define field-by-field future-leakage masks.
4. Predeclare one natural retrospective sampling frame and sealed dev/blind
   split by time/source/event-family as far as available, BEFORE semantic labels.
5. Draft minimal screening-specific Protocol V0: permitted inputs, strong Code,
   named Fly mechanism, matched quota, small human reference, uncertainty and
   runtime-cost accounting, with a quick stop rule.
6. Return provenance and freeze-readiness report for Rex/owner independent review.

D113 may inspect bounded retrospective data/provenance read-only for feasibility.
It must NOT implement/tune Code/Fly, run a benchmark, open holdout semantic
labels, start a 42-day capture, silently lower claims, freeze V0/V1, enter S20,
or retune A5. Later phases S20->S90 stay sequential.

## Authoritative startup references

- experiments/LAB-002-social-news-radar/S10_BACKTEST_FIRST_REPLAN_D112.md
- experiments/LAB-002-social-news-radar/backtest-first-plan-d112.json
- experiments/LAB-002-social-news-radar/manifests/d112-backtest-first-replan/checkpoint.json
- journal/2026-10-09-d112-backtest-first-replan.md
- experiments/LAB-002-social-news-radar/S10_REVIEW_D111.md
- experiments/LAB-002-social-news-radar/STAGE1_ATTENTION_PROTOCOL_D110.md
- experiments/LAB-002-social-news-radar/S10_BROWSER_SCOUT_REPLAN_D107.md
- experiments/LAB-002-social-news-radar/S10_REVIEW_D101.md
- experiments/LAB-002-social-news-radar/S10_CONTRACT_SOURCE_RESOLUTION_D106.md
- experiments/LAB-002-social-news-radar/PROTOCOL_V1_DRAFT.md

D110/D111 and older checkpoints remain historical evidence and are not rewritten.
Unrelated untracked docs/, translations/, third_party/ and
journal/2026-10-06-s40-b5-technical-vr-smoke.md must be preserved/excluded.

## D-113 checkpoint — retrospective feasibility (2026-10-09)

Recommendation: **NO_GO for starting the retrospective screening experiment**.
LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived. D099 and
D100 are Grade A only for bounded locally observed capture prefixes, but are
previously judged development evidence with zero primary issuer ROUTE stories;
D108 is Grade B mechanics-only background. Two external C-grade candidates
were screened without downloading content: a 101,040-row Dec-2025 anonymized
Bluesky dataset and a 235M-post Zenodo archive. Neither clears source rights,
collection provenance, natural sample completeness and blind readiness.
ROUTE prevalence remains unknown. FlyWire v783 LIF is a real candidate
mechanism/provenance, but its local source documentation lists CC BY-NC-SA 4.0
and no news-text transduction exists; commercial-use rights remain unresolved.

Protocol V0 is an unfrozen proposal only. No social data was downloaded, no
labels opened, and no Code/Fly implementation/tuning, benchmark, freeze, S20,
42-day capture, access bypass, or A5 retune occurred. Do not make the 42-day
capture the default if this source path stops.

Next action: independent Rex/GPT review of D113 report/evidence/protocol and
this commit; then owner decides whether to stop or return to S10 for specific
source-rights and sampling clearances. No S20 before a separately accepted
freeze-ready protocol.

Read `experiments/LAB-002-social-news-radar/S10_RETROSPECTIVE_FEASIBILITY_D113.md`,
`experiments/LAB-002-social-news-radar/S10_SCREENING_PROTOCOL_V0_D113.md`,
`experiments/LAB-002-social-news-radar/manifests/d113-retrospective-feasibility/evidence.json`,
`experiments/LAB-002-social-news-radar/manifests/d113-retrospective-feasibility/checkpoint.json`,
and `journal/2026-10-09-d113-retrospective-feasibility.md`.

## D115 checkpoint — rights-gate NO_GO (2026-10-09; historical next action superseded by D116)

D115 stopped before reading raw post content. Available D099/D100 records do
not establish project-specific internal processing rights or a workable
retention/deletion procedure. Current FlyWire v783 guidance is CC BY-NC 4.0;
D113 local documentation also records CC BY-NC-SA 4.0, neither qualified for
commercial newsroom use. No raw posts, labels, or hidden references were
opened; no slice, encoder, policies, replay, tests, or benchmark were created.
LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived.

At D115, the next action was to obtain documented internal processing rights
and workable retention/deletion terms before opening raw content. D116 now
supersedes that as the immediate LAB-002 path: original synthetic data and an
independently authored Fly-inspired mechanism remove those dependencies from
Workstream A. Workstream B retains the rights questions below. The independent
GPT review accepted the D115 checkpoint. Do not retune A5.

See `experiments/LAB-002-social-news-radar/S10_D115_RIGHTS_GATE_NO_GO.md`,
`experiments/LAB-002-social-news-radar/manifests/d115-dev-causal-engineering/`,
and `journal/2026-10-09-d115-dev-causal-engineering-smoke.md`.

## Historical D114 recommendation — superseded by D115 rights gate

D114's proposed engineering smoke was stopped at the D115 rights gate above;
the following text records the prior recommendation only.

**Formal retrospective backtest remains NO_GO** until source, rights,
independent holdout, reference and freeze gates are satisfied.

For the next separate owner-authorized work block, prefer the existing
D099/D100 witnessed raw DEV tape instead of searching further archives.
Run a small, time-bounded engineering/conformance diagnostic ONLY after
confirming permissible internal processing and Fly mechanism provenance.

It should prove shared causal observations, stateful temporal Fly mapping,
strong bounded Code interface, equal budget/action semantics, deterministic
replay and resource accounting. No hidden News Value evaluation, benchmark
quality/advantage claim, locked data, Code/Fly calibration, S20 or A5 retune.
If existing raw evidence or an authorized Fly mechanism cannot be used, stop
and return a single concrete owner permission/source choice.

- experiments/LAB-002-social-news-radar/S10_REVIEW_D114.md
- experiments/LAB-002-social-news-radar/manifests/d114-rex-review/checkpoint.json
- journal/2026-10-09-d114-rex-d113-review.md

## Latest checkpoint: D116 synthetic-first replan (2026-10-09)

**LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived.** D116
proposes an original deterministic synthetic temporal-attention arena as
Workstream A, independent of external social data and FlyWire. Workstream B
tracks real-social rights separately and does not block A. Protocol V0 is a
proposal for independent review only; no generator, encoder, controller,
dataset, fixture, or benchmark was implemented/run, and no freeze or S20
transition occurred.

The protocol defines a shared causal numeric encoder, strong bounded Code
candidate, independently authored stateful Fly-inspired candidate, seven
predeclared scenario families, hidden evaluator truth, disjoint development and
future locked sets, 32 development configurations per candidate, an equal 8
ROUTEs per 256 ticks per-episode budget, 100 ms CPU and 64 MiB policy-memory
envelopes, paired quality/cost/time metrics, and provisional continuation/stop
rules. The D-116 amendment in `STATE_MACHINE.md` makes the original synthetic
generator sufficient for this limited S20 source path; all other freeze gates
remain binding. The protocol expressly does not simulate the FlyWire
whole-brain connectome and cannot support claims about real investment-news
performance.

Workstream B separates access, internal analysis, storage/reuse, deletion,
publication/redistribution, and commercial-use rights. Their status remains
unresolved where D115 found no affirmative evidence; this is not a finding that
all internal analysis is prohibited. Do not open D099/D100 raw content before
its own gate. No new archive search or 42-day capture is planned.

**Exact next action:** independent Rex/GPT review of D116 report, protocol,
generator specification, rights matrix, and checkpoint. Remain S10 until that
review is resolved and the owner explicitly authorizes protocol freeze. Then
build/pin the generator, encoder, evaluator, and split controls in a separate
S20 checkpoint; continue sequentially through S30–S90.

See `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_FIRST_REPLAN_D116.md`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D116.md`,
`experiments/LAB-002-social-news-radar/synthetic-attention-plan-d116.json`,
`experiments/LAB-002-social-news-radar/synthetic-generator-spec-d116.md`,
`experiments/LAB-002-social-news-radar/rights-dependency-matrix-d116.md`,
and `journal/2026-10-09-d116-synthetic-first-replan.md`.

## D117 independent review pointers (active)

- experiments/LAB-002-social-news-radar/S10_REVIEW_D117.md
- journal/2026-10-09-d117-rex-d116-review.md
- experiments/LAB-002-social-news-radar/manifests/d117-rex-review/checkpoint.json

Next: **Fresh independent review of the D118 freeze-readiness packet.** Owner
freeze/S20 remain CLOSED. Prior D116 research and D117 review are complete; do
not repeat source research or treat D116 as an active proposal.

## Latest checkpoint: D118 synthetic protocol hardening (2026-10-09)

LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived. D118
revised Protocol V0, generator/evaluator/mechanism specification, machine plan,
freeze-readiness matrix, static fairness divergence fixture, report and journal.
The common observation schema is action-independent; quota and request ledger
are policy-local. Seven numeric causal-prefix predicates, Code-32 and Fly-
inspired-32 equations/grids, route request/denial/delivery and resource scopes,
112-target uncertainty handling, and synthetic lifecycle gate mappings are
proposed and pinned in the D118 checkpoint.

No generator or episode data was created; no controller was implemented,
calibrated or benchmarked; no locked data, social content, FlyWire dependency,
A5 retuning, protocol freeze or S20 transition occurred. D118 is a design and
static-fixture checkpoint only. Workstream B rights remain separate.

**Historical D118 action (fulfilled by D119):** D119 completed the fresh
independent review and accepted only the S10 hardening checkpoint. D118
Protocol is NOT freeze-ready; next is one D120 synchronized S10 correction
of the five contract gaps listed at the top of this file. Owner freeze and
S20 remain closed.

Read `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_PROTOCOL_HARDENING_D118.md`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D118.md`,
`experiments/LAB-002-social-news-radar/synthetic-generator-spec-d118.md`,
`experiments/LAB-002-social-news-radar/synthetic-attention-plan-d118.json`,
`experiments/LAB-002-social-news-radar/S10_SYNTHETIC_FREEZE_READINESS_D118.md`,
`experiments/LAB-002-social-news-radar/manifests/d118-synthetic-protocol-hardening/checkpoint.json`,
and `journal/2026-10-09-d118-synthetic-protocol-hardening.md`.

## Historical D119 review pointers

- experiments/LAB-002-social-news-radar/S10_REVIEW_D119.md
- journal/2026-10-09-d119-rex-d118-review.md
- experiments/LAB-002-social-news-radar/manifests/d119-rex-review/checkpoint.json

D120 is complete as **S10 protocol correction only**, not automatic freeze or S20.

## Latest checkpoint: D120 synthetic contract completion (2026-10-09)

D120 aligns the revised Protocol, generator/evaluator/mechanism specification,
machine plan, canonical schema, golden vectors, two-consumer fixture and
freeze-readiness matrix. Its binary recommendation is **FREEZE_CANDIDATE**.
The package defines exact observation bytes, deterministic generation and
fail-closed witness rules, route metrics, DEV-only operating-point selection,
two-batch inference, and the S10/S20 pin boundary with new high-entropy seed
custody. No locked seeds or tapes were created.

Static no-network D120 tests pass 8/8; inherited D118 fixtures 3/3, browser
mechanics 13/13 and social-radar regressions 89/89 pass. JSON parsing and Git
diff checks are recorded in the D120 checkpoint. No generator, controller,
benchmark, social data, FlyWire, A5 retune, freeze or S20 transition occurred.

Read the D120 protocol/spec/plan/readiness files, `journal/2026-10-09-d120-synthetic-contract-completion.md`,
`experiments/LAB-002-social-news-radar/manifests/d120-synthetic-contract-completion/checkpoint.json`,
and the D120 report. The former next action of fresh independent review
was fulfilled by D121. D121 identified two precise freeze blockers; owner
freeze remains a separate decision after D122 repair and independent review.

## Active D121 review (2026-10-09)

- experiments/LAB-002-social-news-radar/S10_REVIEW_D121.md
- journal/2026-10-09-d121-rex-d120-review.md
- experiments/LAB-002-social-news-radar/manifests/d121-rex-review/checkpoint.json

D122 is a surgical S10 correction of the two recorded contradictions ONLY,
followed by a new independent freeze candidate check and separate owner
approval. Until then S10/UNFROZEN and A5 S99 remain authoritative.

## Latest checkpoint: D122 targeted protocol correction (2026-10-09)

Read `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_PROTOCOL_CORRECTION_D122.md`, `S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D122.md`, `synthetic-generator-spec-d122.md`, `synthetic-attention-plan-d122.json`, `S10_SYNTHETIC_FREEZE_READINESS_D122.md`, `tests/synthetic_attention_d122/`, `journal/2026-10-09-d122-targeted-protocol-correction.md`, and `experiments/LAB-002-social-news-radar/manifests/d122-targeted-protocol-correction/checkpoint.json`.

Historical D122 author verdict was FREEZE_CANDIDATE. D123's fresh
independent review has now qualified it as NOT FREEZE-READY due to C1/C2/C3.
LAB-002 remains S10 / LAB_READY / UNFROZEN; A5 remains S99 archived.
D120/D122 artifacts remain unchanged; owner freeze and S20 stay CLOSED.

## Latest D123 independent review and exact D124 action

- experiments/LAB-002-social-news-radar/S10_REVIEW_D123.md
- journal/2026-10-09-d123-rex-d122-review.md
- experiments/LAB-002-social-news-radar/manifests/d123-rex-review/checkpoint.json

D124: S10 **single bounded** repair of impossible 8-token golden trace,
global strong-Code Pareto comparator oversight, and the duplicate
episode-ID PRNG address ambiguity. No unrelated source/protocol redesign.
Return a binary independent review before separate owner freeze approval.

## Latest checkpoint: D124 three-defect correction (2026-10-09)

Read `experiments/LAB-002-social-news-radar/S10_SYNTHETIC_PROTOCOL_CORRECTION_D124.md`, `S10_SYNTHETIC_ATTENTION_PROTOCOL_V0_D124.md`, `synthetic-generator-spec-d124.md`, `synthetic-attention-plan-d124.json`, `S10_SYNTHETIC_FREEZE_READINESS_D124.md`, `tests/synthetic_attention_d124/`, `journal/2026-10-09-d124-three-defect-correction.md`, and `experiments/LAB-002-social-news-radar/manifests/d124-three-defect-correction/checkpoint.json`.

Historical D124 status: FREEZE_CANDIDATE, accepted by independent review.
The owner subsequently approved Freeze and opening S20 in D125; see active
freeze manifest at the TOP of this file. The D124 historical artifacts
remain unchanged and their old lifecycle headers do not override D125.

## Active D125 owner freeze / S20 work (2026-10-09)

- experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/lab002-synthetic-protocol-v1-freeze.json
- experiments/LAB-002-social-news-radar/manifests/d125-owner-freeze-s20-open/checkpoint.json
- journal/2026-10-09-d125-owner-freeze-open-s20.md

**S20 allowed scope:** generator, encoder, evaluator-only sidecar, harness,
source/hashes/fixtures/DEV acquisition after validated conformance. S20 is
OPEN; its exit is NOT yet satisfied, S30 CLOSED, Code/Fly contestants and
locked scientific evaluation NOT STARTED.

## Latest checkpoint: D126 S20 implementation and DEV corpus (2026-10-09)

LAB-002 remains **S20 / EXPERIMENT_LOCKED / Protocol V1 FROZEN**. A5 remains
**S99 ARCHIVED**. Gate 1 and Gate 2 pass. The frozen generator, canonical
observation encoder, isolated evaluator/sidecar, and one-row causal replay
harness are implemented and pinned before corpus generation.

The fixed DEVELOPMENT set contains 448 episodes and 114,688 rows: 112 target
positives, 112 paired decoys, and 224 background negatives. Episode IDs are
448/448 unique; all 112 pairs pass nuisance checks; maximum audited one-column
nuisance balanced accuracy is 0.50. Deterministic regeneration matched all
448 tape hashes and the complete contestant-visible and evaluator-only byte
streams. The local-only corpus is in data/processed/lab002_s20_dev/; separate
manifests/hashes and full source/runtime provenance are pinned in D126
checkpoint and the local manifests.

Fresh suites pass 165/165 total (S20 13, D124 22, D122 16, D120 9, D118 3,
D108 13, social-radar 89). No locked data/secret, Code/Fly policy, comparison,
social raw content, FlyWire use, or A5 modification occurred.

**Verdict: S20 EXIT CANDIDATE.** Stop for independent Rex/GPT review; do not
advance to S30 automatically. Read
experiments/LAB-002-social-news-radar/S20_IMPLEMENTATION_REPORT_D126.md,
journal/2026-10-09-d126-s20-implementation.md, and
experiments/LAB-002-social-news-radar/manifests/s20-implementation/checkpoint.json.
