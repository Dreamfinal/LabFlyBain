# D-193 — LAB-002 project preservation snapshot before local cleanup

Date: 2026-10-16 (Asia/Bangkok)
Repository: Dreamfinal/LabFlyBain
Snapshot base HEAD: `d990c9c2525d7ab25636beff6ed3a7f27c7c4614`
Purpose: durable recovery point before the owner deletes local experimental outputs.

## 1. Canonical current state

- Active experiment: **LAB-002 Social News Radar**
- State: **S10 / LAB_READY**
- Active protocol: **LAB002_SYNTHETIC_ATTENTION_PROTOCOL_V3_DRAFT**
- Protocol status: **UNFROZEN**
- Current checkpoint/status: **D192 / d192_v3_s10_dual_path_redesign_open**
- Historical Protocol V2 result: **INCONCLUSIVE**, preserved immutable
- S90 decision: **REDESIGN_AS_NEW_PROTOCOL**
- No V3 implementation or benchmark has started.

The V3 bounded hypothesis is a dual-path Fly-inspired radar:
1. conservative low-ROUTE Fly-inspired primary path;
2. small causal fast emergency/transient path for positive surprise relative to an internal baseline;
3. fixed pre-locked arbitration;
4. same common ROUTE quota;
5. predeclared cooldown/refractory behavior;
6. fresh V3 DEV and locked material.

Hard anti-overfit boundary:
- V2 locked A/B may motivate V3 but may not tune it;
- do not hardcode the literal V2 F4 evaluator predicate;
- freeze equations/grid/arbitration/gates before new locked access.

Canonical redesign document:
`experiments/LAB-002-social-news-radar/S10_V3_REDIRECTION_D192.md`

## 2. Best frozen Code from DEVELOPMENT

This is the **best Code winner**, not the locked matched comparator.

- Winner: **Code config 17**
- Tuple:
  - alpha = 250
  - kappa = 64
  - lambda_milli = 750
  - repeat_weight = 16
  - theta = 2048
- DEVELOPMENT objective: `390179/458752 = 0.8505227225167411`
- Macro recall: `6/7 = 0.8571428571428571`
- Route fraction: `1417/114688 = 0.012355259486607142`
- On-time delivered targets: `96/112`
- Family recall:
  - F1 16/16
  - F2 0/16
  - F3 16/16
  - F4 16/16
  - F5 16/16
  - F6 16/16
  - F7 16/16
- Frozen Code Pareto frontier: **[9, 10, 17]**
- Config 19 ties config 17 on the exact objective; lower-index rule selects 17.

Exact implementation/source:
- `src/lab002_code_s40.py`
- Git blob SHA-1 at this snapshot: `6bd0e73a5a11bb99c277b94573ea83efc478421c`
- D150 implementation commit: `2571b31b7410a30cce10964929d7d9b663933f99`
- D150 execution commit: `a285a5c168baa3839dd7e72b233e18c89c495e0d`

Frozen result/report:
- `experiments/LAB-002-social-news-radar/manifests/d150-s40-code-baseline/code32-dev-result.json`
- `experiments/LAB-002-social-news-radar/S40_CODE_BASELINE_D150.md`
- D150 report Git blob SHA-1: `6600e05a6a52bdd0ff9ee932384aefaa9a6f6706`

## 3. Best frozen Fly from DEVELOPMENT

This is the **best Fly winner**, not Fly1 used in the locked matched comparison.

- Winner: **Fly config 18**
- Tuple:
  - eta = 250
  - decay_milli = 875
  - beta = 750
  - novelty_weight = 2
  - theta = 1200
- DEVELOPMENT objective: `2029851/2293760 = 0.8849448067801339`
- Macro recall: `25/28 = 0.8928571428571429`
- Route fraction: `2551/114688 = 0.022242954799107144`
- On-time delivered targets: `100/112`
- Family recall:
  - F1 16/16
  - F2 10/16
  - F3 11/16
  - F4 15/16
  - F5 16/16
  - F6 16/16
  - F7 16/16
- Config 26 has the same exact objective and aggregate action digest; lower-index rule selects 18.

