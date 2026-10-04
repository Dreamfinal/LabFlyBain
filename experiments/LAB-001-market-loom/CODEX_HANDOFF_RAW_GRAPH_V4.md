# Codex Handoff — Raw EventGraph V4 development

> **D-070 status: PAUSED / HISTORICAL.** This file documents the old angle route.
> Do not resume it as the active handoff. Read current_state.md and the D-070
> characterization/dedup plans first.


คุณกำลังรับช่วง LabFlyBain หลังเจ้าของหยุด Rex session เพราะ local workflow timeout บ่อย. อย่า reconstruct จาก chat; ใช้ repository เป็น source of truth และเริ่มจาก AGENTS.md.

## Owner goal

จาก development raw news 686 records ให้ Code และ Fly แต่ละตัวสร้างมุมข่าวที่เชื่อม 2 ถึง n เหตุการณ์ได้มากกว่าข่าวดิบ โดยมุมต้องต่างกันจริงที่ relation / affected party / decision / mechanism / writer question. ตัวอย่าง A+B, A+C, A+B+C นับแยกได้เมื่อเพิ่มเหตุการณ์แล้วสาระของคำถามเปลี่ยนจริง.

เป้าปัจจุบันต่อระบบคือ ≥687 usable nonduplicate angles หลัง editorial review. ห้ามใช้ candidate IDs, emissions, all-pairs combinations หรือ paraphrases เติม quota.

## Active replan

- news-matrix-v11 ไม่ใช่ runtime input อีกต่อไป. ใช้เป็น training/regression evidence เท่านั้น.
- Active prototype: raw chronological news → EventGraphV4 → pair/multi-event candidates → Code ranker หรือ Fly attention → WATCH/SIGNAL.
- Luna และ holdout ยังพัก. งานนี้เป็น S10 development.

## Measured evidence before handoff

- r1 no-matrix: Code 3,355 / Fly 3,394 unique emitted angles; EventGraph 6,204 semantic candidates.
- r3 after lens + semantic dedup: Code 3,008 / Fly 3,010; graph 217 events, 3,150 edges, 3,188 candidates; multi-event 227/221.
- r3 is generation evidence only. ไม่มี full editorial acceptance claim.
- matrix-v11 40-PASS regression by headline anchors: Code recovered 25/40 exact sets, Fly 19/40; both used at least one anchor 39/40.
- same evidence + same lens family duplicates were reduced to zero in r3, but hub concentration remained; some raw records supported ~80+ emitted angles.
## Unfinished code at checkpoint

Rex then added a development diversity budget max_angles_per_event=24 to CodeAnglesV4 and FlyAnglesV4, plus graph.mark_resolved() and runner instrumentation for event/candidate indexes and reuse counters. Targeted tests pass, but a full 686 replay after this latest cap is **not yet qualified**.

Do not claim cap24 is optimal. Post-hoc Code r3 simulation retained roughly 1,587 cards at cap24, versus 611 at cap8, 892 at cap12, 1,153 at cap16, 1,962 at cap32. This is only a starting point for development.

Important: runner rejected code-raw-v4-rex-r4 because that external trial directory already exists. Do not delete or overwrite it. Inspect existing artifacts first and choose a fresh trial name if needed.

## Files to inspect

- src/labflybain/angle_graph_v4.py
- src/labflybain/code_angles_v4.py
- src/labflybain/fly_angles_v4.py
- experiments/LAB-001-market-loom/angle_probe_v4.py
- experiments/LAB-001-market-loom/quality_probe_v4.py
- tests/test_angle_graph_v4.py
- tests/test_angle_engines_v4.py
- tests/test_v4_engines.py
- journal/2026-10-03-d063-raw-event-graph-replan.md

quality_probe_v4.py and test_v4_engines.py were already present in the local working tree when Rex checkpointed this work and were not authored by Rex in this work block. Review them before relying on them.

## Mandatory continuation order

1. Startup/fetch/status; verify source-of-truth files and D-063.
2. Inspect all external artifacts named code/fly-raw-v4-rex-r1..r4 before new execution.
3. Run V4 targeted tests. Add regression coverage for any bug you fix.
4. Full fresh 40/686 Code replay and Fly replay with cap24 using non-colliding trial names. Preserve source hashes and old artifacts.
5. Confirm no matrix file is read/loaded by runtime.
6. Generate deterministic quality sample using quality_probe_v4; inspect evidence pairs/triplets, relation specificity, affected parties and writer questions.
7. Re-run matrix-v11 40-PASS regression only as post-run training/regression evidence. Do not pass matrix questions/patterns to athlete runtime.
8. Tune generic extraction/edge/ranking/diversity rules based on failure categories. Avoid feed-specific headline/record-ID rules.
9. Do not call ≥687 success until every counted ID has editorial verdict and duplicates are removed.
10. Only after Code and Fly each satisfy that gate should a new Luna plan be prepared.

## Scientific boundary

This remains development on a known 686-record corpus. It is not unseen/holdout evidence, not round 3, and not a final Code-vs-Fly verdict. Report measured facts separately from interpretation.