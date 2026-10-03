---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: d064_raw_v4_quality_diagnosed_internal_atomic_scaffold
last_updated: 2026-10-04
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# สถานะปัจจุบัน

Codex รับช่วงจาก cd662d7 ทำ mandatory startup, fetch และยืนยัน clean main == origin/main ก่อนแก้. Active route คือ **Raw EventGraph V4**, S10 development บนข่าวเดิม 686 records. อ่าน [journal D-064](journal/2026-10-04-d064-raw-v4-quality-checkpoint.md) และ [ข้อเสนอ AtomicFact](experiments/LAB-001-market-loom/ATOMIC_FACT_PROPOSAL_V4.md) ต่อจาก D-063/handoff เดิม.

news-matrix-v11 เป็นครูฝึก/regression หลัง replay เท่านั้น ห้ามส่ง question/regex/lens/hypothesis/expected answer เข้า runtime. Luna/native/API/holdout ยังพัก; ไม่ใช่ยก 3 หรือ unseen benchmark.

## เป้าหมายและหน่วยนับ

ตอบว่าหลังตัดซ้ำและขยะ พบ **ความสัมพันธ์ต่างกันจริงกี่เรื่อง และแต่ละเรื่องแตกเป็นมุมที่มีเหตุผลกี่มุม**. เป้าต่อ Code/Fly ยัง ≥687 usable nonduplicate angles หลัง review ทุก ID ที่นับ. ห้ามเติม quota ด้วย combinations/wording หรือเรียก generation count ว่า usable.

แยก raw news → accepted events → relation candidates → emitted angles → semantic unique angles → editor PASS. Accepted events เป็นของ extractor ไม่ใช่ editorial gold; semantic unique/usable ทั้งชุดยัง **ไม่ทราบ**.

Code/Fly ใช้ EventGraphV4 ร่วมเป็น development scaffold และต่างที่ ranking/attention. **ห้ามอ้าง independent semantic discovery หรือผู้ชนะ.** ก่อนแข่งจริง owner ต้องเลือก attention-vs-ranking หรือ independent discovery; ยังไม่ได้เลือกและไม่มีการเปลี่ยนกติกาแข่ง.

## Checkpoint ที่วัดแล้ว

- ตรวจ preserved V4 artifacts 1,762 files รวม r1..r4 และพบถึง r8/current1/channel1; graph snapshot ทุก raw trial เดิมต่างจาก cd662d7. ไม่ overwrite/delete; hash audit หลังงานตรงครบ.
- Fresh baseline *-raw-v4-codex-d064-baseline1: 40/686 ทั้งคู่, 220 events / 2,608 edges / 3,115 candidates; emitted IDs 1,692/1,692, max record reuse 24.
- จูน generic guard เรื่อง actor-only product/content bridge, comparison/conditional tutorial และ numeric/passive ownership parsing. ไม่เพิ่ม generator, ไม่ปรับ cap24, ไม่ copy matrix answers.
- ล่าสุด code-raw-v4-codex-d064-atomic4 / fly-raw-v4-codex-d064-atomic4: 40/686, 218 legacy title-events / 2,333 edges / 2,807 candidates; emitted IDs **1,554/1,555**, pair 1,323/1,323, multi-event 231/232; อ้าง 210 raw IDs/ตัว; max reuse 24. ไม่ใช่ usable count.
- AtomicFact foundation เก็บ literal spans, bound predicate/metric, version/catalyst annotations เป็น diagnostic ภายใน: **24 fact versions / 18 diagnostic clusters จาก 24 records**. Coverage แคบและยังไม่เปลี่ยน candidate machinery; cluster ตาม availability-day เป็น proxy ไม่ใช่ verified market session. ยังไม่แก้ semantic discovery ด้วยชั้นนี้.
- Runtime-read audits ของ fresh replay ไม่พบ/ไม่อนุญาต matrix reads. ตรวจ 240 round commits ของ baseline/quality และ 80 ของ atomic4 พร้อม source snapshots, two-record/two-headline guard และ preserved artifact hashes. atomic2/atomic3 เก็บไว้ก่อนแก้ review findings.
- Baseline sample 100 actual representatives/player: root AI opinion 11 PASS / 15 DUPLICATE / 74 REJECT แต่ละตัว. Latest sample 40 signatures มี Code 39/Fly 40 actual cards: **4 PASS / 2 DUPLICATE / 33 REJECT** และ **4/2/34**. Samples ต่างกัน/stratified; ห้าม extrapolate หรืออ้าง quality improvement/full PASS.
- Latest post-run 40-PASS regression: same-card headline-anchor sets Code 24/40, Fly 18/40; anchor recovery ไม่ใช่ relation/question PASS. Baseline 26/19. Miss categories แยกใน artifacts; ไม่ถือทุก miss เป็น bug.
- Targeted tests ล่าสุด 53/53 ผ่าน; ไม่อ้าง full repository suite. quality_probe_v4 เก็บการ์ดจริงแต่ละ player แล้ว. atomic4 ใช้ root opinion เดิมหลังตรวจ actual card objects ทุก field เท่ากับ quality2; ไม่อ้าง fresh/blind editorial review.

รายละเอียด/commands/source hashes/เวลา/ตัวอย่าง/ข้อจำกัดอยู่ journal และ external artifacts. Full editorial review ยังไม่ทำเพราะ sample แสดงว่า quality ยังไม่นิ่ง; **687 ยังไม่พิสูจน์**.

## คอขวดและ exact next action

Market recaps ยังแตกเป็น title-events หลายตัว, polarity ไม่ bind subject/metric, actor-role compatibility ยังไม่สร้าง mechanism/verification target ที่เฉพาะ และ triplet เพิ่ม recap/context. Cap24 คุม raw record แต่ไม่คุม event-cluster/entity hub: latest Intel 558, Google 552, Boeing 361/362 card occurrences (ทับกันได้).

เจ้าของส่งคำแนะนำ GPT และ **อนุมัติ AtomicFact เป็นโครงสร้างภายในโดยคงอย่างน้อย 2 raw records / 2 พาดหัวต่างกันต่อมุม**. หลาย facts จากพาดหัวเดียวห้ามแทนเงื่อนไขสองข่าว. Single-headline angle เก็บ diagnostic/ข้อเสนอเท่านั้นจนออก decision ใหม่. ไม่เปลี่ยน contract/schema/validator. แผน staged อยู่ ATOMIC_FACT_PROPOSAL_V4.md.

1. ขยาย conservative atomic extraction/subject-period-instrument binding และ event identity ด้วย synthetic counterexamples; แยก session/unknown และ catalyst facts ให้ชัดก่อนใช้ cluster ใน semantic discovery. Foundation ปัจจุบันเป็น diagnostic เท่านั้น.
2. พัฒนา structured mechanism/verification target → drop-one novelty ตาม proposal ภายใต้ two-news gate; ไม่ขยาย combinations และไม่จูน cap จากจำนวน.
3. Fresh audited 40/686 cap24 ชื่อใหม่, sample actual cards, ตรวจ false positives/duplicates/hubs แล้ว post-run regression; แยก intentional miss/bug/unresolved ด้วยเหตุผล.
4. เมื่อคุณภาพเริ่มนิ่ง จึง review ทุก ID ที่จะนับ พร้อม semantic duplicate references ภายในแต่ละ player และสรุป distinct relationships → angles/relationship → PASS. ห้ามใช้ signature representatives/evidence-set count แทน.
5. Luna/holdout คงพักจนผ่าน gate. Formal experimental question ต้องขอ owner ก่อนเปลี่ยนความหมายของ contestant.