Exact implementation/source:
- `src/lab002_fly_s50.py`
- Git blob SHA-1 at this snapshot: `a589fe19c6afbf9e5c04457379acb755cdb822fb`
- D155 implementation commit: `4d3c217`
- D155 execution commit: `f4289a69dd42d8b7191712e99261d6f516d6088f`

Frozen result/report:
- `experiments/LAB-002-social-news-radar/manifests/d155-s50-fly-baseline/fly32-dev-result.json`
- `experiments/LAB-002-social-news-radar/S50_FLY_BASELINE_D155.md`
- D155 report Git blob SHA-1: `227951a1946f67923c6c617cfa3b83329a3f4b84`

## 4. Important distinction: winner vs locked comparator

Protocol V2 did **not** compare Code17 versus Fly18.

The frozen fair DEV comparator for condition A was:
- **Code9**
  - alpha=125
  - kappa=128
  - lambda_milli=750
  - repeat_weight=16
  - theta=2048
- **Fly1**
  - eta=125
  - decay_milli=875
  - beta=750
  - novelty_weight=1
  - theta=2400

DEV matched-A evidence:
- Fly1 minus Code9 macro recall = `-1/7`
- route-fraction gap = `41/14336`
- condition A = **MATCHED**
- condition B = **NOT_MATCHED**

Reason: comparator selection was frozen by the fair DEVELOPMENT envelope. Substituting Code17/Fly18 after seeing locked results would violate the protocol.

## 5. Protocol V2 locked result preserved in Git

Accepted D189/D186 result:
- Pooled Code9 recall: `113/224 = 50.4464285714%`
- Pooled Fly1 recall: `81/224 = 36.1607142857%`
- Fly1 minus Code9 recall: `-1/7 = -14.2857142857 pp`
- Fixed 10,000-draw 95% bootstrap CI: **[-1/7, -1/7]**
- Pooled Code route: `39/7168`
- Pooled Fly route: `309/114688`
- Fly route reduction relative to Code: `105/208 = 50.4807692308%`
- F4: Code 32/32, Fly 0/32
- Other pooled family recall differences: 0
- Condition A: FAIL
- Condition B: NOT_MATCHED
- CODE_DOMINATES: false
- Continuation disposition: **INCONCLUSIVE**
- CPU comparison: **UNQUALIFIED**; no speed claim.

Canonical analysis:
- `experiments/LAB-002-social-news-radar/manifests/d186-s80-v2-analysis/analysis.json`
- SHA-256: `050c9dabd5e0d57dbc8c19f9bd4a64b2e7d3491c1b284e106c59bc5aef75079c`

Independent acceptance:
- `experiments/LAB-002-social-news-radar/manifests/d189-independent-s80-correction-review/checkpoint.json`
- verdict: `ACCEPT_S80_EXIT_EVIDENCE_OWNER_S90_TRANSITION_PENDING`

## 6. V2 public regeneration authority already in Git

The V2 secrets were intentionally revealed post-seal in D183, so the locked generated tapes/truth can be regenerated exactly.

Reveal:
`experiments/LAB-002-social-news-radar/manifests/d183-v2-secret-reveal/reveal.json`

Batch A:
- batch id: `LAB002-V2-LOCKED-A`
- seed: `d2489973d9d74d88257280fbd1ef7bfeb841fb865210e35eee3f78a8f498754c`
- salt: `fbe424669fcd531e8a5d734aabb358a5d5c274c3d6856bd22b87ff1537b72de2`
- PRNG master: `0x726B9702EBD0757F`
- visible SHA-256: `d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830`
- truth SHA-256: `e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712`

Batch B:
- batch id: `LAB002-V2-LOCKED-B`
- seed: `3bc340ccd0a4974dae9b8dc4a940051ed37a16d7ef2e3759d7aaffc6e194a9f3`
- salt: `28dc8c9427d64620d2c7d6cbff9241378e529a4ac75c0455ea9215a3056a43e6`
- PRNG master: `0x0A46084F38BA9BCE`
- visible SHA-256: `3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d`
- truth SHA-256: `688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff`

