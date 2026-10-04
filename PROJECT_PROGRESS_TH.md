# LabFlyBain — สถานะสำหรับผู้รับช่วงต่อหลัง D-070

> อัปเดต 4 ตุลาคม 2026. เอกสารนี้สรุป **active route ปัจจุบัน**.
> รายละเอียดประวัติ D-063–D-069 และ matrix route อยู่ใน Git history, DECISIONS
> และ journal เดิม ไม่ใช่ next action.

## ตอนนี้กำลังตอบคำถามอะไร

เรา **พักการเข็น Code/EventGraph สำหรับ angle generation ไว้ที่ D-069** ก่อน
เพราะแม้ Code จะพัฒนาเร็วขึ้น แต่ยังไม่ได้ตอบคำถามสำคัญว่า Fly มีความสามารถ
เฉพาะด้านอะไรที่ Code ทำได้ยากกว่า แพงกว่า เปราะกว่า หรือทำคนละแบบที่ช่วยกันได้.

D-070 เปิดสองสนาม:

1. **Fly Characterization** — Code vs Fly บน temporal/attention/state problems
   เช่น weak-signal accumulation, attention budget, noise robustness, unseen
   combinations, habituation/re-novelty, bounded memory และ complementarity.
2. **Dedup / Novelty** — ปัญหาธุรกิจจริงของห้องข่าว: scout/writer แยกกันทำงาน
   จึงมีโอกาสเขียนเรื่องเดียวกันซ้ำ. ต้องแยก SUPPRESS ออกจาก UPDATE/NEW_STORY
   โดยเฉพาะข่าวที่คล้ายเรื่องเดิมแต่มีข้อมูลใหม่จริง.

**Luna พักและไม่เป็นนักมวยใน D-070 ทั้งสองสนาม.**

## สิ่งที่หยุดไว้

- ไม่มี third AtomicFact scope บน main.
- ไม่ขยาย general extractor.
- ไม่ทำ mechanism/drop-one/full 686 angle replay.
- ไม่เข็น Code baseline ต่อหลังเห็นผล Fly ใน benchmark เดียวกัน.
- เป้า >=687 usable angles ยังไม่พิสูจน์และเป็นเป้าธุรกิจของ route เก่า
  ไม่ใช่ metric ของ D-070.

D-068 Workforce และ D-069 Product qualified bundles ยังเก็บ immutable เป็น
หลักฐานเดิม.

Supply-scope WIP ที่เริ่มต่อจาก D-069 ถูก preserve แยกบน branch
`archive/d069-supply-scope-wip-pre-d070`, commit `d65216c`, ไม่อยู่ใน active main.

## หลักแฟร์ของสนามใหม่

- Code/Fly รับ structured online sensory input ชุดเดียวกันและเวลาเดียวกัน.
- EventGraph ห้ามส่ง candidate relation ที่เตรียมคำตอบไว้ให้ contestant.
- ไม่มี future leakage/teacher answer/matrix question.
- ถ้าสนามใช้ attention หรือ memory budget ต้องให้เท่ากัน.
- Code baseline มี development/calibration cycle ที่ประกาศไว้แล้ว freeze.
- Fly encoder/circuit/config freeze ก่อน paired evaluation.
- เปลี่ยนกติกาสำคัญ = protocol/version ใหม่และต้องรันคู่ใหม่.
- วัด Cost, Time, Quality และความ complementarity แยกกัน.

## สนาม A — Fly Characterization

สมมติฐานที่ยัง **ไม่ได้พิสูจน์แบบ clean paired benchmark**:

- Fly สะสม weak signals ตามเวลาได้ดีกว่า/ต่างจาก Code;
- Fly เลือกสิ่งที่ควรสนใจภายใต้ budget จำกัดได้ดี;
- Fly ทน duplicate/noise/missing/out-of-order stream;
- Fly ตอบสนองต่อ unseen combinations โดยไม่เพิ่ม rule เฉพาะ combination;
- Fly habituate ของซ้ำแล้วกลับมาตื่นเมื่อมี novelty;
- Fly ใช้ bounded state/memory ได้คุ้ม;
- Fly มี unique-correct cases ที่ทำให้ Code+Fly ดีกว่า Code เดี่ยว;
- latency/throughput ของ Fly เทียบ Code ภายใต้งานเดียวกันเป็นอย่างไร.

สมมติฐานเดิมว่า Fly ช้ากว่า Code แต่เร็วกว่า Luna เก็บเป็น historical
expectation เท่านั้น; D-070 ไม่ rerun Luna.

อ่าน:
`experiments/LAB-001-fly-characterization/CHARACTERIZATION_PLAN_V1.md`

## สนาม B — Dedup / Novelty

Shared Layer 0 สามารถตัดของที่ชัดมาก เช่น byte/hash/URL duplicate ได้ก่อน.
การแข่งขันอยู่ใน gray zone:

- paraphrase/syndicated same event;
- same event + new number;
- same event + new catalyst;
- same event + new phase;
- same topic แต่คนละ event;
- related but new angle;
- unrelated.

Contestant output:

- SUPPRESS
- UPDATE
- NEW_STORY
- UNCERTAIN

ต้องวัด **False Suppress** แยกจาก duplicate leakage เพราะทิ้งข่าวใหม่กับปล่อย
ข่าวซ้ำเป็นความเสียหายคนละชนิด.

อ่าน:
`experiments/LAB-001-fly-characterization/DEDUP_NOVELTY_PLAN_V1.md`

## หลักฐานเดิมที่ยังสำคัญ

D-064 full angle replay เคยได้ emission จำนวนมากแต่ AI sample คุณภาพต่ำ;
D-068/D-069 พิสูจน์ว่าทำ narrow qualified scopes แบบ immutable/fail-closed ได้
สองชนิด แต่มี real positive witness น้อยและยังไม่พิสูจน์ relation quality หรือ
>=687 usable angles.

จึงไม่ตีความว่า Fly แพ้หรือ Code ชนะทั้งระบบจาก route เดิม; shared EventGraph
ทำ semantic/candidate work ไปมากก่อนถึง Code/Fly.

## Exact next action

ยังอยู่ **S10 — LAB_READY**. Session ใหม่ต้อง:

1. อ่าน AGENTS.md → current_state.md → ROADMAP.md → STATE_MACHINE.md →
   LAB_CHARTER.md → DECISIONS.md → D-070 journal.
2. Freeze `SensoryEventV1` + online contestant interface.
3. เลือก characterization protocol เล็กหนึ่งอันก่อน เช่น
   A5 habituation/re-novelty หรือ A2 fixed attention budget.
4. Freeze Dedup Layer-0 boundary + label/action taxonomy.
5. วาง dev vs locked evaluation split, budgets, Code Baseline V1 และ Fly rules.
6. Freeze metrics/numeric go-no-go ก่อนเปลี่ยน S10 → S20.
7. ยังไม่รัน Luna และยังไม่กลับไป third scope/angle mechanism.

อ่าน checkpoint หลัก:
`journal/2026-10-04-d070-characterization-dedup-replan.md`
