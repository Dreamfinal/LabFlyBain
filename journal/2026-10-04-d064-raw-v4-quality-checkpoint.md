# D-064 — Raw V4 quality diagnosis and generic guards

## Scope/startup

2026-10-04 Asia/Bangkok; runs recorded 2026-10-03 UTC. Started from clean `cd662d7c19a64db5857bb43cb24c94da963639a8` main; fetched origin, same HEAD. Read AGENTS → current_state → ROADMAP → STATE_MACHINE → LAB_CHARTER → DECISIONS including D-063 → referenced D-063 journal/handoff → HANDOFF_PROTOCOL. ROADMAP had stale D-062 active-route text; this checkpoint aligns it with D-063/D-064. S10 owner-authorized development only. No holdout/tuning-feed acquisition, Luna/native/API/model calls or automation change.

TopTeam fallback resolved the existing external workspace:
`C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee`.
Repository supersedes stale D-062 external memory. No team-control files were created in the repository. Artifact paths below are relative to its `artifacts/code-fly-expansion-v4/`. Raw headlines/IDs and large reviews remain external.

## Preservation and source qualification

`codex-d064-20261003-audit1/preserved-artifacts-before.json` hashes 1,762 prior files. `existing-trials.json` inspects r1..r4 plus discovered r5/r6/r7/r8/current1/channel1. r4 is complete with differing graph/runner/engine snapshots; r7/r8 already claim cap24. Every old raw-trial graph snapshot differs bytewise from repository graph. Names/metadata alone cannot qualify current source. All old artifacts remain unchanged; final `checkpoint-audit.json` verifies all 1,762 hashes. New directories were exclusive; no deletion/overwrite, including an earlier sample made before fixing the sampler.

## Source/tests and generic changes

Initial targeted suite: 24 angle graph/engine + 5 v4 engine tests passed. One mistyped discovery glob initially ran zero tests; it was corrected, not counted as a pass. quality_probe_v4.py/test_v4_engines.py were reviewed despite uncertain prior authorship.

- Sampler v2 stores `cards[player]`: the old compact sample preferred Code even if Fly had different evidence. Shared signatures do not justify shared verdicts. Invalid sample sizes fail; coarse signatures remain diagnostics, not semantic dedup.
- Actor-only product/technology/content/availability role combinations require an additional fact bridge rather than unconditional role compatibility. This is provisional precision filtering, not proof that lexical overlap constitutes a mechanism. No company/headline/ID exception.
- Product comparisons lacking high-event roles and conditional `Your … could/how …` guides cannot qualify just by recognizing objects. Actual launch/support facts inside tutorial formats remain an extraction design question.
- Numeric/passive share trades become ownership; `Financial` in a holder name does not invent financial results. Actual earnings terms remain financial. Holdings do not become market moves merely from the word shares.
- No generator expansion, added lenses/wording, cap/threshold change, Fly circuit change or contract change. Cap24 remains a development hypothesis.

One old test admitted a hotel opening and a different-venue show closure via actor/distribution/availability alone. It failed under the intentional stricter gate; expectation now rejects the unsupported bridge. Added generic synthetic positive/negative examples for products/content, a supported shared fact topic, comparisons/guides and ownership. This is disclosed rather than adjusting the gate to reproduce a teacher answer.

Added `audited_angle_probe_v4.py` (fresh-process CPython read hook before harness import; matrix reads raise) and `postrun_regression_v4.py` (separate post-run process; checks actual reviewed v11 index hashes). Tests retain divergent player cards, refuse overwrite, reject recovering a relation by unioning anchors across unrelated cards, and avoid attributing pending candidates to diversity suppression.

At quality2, **39 passed**: 30 angle graph/engine + 5 v4 engines + 4 post-run quality/regression. The subsequent internal atomic stage adds tests; final targeted total is **53 passed**: 13 atomic + 30 angle graph/engine + 5 v4 engines + 5 post-run quality/regression. Full repository suite not run/claimed. `git diff --check` is a completion check.

## Measured stages

All fresh trials: 40 ticks/686 records, feed SHA256 `9378f74796f37b6e69ff20997889391e1ee0fdcba500dd8f4797aa3d939359f7`.

