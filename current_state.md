---
schema_version: 1
lab: LabFlyBain
active_experiment: LAB-001-market-loom
state_id: S10
state: LAB_READY
status: d063_raw_event_graph_v4_handoff_to_codex_unfrozen
last_updated: 2026-10-03
repo: Dreamfinal/LabFlyBain
local_path: C:/Users/Topkisser/Documents/AI_Workspace/Projects/LabFlyBain
---

# สถานะปัจจุบัน

เจ้าของหยุดเส้นทาง matrix-runtime และให้ Codex รับช่วง Raw EventGraph V4 หลัง Rex replan. อ่าน [CODEX_HANDOFF_RAW_GRAPH_V4.md](experiments/LAB-001-market-loom/CODEX_HANDOFF_RAW_GRAPH_V4.md) และ [journal D-063](journal/2026-10-03-d063-raw-event-graph-replan.md) ก่อนเปลี่ยนงาน.

ยังคง S10 development บนข่าวเดิม 686 records. ไม่ใช่ยก 3, unseen benchmark หรือ holdout. Luna/native/API/holdout ยังพัก.

## เป้าหมาย

Code และ Fly แต่ละตัวต้องสร้างมุมข่าวที่เชื่อม 2 ถึง n เหตุการณ์จาก raw chronological news และผ่าน editorial review ≥687 usable nonduplicate angles. หนึ่งข่าวใช้ได้หลายมุมเมื่อ relation / affected party / decision / mechanism / writer question ต่างกันจริง.

news-matrix-v11 ยังคงเป็นหลักฐานฝึก/regression เท่านั้น ไม่ใช่ runtime semantic prior ของ active route.
## หลักฐานที่วัดแล้ว

- raw V4 r1 no-matrix: Code 3,355 / Fly 3,394 unique emitted angles; EventGraph 6,204 semantic candidates.
- r3 หลังลด lens inflation + semantic-key dedup: Code 3,008 / Fly 3,010; graph 217 events / 3,150 edges / 3,188 semantic candidates; multi-event 227/221.
- r3 อ้าง raw records 205/208. ตัวเลขเป็น generation evidence ไม่ใช่ editor-accepted count.
- 40-PASS matrix regression หลังรัน: Code recover headline-anchor sets 25/40, Fly 19/40; ทั้งคู่มีอย่างน้อยหนึ่ง anchor 39/40.
- r3 ยังมี hub concentration; raw headline บางชิ้นรองรับประมาณ 80+ emitted angles.

## โค้ดล่าสุดที่ยังไม่ freeze

เพิ่ม canonical one-lens-per-evidence/family, stable semantic-key dedup, max_angles_per_event=24 diversity budget, mark_resolved และ runner instrumentation/event-index/candidate-index. Targeted tests ผ่าน แต่ **ยังไม่มี full 686 replay ที่รับรองหลัง cap24 ล่าสุด**.

ไฟล์ V4 prototype ถูก checkpoint เข้า repo เพื่อให้ Codex review/รับต่อ. quality_probe_v4.py และ test_v4_engines.py มีอยู่ใน working tree ก่อน checkpoint และ provenance ต้องทวนก่อนใช้อ้างผล.

## งานถัดไปแบบบังคับ

1. ทำ AGENTS.md startup sequence และอ่าน D-063/handoff/journal นี้.
2. ตรวจ external artifacts/code-fly-expansion-v4 โดยเฉพาะชื่อ r4 ที่มีอยู่แล้ว; ห้าม overwrite/delete.
3. รัน targeted V4 tests ก่อน.
4. รัน fresh Code/Fly 40/686 ด้วยชื่อใหม่และ cap24; ยืนยัน no matrix runtime input.
5. ทำ deterministic quality sampling + editorial review และ regression กับ 40 PASS เดิมหลังรัน.
6. จูน generic event/edge/ranking/diversity rules เท่านั้น; ห้าม hardcode headline/record ID/expected answer.
7. นับ success เฉพาะ usable nonduplicate หลัง review. ถ้ายังไม่ถึง 687 ให้รายงานคอขวดตรง ๆ.
8. Luna/holdout ยังพักจน Code และ Fly ต่างผ่าน gate.

รายละเอียดทั้งหมดอยู่ใน [CODEX_HANDOFF_RAW_GRAPH_V4.md](experiments/LAB-001-market-loom/CODEX_HANDOFF_RAW_GRAPH_V4.md).