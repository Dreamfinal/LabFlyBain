# D-063 — Raw EventGraph V4 replan และ handoff ไป Codex

เจ้าของชี้ว่าผลจาก 686 ข่าวเหลือมุมหลักสิบผิดจากเป้าหมายธุรกิจ เพราะถ้าระบบเชื่อมความสัมพันธ์ได้ดี ข่าวชุดเดิมควรแตกเป็นมุม 2 ถึง n เหตุการณ์ได้มากกว่าข่าวดิบ เช่น A+B, A+C, A+B+C เมื่อคำถาม/ผลกระทบต่างกันจริง.

Rex ตรวจ code route เดิมพบว่า matrix-v11 ถูกใช้เป็น runtime semantic prior ที่มี lens, regex, writer_question, relationship_hypothesis และ affected parties เตรียมไว้แล้ว จึงมีเพดานใกล้จำนวน seed questions 40. เจ้าของยืนยันว่าโพยเดิมเกิดขึ้นเพื่อช่วยจูน ไม่ได้ตั้งใจให้เป็นคำตอบ runtime.

จึง replan ให้ matrix เป็น training/regression evidence เท่านั้น และตรวจเส้นทาง raw EventGraph V4 ที่มีอยู่ใน working tree โดยไม่ใช้ Luna, API หรือ holdout.

## ผลทดลองที่วัดแล้ว

- raw V4 r1: Code 3,355 และ Fly 3,394 unique emitted angles จาก 686 raw records; EventGraph 6,204 semantic candidates.
- หลังตัด automatic generic+specialty lens inflation และใช้ canonical lens ต่อ evidence/family: r2 ยังประมาณ 3,019/3,022.
- หลังปรับ semantic key ให้ same evidence + same family update discovery เดิม: r3 Code 3,008 / Fly 3,010.
- r3 EventGraph: 217 accepted events, 3,150 edges, 3,188 semantic candidates; Code multi-event 227, Fly 221.
- Code/Fly r3 อ้าง raw records 205/208. ตัวเลขเหล่านี้ยังไม่ใช่มุมผ่าน บก.

## สิ่งที่เรียนรู้จาก regression

ใช้ 40 PASS cards จาก matrix-v11 เป็น regression หลังการรัน ไม่ป้อนโพยเข้า runtime. Code r3 recover headline-anchor set ครบ 25/40, Fly 19/40; ทั้งคู่มีอย่างน้อยหนึ่ง anchor 39/40.

ตัวอย่าง positive pairs ที่ isolated edge test เชื่อมได้อยู่แล้ว: Disney distribution↔availability, ownership↔workforce, Alibaba product↔market, regulation↔partnership, workforce↔market, AT&T reliability↔financial, technology↔availability. ปัญหาจึงไม่ใช่ whitelist อย่างเดียว แต่รวม output scheduling/hub concentration.
## ปัญหาที่ยังไม่จบ

r3 กระจุกที่ Intel/Google/Boeing และ raw headline บางชิ้นถูก reuse ราว 80+ angles. Same evidence + same family duplicate ถูกลดเหลือ 0 แล้ว แต่ hub เดียวยังแย่ง output space จาก relation ที่ดีแต่คะแนนรองลงมา.

Rex จำลอง reuse cap พบว่า cap 8 เหลือ ~611 angles, cap 12 ~892, cap 16 ~1,153, cap 24 ~1,587 และ cap 32 ~1,962 สำหรับ Code r3 แบบ post-hoc. จึงเลือก 24 เป็น development starting point ไม่ใช่ frozen optimum.

ได้เพิ่ม max_angles_per_event=24 ให้ CodeAnglesV4/FlyAnglesV4, mark_resolved สำหรับ candidate ที่ suppress ด้วย diversity budget, และเพิ่ม runner instrumentation เพื่อเก็บ max reuse, budget suppression, event-index และ candidate-index.

Targeted tests ล่าสุดก่อนหยุด: tests/test_angle_engines_v4.py 2/2 และ tests/test_angle_graph_v4.py 21/21 ผ่าน. แต่ยัง **ไม่มี full 686 replay ที่รับรองหลัง cap24 ล่าสุด**.

ชื่อ trial code-raw-v4-rex-r4 ถูก runner ปฏิเสธเพราะโฟลเดอร์มีอยู่แล้ว. ห้าม overwrite; Codex ต้อง inspect existing r4 artifacts ก่อนเลือกชื่อใหม่.

## Working-tree provenance

ณ checkpoint ไฟล์ V4 ยังเป็น untracked working-tree files. Rex แก้ angle_graph_v4.py, code_angles_v4.py, fly_angles_v4.py, angle_probe_v4.py, test_angle_graph_v4.py และสร้าง test_angle_engines_v4.py. quality_probe_v4.py และ test_v4_engines.py มีอยู่ใน working tree และ Rex ไม่ได้เป็นผู้สร้างใน work block นี้; เก็บเข้า checkpoint เพื่อไม่ให้สูญหายและให้ Codex review provenance/behavior.

## Exact next action สำหรับ Codex

1. ทำ startup sequence จาก AGENTS.md และยืนยัน local main == origin/main หลัง pull/fetch.
2. อ่าน D-063, current_state.md และ CODEX_HANDOFF_RAW_GRAPH_V4.md.
3. ตรวจ V4 source/tests โดยเฉพาะ diversity cap24 และไฟล์ untracked ที่ถูก checkpoint.
4. inspect external artifacts/code-fly-expansion-v4/*r4* ก่อนตั้งชื่อ trial ใหม่.
5. รัน tests ก่อน แล้ว full fresh Code/Fly replay ด้วยชื่อใหม่ ห้าม overwrite.
6. ใช้ quality_probe_v4 และ matrix-v11 40 PASS เป็น regression/training evidence; ห้ามส่ง matrix เข้า runtime.
7. วัด generation, semantic duplicates, per-record reuse, entity concentration, pair/multi-event และ editorial quality แยกกัน.
8. จูน generic event/edge/ranking rules เท่านั้น ห้าม hardcode headline/record ID/company-specific answers เพื่อให้ผ่านชุดนี้.
9. เป้าจบ development คือแต่ละ Code/Fly ≥687 usable nonduplicate angles หลัง editorial review ทุก ID ที่จะนับ. candidate/emission count อย่างเดียวไม่ผ่าน.
10. Luna และ holdout ยังพักจน Code/Fly ผ่าน gate นี้.