| Revision | Player | Extractor events | Edges | Candidate keys | Emitted IDs | Pair / multi |
|---|---|---:|---:|---:|---:|---:|
| baseline1 (`cd662d7`) | Code | 220 | 2,608 | 3,115 | 1,692 | 1,445 / 247 |
| baseline1 | Fly | 220 | 2,608 | 3,115 | 1,692 | 1,442 / 250 |
| quality1 (bridge/guide guard) | Code | 218 | 2,384 | 2,858 | 1,587 | 1,351 / 236 |
| quality1 | Fly | 218 | 2,384 | 2,858 | 1,588 | 1,351 / 237 |
| quality2 (+ ownership parsing) | Code | 218 | 2,333 | 2,807 | 1,554 | 1,323 / 231 |
| quality2 | Fly | 218 | 2,333 | 2,807 | 1,555 | 1,323 / 232 |

Names: `{code,fly}-raw-v4-codex-d064-{baseline1,quality1,quality2}`. Events are extractor title-events, not editorial-verified atomic identities. Edges/keys/IDs are structural. **Semantic distinct relationships, semantic unique angles and full editor PASS are unknown.** Runner generation_target_687_met is count-only, not the business gate.

Latest accounting: 218 accepted + 120 exact duplicates + 57 heuristic near copies + 291 roleless/unanchored/rejected = 686. Near-copy rejections are not presumed correct. Both cite 210 raw IDs; max reuse 24; budget suppresses 1,253/1,252 candidate versions; pending zero does not prove suppressions unusable. Exact evidence+family duplicates zero; distinct evidence sets 1,445 each are not semantic uniqueness. Exact writer-question strings 299 each are not a quality gate.

Latest entity card occurrences: Intel 558 each, Google 552 each, Boeing 361/362. They overlap, not disjoint classes. Raw-ID cap leaves event-cluster/entity hub concentration unresolved.

Latest replay wall/CPU: Code 19.310505/18.734375 s, Fly 19.032006/18.796875 s; import/init 0.007572/0.047880 s; max sampled RSS 45,916,160/49,238,016 bytes. Scope includes replay, validation, source checks and I/O, excludes interpreter/harness startup; RSS after ticks, not true peak. Runtime inference tokens zero; preparation/root/review usage and billing not measured here. No winner/speedup claim.

## No matrix runtime and integrity

Each trial has runtime-read-audit.json. Matrix paths/runtime-prior reads raise; none observed/attempted. Evidence is CPython open events, not OS-wide native-extension tracing. Static inspection supplies raw chunks only to athletes; Fly imports topology through fly_angles_v2, whose gdelt_probe/common dependency supplies constants/helpers, not matrix. No teacher question/pattern is athlete input.

The first audit revalidates all **240** baseline/quality commits: exact feed chunks, prior-state chain, schema/envelope, prefix/title/evidence/date/order, input/output digests, reconstructed latest index, source snapshots and cap24 state. quality2 source bytes matched the repository at that stage; they differ after atomic integration. The final atomic4 audit separately verifies 80 latest commits against current source, fact-span/raw provenance and the retained two-record/two-headline gate. Earlier revisions preserve their different sources. Audit wrapper hash is separately recorded. Helper source copies are kept with the external checkpoint.

## Quality sample and root editorial opinion

| Sample | Actual Code / Fly cards | Code PASS / DUP / REJECT | Fly PASS / DUP / REJECT |
|---|---:|---:|---:|
| baseline2: 100 signatures | 100 / 100 | 11 / 15 / 74 | 11 / 15 / 74 |
| quality1: 40 signatures | 39 / 40 | 4 / 2 / 33 | 4 / 2 / 34 |
| quality2: 40 signatures | 39 / 40 | 4 / 2 / 33 | 4 / 2 / 34 |

Samples: `quality-v4-codex-d064-{baseline1,baseline2,quality1,quality2}`. baseline1 preserves original sampler, baseline2 uses actual player cards. Verdicts: `editorial-v4-codex-d064-{baseline1,quality1,quality2}/review.json`, by actual player/card ID with reasons and same-player PASS duplicate references.

These are **root AI opinions**, not independent/blind/human gold. Sampling is family-stratified and favors coarse-signature representatives; samples differ across revisions. No population PASS count/rate, improved-quality claim or full 687 claim. quality2 applies prior root opinions only after comparing every editorial field (all except confidence/first timestamp); three changed card types reviewed explicitly. This reuse is disclosed, not a fresh independent review.