Historical V1 secrets remain intentionally unrevealed and must not be reconstructed or published.

## 7. Local cleanup safety — critical

Known evaluator directory:
`C:\Users\Topkisser\AppData\Local\LabFlyBainEvaluator`

### Regenerable local V2 generation material

The D180 V2 contestant observations and evaluator truth are not required to survive locally because their public D183 seed/salt reveal plus frozen generator can regenerate them and their exact hashes are pinned in Git.

Known original local material:
- `LAB002-V2-D180\A\contestant\observations.jsonl`
  - bytes 24,371,176
  - SHA-256 `d0a852b5a8df14f3977e0716253b3c61817a06d4c64ea823ef430b62c798b830`
- `LAB002-V2-D180\A\evaluator\truth-sidecar.jsonl`
  - bytes 903,552
  - SHA-256 `e98964ef9b3bee40b3c4fec099dcbe63b8e0edb46324c71b0b7f79287d34f712`
- `LAB002-V2-D180\B\contestant\observations.jsonl`
  - bytes 24,370,026
  - SHA-256 `3d6c6c82c715d071b5fa1086ee3810d250fb61655e8cd36fa1f2e5b4b0a45c9d`
- `LAB002-V2-D180\B\evaluator\truth-sidecar.jsonl`
  - bytes 903,752
  - SHA-256 `688db426c3fc99b9f2798f683365b6c53858ec5d8d9da89c475e23d6853c3dff`

### Local-only exact D181 raw execution traces — NOT YET COPIED INTO GIT

These were deliberately kept evaluator-only outside Git during the experiment:
- `LAB002-V2-D181\A-actions-resources.json`
  - bytes 1,266,519
  - SHA-256 `e1c0f73e91599d4779d744698a0451b881122c4f3434d92fe22da925ab76b21b`
- `LAB002-V2-D181\B-actions-resources.json`
  - bytes 1,266,735
  - SHA-256 `a60c70a22e3286f1269a0521f610969d4613b4f0df05e2964b485f19dfaff94f`

Their seals, hashes, summaries and accepted analysis are in Git, but the exact raw files include the one-pass action/resource traces and host measurements. They cannot be recreated byte-for-byte merely from the public seed reveal because resource/timing fields came from the original execution.

**Therefore: if byte-for-byte preservation of the original D181 raw execution trace matters, do not delete those two files until they have been copied to durable storage.**

At D193 creation time, Rex Desktop Bridge local access was unavailable (429), so this snapshot records their exact known path/size/hash but does not falsely claim their bytes were uploaded.

## 8. What is safe in Git already

Durably tracked:
- best Code implementation and D150 complete result;
- best Fly implementation and D155 complete result;
- Code/Fly comparator selection;
- S60 readiness evidence;
- V2 protocol/recovery history;
- public V2 seeds/salts and regeneration verification;
- V2 generation/run seals and hashes;
- D186 full S80 analysis;
- D189 independent acceptance;
- S90 REDESIGN_AS_NEW_PROTOCOL decision;
- D192 V3 redesign brief;
- canonical current state and lifecycle logs.

## 9. Resume instructions after local cleanup

Start from:
1. `current_state.md`
2. this D193 preservation snapshot
3. `experiments/LAB-002-social-news-radar/S10_V3_REDIRECTION_D192.md`
4. D150 Code baseline and D155 Fly baseline reports/results
5. D186/D189 V2 analysis only as immutable historical evidence

Never confuse:
- Code17/Fly18 = best DEVELOPMENT winners;
- Code9/Fly1 = frozen V2 matched-A pair;
- V2 locked result = immutable INCONCLUSIVE;
- V3 = new, unfrozen design and must use fresh DEV/locked data.

## 10. Next scientific work

Refine Protocol V3 S10 only:
- exact emergency/transient equation and state;
- small predeclared search grid;
- fresh sudden-change and false-alarm generator variation;
- fixed arbitration and common quota;
- fair strong Code comparator;
- workload/recall/false-alert/resource gates;
- independent review before any S20 implementation.

No local historical experiment directory is authoritative over the committed repository snapshot.
