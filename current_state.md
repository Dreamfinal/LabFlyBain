---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-fly-characterization
state_id: S10
state: LAB_READY
status: d070_characterization_and_dedup_replan_code_angle_route_paused
last_updated: 2026-10-04
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# สถานะปัจจุบัน

D-070 เปลี่ยน active route จากการขยาย Raw EventGraph/AtomicFact สำหรับหา angle
ไปเป็น **Fly Characterization + Dedup/Novelty** เพื่อกลับมาตอบคำถามหลักว่า
Fly มี operating regime ไหนที่ดีกว่า/ทนกว่า/เสริม Code ได้จริงหรือไม่.

อ่านตามลำดับ:

1. [D-070 journal](journal/2026-10-04-d070-characterization-dedup-replan.md)
2. [Characterization Plan v1](experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md)
3. [Dedup / Novelty Plan v1](experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md)
4. [ROADMAP.md](ROADMAP.md) และ [LAB_CHARTER.md](LAB_CHARTER.md)

D-063–D-069 angle-generation route เป็น **paused historical work**. D-068
WORKFORCE_DIRECT_REDUCTION_V1 และ D-069 PRODUCT_CHANGE_DIRECT_RELEASE_V1
ยังเป็น immutable qualified bundles/history แต่ไม่ใช่ active next action.

## สิ่งที่หยุดไว้โดย D-070

- หยุด third AtomicFact scope / Supply scope บน main.
- หยุด general extractor expansion.
- หยุด mechanism layer, structural drop-one และ 686 angle full replay.
- หยุดการเข็น Code/EventGraph angle pipeline ต่อระหว่าง characterization.
- Luna ไม่เป็น contestant ในทั้งสองสนามและยังพัก.
- >=687 usable angles ยังเป็น business target ที่ **ไม่พิสูจน์** ของ route เดิม
  แต่ไม่ใช่ metric ของ D-070.

Supply-scope WIP ที่พบระหว่าง replan ไม่ได้ลบ:
preserve อยู่ branch `archive/d069-supply-scope-wip-pre-d070`,
commit `d65216c`. ห้าม resume โดยปริยาย.

## สนาม A — Fly Characterization

เป้าหมายคือหา operating regime ที่ Fly มี measurable advantage หรือ
complementary value เหนือ bounded deterministic Code โดยไม่สร้างสนามเพื่อบังคับ
ให้ Fly ชนะ.

Hypotheses ที่ยังต้องพิสูจน์แบบ paired protocol:

- weak-signal temporal accumulation;
- fixed attention-budget selection;
- robustness ต่อ duplicate/noise/missing/out-of-order stimuli;
- unseen combinations โดยไม่เพิ่ม combination-specific rule;
- habituation แล้วกลับมาตื่นเมื่อมี material novelty;
- bounded-memory / long-stream behavior;
- Code/Fly complementarity;
- latency/throughput ภายใต้งานเดียวกัน.

Common input ต้องเป็น structured online sensory stream เดียวกัน. ห้ามส่ง
EventGraph-generated candidate relations ให้ contestant.

## สนาม B — Dedup / Novelty

Business question:

> ข่าวใหม่คล้ายของเดิมจนควร SUPPRESS หรือมีข้อมูลใหม่พอเป็น UPDATE/NEW_STORY?

Shared exact Layer-0 อาจตัด hash/URL/byte-identical duplicates ก่อน. การแข่งจริง
อยู่ gray zone เช่น paraphrase same event, same-event new number/catalyst/phase,
same-topic different event และ related-but-new-angle.

Outputs:
- SUPPRESS
- UPDATE
- NEW_STORY
- UNCERTAIN

ต้องวัด False Suppress แยกจาก duplicate leakage เพราะการฆ่าข่าวใหม่กับการปล่อย
ข่าวซ้ำเป็นความเสียหายคนละชนิด.

## Competitors / fairness

D-070 ใช้ **Code vs Fly**; deterministic Code+Fly policy ใช้วัด complementarity ได้.
ไม่มี Luna.

แต่ละสนามสร้าง bounded strong Code baseline ได้หนึ่ง development/calibration cycle
แล้ว freeze ก่อน paired evaluation. ห้ามปรับ Code ต่อหลังเห็นว่า Fly ทำอะไรได้ดี/
พลาดอะไร. Code รุ่นที่แข็งกว่าในภายหลังต้องเป็น baseline version ใหม่และ rerun คู่.

ทั้งคู่ต้อง:
- รับข้อมูลที่อนุญาตเท่ากันและเรียงเวลาเดียวกัน;
- ไม่มี future leakage;
- ใช้ budget เดียวกันเมื่อสนามกำหนด attention/memory budget;
- freeze thresholds/config ก่อน locked evaluation;
- ไม่ tune จาก evaluation failures.

## Evidence ณ D-070

D-070 เป็น replan/protocol checkpoint; **ยังไม่มี benchmark ใหม่**.

ยังไม่พิสูจน์อย่างเป็นทางการว่า:
- Fly ช้ากว่า Code;
- Fly เร็วกว่า Luna;
- Fly เก่งกว่า Code ใน weak-signal/attention/noise/habituation/memory;
- Fly ช่วย dedup/update ได้ดีกว่า Code;
- Code+Fly ดีกว่า Code เดี่ยว;
- >=687 usable angles.

Historical runs เป็นเพียงแรงจูงใจ/หลักฐานเก่า ไม่ยกระดับเป็น claim ใหม่.

## Exact next action

อยู่ S10 ต่อและ **อย่าเริ่ม implementation ก่อน freeze protocol แรก**.

1. นิยาม `SensoryEventV1` และ online contestant interface ที่ทั้ง Code/Fly ใช้ร่วมกัน.
2. Freeze characterization protocol เล็กหนึ่งสนามก่อน — แนะนำ
   **A5 habituation/re-novelty** หรือ **A2 fixed attention budget**.
3. Freeze Dedup Layer-0 boundary + label taxonomy + action mapping.
4. สร้าง dev vs locked evaluation plan และกำหนด attention/memory/time budgets.
5. นิยาม bounded Code Baseline V1 และ Fly config/encoder rules โดยห้าม moving target.
6. Freeze metrics และ numeric go/no-go ก่อนเปลี่ยน S10 -> S20.
7. เมื่อ protocol พร้อมแล้วค่อย implement harness; ยังไม่เรียก Luna.

ถ้าต้องเปลี่ยน goal/contestant meaning/กลับไป angle route ให้ถาม owner ก่อน.