Failure categories: one trading event becomes many title-events; global sentiment gives false contrast (energy cuts vs rebound, index gain vs constituent fall); unrelated products/IP/venues share actor; holdings periods unknown; triplets add recap/context; generic questions omit the fact making the relation useful. Later sample shows dropping a lawsuit misread as stock decline. Current guards do not solve those deeper defects.

Bounded positive WATCH examples: production restriction vs restored operating capacity; rival delivery slots vs constrained expansion; forecast vs analyst response with timing checks; supply/operation/compensation chain. Angles per distinct relationship across the corpus remain unmeasured.

## Post-run training regression

`regression-v4-codex-d064-{baseline1,quality1,quality2}/regression.json` retains hashes/categories. It runs in a separate process after both full raw trials finish, reading existing reviewed v11 cards only then.

| Revision | Code same-card anchor sets / all anchors anywhere / ≥1 anchor | Fly |
|---|---:|---:|
| baseline1 | 26 / 38 / 40 | 19 / 28 / 40 |
| quality1 | 24 / 35 / 38 | 18 / 26 / 37 |
| quality2 | 24 / 35 / 38 | 18 / 26 / 37 |

Latest first-missing-stage categories: Code emitted 24, event absent/deduplicated 2, candidate absent 5, resolved/diversity-or-update 9; Fly 18/12/2/8. Reference headline variants differ by player. Exact anchor recovery is **not** teacher question/mechanism recovery or PASS. Resolved cannot distinguish suppression from an updated emitted representation with the available logs; no attribution is invented. Event absent may be a valid near-copy collapse. No exceptions to force 40/40. Next review must label specific misses bug/intentional/unresolved with evidence. D-063's earlier 25/19 is preserved history with different graph/method.

## Owner/advisor clarification and approved boundary

Owner reiterated substantive angles instead of combinations/wording; shared frontend is development scaffold only. Formal attention-vs-ranking versus independent semantic discovery must be declared/approved before competition. No contestant meaning or future contest was changed here.

Owner relayed GPT advice: Atomic Fact → Event Identity → Relation → Editorial Angle; keep disclosure/forecast separate from reaction, retain catalysts, bind direction to subject/metric, structure mechanism/verification fields, drop-one novelty. Advice is not measured evidence.

Concrete plan: [ATOMIC_FACT_PROPOSAL_V4.md](../experiments/LAB-001-market-loom/ATOMIC_FACT_PROPOSAL_V4.md). Owner explicitly selected **internal AtomicFact with at least two distinct raw records / two distinct headlines per emitted/countable angle**. A headline may contain several facts, but they cannot replace the two-news condition. Any single-headline angle remains a separate diagnostic/proposal until a future owner decision changes the contract. No schema/validator change. Owner authorized implementation and commit/push of this checkpoint.

## Internal AtomicFact foundation and independent code review

`atomic_facts_v4.py` stores title-grounded facts with bound subject, class, predicate, metric, direction, quantities, local period, source record and literal offsets. It preserves all fact versions and catalyst text annotations. `EventGraphV4.ingest` records facts even for raw titles later deduplicated; separate atomic indexes/source snapshots are saved by the runner. The existing candidate machinery still uses legacy title-events. Neither atomic count nor diagnostic cluster count is an editorial count.

Reaction identities canonicalize shares/stocks/equities separately from index, preserve direction changes, and use an explicitly labeled availability-day proxy. This is **not an exchange-session identity**: UTC midnight can split a session and one day can contain distinct sessions. It is diagnostic only, never active editorial dedup. Unknown subjects are omitted. Catalyst text is retained but is not proven causality or a complete extracted catalyst-event/edge graph. Mechanism/verification fields and drop-one novelty are not implemented yet.

Atomic2 full replays retained 28 fact versions/23 clusters/27 records with facts. A read-only TopTeam reviewer (code review role, not the paused Luna contestant) found three correctness defects: disclosure/regulatory actor inheritance across clauses, equity/index identity collapse, and assigning the first headline period to all facts. Generic clause/cross-actor guards, separate instrument identities and local period binding fixed these, with synthetic regressions. Atomic3 retained the intermediate source/results. Recheck found a fourth defect: provenance spans swallowed comma-separated later events. Structural punctuation and next-actor boundaries now stop spans while preserving numeric separators. No corpus headline/company/record-ID exception was added.

The first atomic1 attempt failed during harness import before feed read or trial-directory creation: Windows Python lacks `os.O_ACCMODE`; a modified runner triggered a bytecode-cache write path. The wrapper now derives its access mask from exposed read/write flags; a targeted test covers this. The failed import is recorded separately as `bootstrap-failure-atomic1.json`, not as an athlete rejection or completed trial. The wrapper raises on matching forbidden reads even during import, but cannot write its trial audit artifact if harness import fails before resolving the destination; this operability limitation remains explicit.

Final source runs use fresh names `{code,fly}-raw-v4-codex-d064-atomic4`, never reuse intermediate directories. Both complete 40/686 cap24. Separate `quality-v4-codex-d064-atomic4` and `regression-v4-codex-d064-atomic4` run after replay. Whole actual card objects and sampled cards match quality2 exactly; `editorial-v4-codex-d064-atomic4` reuses the recorded root opinion only after this comparison, not a new independent editorial judgment. Regression anchor counts remain Code24/Fly18.

Atomic4 per player: **24 fact versions, 18 diagnostic identity clusters (3 proxy reaction clusters), 24 raw records with facts**. This is narrower than atomic2/atomic3 after conservative fixes; not a coverage or quality success. Legacy graph remains 218/2,333/2,807 and emitted IDs 1,554/1,555. Whole semantic distinct relationships and full editor PASS remain null. Additional generic extraction/binding work is necessary before replacing the semantic frontend.

Latest resource wall/CPU: Code 21.638297/21.265625 s, Fly 20.220325/19.562500 s; import/init 0.016505/0.062069 s; max sampled RSS 46,133,248/50,327,552 bytes. Same measurement limitations as above, no performance winner claim.

`codex-d064-20261003-audit1/atomic4-checkpoint-audit.json` verifies all 1,762 prior hashes unchanged, 80 latest commits/state chains/digests/feed-prefix/schema, current source snapshots, audit wrapper hash, all output cards with at least two distinct raw records/headlines, cap24, literal fact spans/catalyst provenance, and exact actual-card/sample equivalence to quality2. The independent code review final recheck found no remaining material issue in the requested diagnostic scope; full semantic/editorial review remains separate. Its findings/recheck and reproducible helper copies are preserved in a new external checkpoint directory.

## Commands/reproduction and next action

Python used: `C:/Users/Topkisser/AppData/Local/Python/pythoncore-3.14-64/python.exe`, with PYTHONPATH=src for tests and UTF-8 output. From repo root:

```text
python -m unittest discover -s tests -p test_angle*_v4.py
python -m unittest discover -s tests -p test_atomic_facts_v4.py
python -m unittest discover -s tests -p test_v4_engines.py
python -m unittest discover -s tests -p test_postrun_quality_v4.py
python experiments/LAB-001-market-loom/audited_angle_probe_v4.py --player code --trial NEW-LOWERCASE-NAME
python experiments/LAB-001-market-loom/audited_angle_probe_v4.py --player fly --trial ANOTHER-NEW-NAME
python experiments/LAB-001-market-loom/quality_probe_v4.py --code-trial CODE-NAME --fly-trial FLY-NAME --name NEW-SAMPLE-NAME --sample-size 100
python experiments/LAB-001-market-loom/postrun_regression_v4.py --code-trial CODE-NAME --fly-trial FLY-NAME --name NEW-REGRESSION-NAME
```

Names above are placeholders; CLI accepts lowercase alphanumeric/hyphens and refuses reuse. Existing artifacts must remain immutable. Clone alone lacks proprietary feed/full artifacts.

S10; quality unstable and ≥687 unproven. Full editorial review follows stable identity/mechanism/novelty rather than a desired count. Next work: broaden conservative atomic extraction and qualify event/session/catalyst identities → structured relation targets → drop-one test → new exclusive audited replay/sample/post-run regression. The owner boundary is settled; formal experimental question remains separately pending. Do not tune cap for quota. Luna/holdout remain paused.

Commit/push this coherent source/tests/decision/state checkpoint; verify remote equality. Exact commit is recorded in external closeout memory after creation.
