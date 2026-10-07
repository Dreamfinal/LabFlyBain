# D-101 — Rex ตรวจ D100 อย่างอิสระ

วันที่ 7 ตุลาคม 2026 เวลาอ้างอิง Asia/Bangkok ผู้ตรวจ: Rex ใน Codex, Direct Agent

**รับ D100 เป็นหลักฐานการพัฒนา S10 ที่สร้างซ้ำได้ และยืนยันว่ารอบรับข้อมูลไม่หลุดตามเงื่อนไขที่ประกาศ แต่ยังไม่อนุมัติ freeze หรือ S20** คุณภาพการรวมเรื่องต่ำกว่าเกณฑ์ และกลุ่มข่าวหลักยังว่าง LAB-002 คง S10 / LAB_READY / UNFROZEN; A5 คง S99

ตรวจ commit `c2918800121bb2c92dce222f4521f77f54209ffa` เทียบประวัติ D099 ที่ `aebff9d0b49bdc470523ec79802978bdba628e75` จาก retained bytes โดยตรง ไม่รับรองจากคำบอกของ root ไม่จูนกฎ ไม่เปลี่ยน labels และไม่เก็บข่าวช่วงใหม่

## ข้อค้นพบตามผลกระทบ

### 1. ข่าวหลักยังเป็น 0 จึงยังไม่มีฐานวัดคุณภาพข่าวหรือความพร้อมใช้งาน

Primary ที่ตรึงไว้คือ author-DID ของ Microsoft และ Netflix ภายใต้กฎภาษา/เหตุการณ์เดิม ตรวจ raw ทั้ง 101,583 events แล้วไม่พบ event ที่ author เป็น 2 DID นี้เลย จึงไม่ได้หายเพราะตัวกรองภาษา กฎอย่างน้อย 2 บัญชี หรือ clustering

ในช่วงให้คะแนน 1,080 วินาที มี declared-English cards 28,757 แต่ primary cards และ unique primary ROUTE stories เป็น 0 ทั้งคู่ ผล primary pair precision, scoped coverage และ fragmentation เป็น null ถูกต้อง ไม่ใช่ 100% หรือ 0% ที่แสดงว่าระบบดี ไม่มี denominator ให้วัดหรือเวลา first local ROUTE ให้ตรวจ

Residual มี 41 third-party issuer-domain cards และ 28,716 other-English cards ตัวอย่าง 12+12 ให้ 2 ROUTE ใน other-English ซึ่งยังเป็น residual ไม่ใช้เติม primary หรือรับรองอย่างน้อย 30 เรื่อง WASTE frame เป็น 0 ไม่ใช่หลักฐานว่า downstream LLM workload เป็นศูนย์

**ผล:** useful issuer supply, ภาระตรวจ reference จริง, ความครอบคลุม/แตกกระจายของเรื่อง และความเป็นไปได้ที่จะได้อย่างน้อย 30 unique primary ROUTE ยังไม่ established ต้องวางแผน reference supply/duration แบบประกาศล่วงหน้าก่อนทดลองต่อ ไม่เลือกรอบจากข่าวหรือคะแนนหลังเห็นผล

### 2. คุณภาพการรวมเรื่องไม่ผ่าน 0.90 และกฎ URL ยังรวมคนละเหตุการณ์ได้

คำนวณใหม่จาก saved labels/hidden sampling frame เดิม:

| Stratum | Pair population | Sample | SAME / DIFFERENT / UNCERTAIN | Conservative point estimate |
|---|---:|---:|---:|---:|
| exact | 3,039 | 32 | 32 / 0 / 0 | 1.00000 |
| other | 3,876 | 32 | 29 / 3 / 0 | 0.90625 |
| url | 1,024 | 32 | 4 / 22 / 6 | 0.12500 |

รวมแบบถ่วง population ได้ **0.8413685602720745**; แม้ให้ทุก UNCERTAIN เป็น SAME ก็ได้เพียง **0.8655529663685603** ต่ำกว่า 0.90 ทั้งคู่ เป็น point estimates ของ global scored-create pair sample ไม่ใช่ primary precision, all-stream recall หรือขอบความเชื่อมั่นของผลรวม

ตรวจข้อความ/URL ต้นทางของ URL-stratum ที่ไม่ใช่ SAME ทั้ง 28 คู่ และไล่ code `clustering.py:253` และเส้นทาง index/merge พบตัวอย่างที่ตรวจยืนยันได้: แบบฟอร์มรายงานแผ่นดินไหวร่วมกัน 2 คู่ และ URL สถานีวิทยุร่วมกัน 2 คู่ยังถูก `is_specific_url` ถือเป็น anchor แม้เนื้อหาบอกคนละแผ่นดินไหวหรือคนละรายการเพลง เหตุการณ์เฉพาะจึงปะปนใน cluster เดียวกันได้ กฎเชิงรูปทรง URL เดิมยังครอบคลุม recurring surfaces ไม่ครบ

**ผล:** แก้ได้เฉพาะ development block ใหม่ที่ประกาศก่อน labels และตรวจร่วมกับ reference-story quality ไม่แก้คำตอบ D100 หรือวนปรับ pair precision อย่างเดียว Singleton fraction 0.9828861119183699 ของ full capture ไม่บอก story fragmentation ที่ยังไม่มี reference denominator

### 3. ผู้ตัดสินยังเห็นต่างมาก; การสร้างซ้ำ labels ไม่ใช่การรับรองความจริง

Accepted passes เห็นต่าง **77/120 = 0.6416666666666667**: pairs 68/96, cards 9/24, waste 0 ตัว finalizer ตรวจ IDs ครบและใช้ adjudication ที่ประกาศไว้จริง แต่การคำนวณตรง saved labels เป็น computational reproducibility ไม่ใช่การพิสูจน์ว่าทุก label ถูกต้อง

Context ใหม่แบบ same-model เป็นขอบเขตที่ D100 ประกาศ Saved JSON/receipts รองรับผลและลำดับเวลา แต่ไม่ใช่ technical attestation ของ context isolation ทั้งหมด การตรวจ Rex ครั้งนี้เป็นการตรวจหลักฐานและ readiness ไม่ได้สร้าง human gold หรือ re-label/rescore D100 ไม่มีข้ออ้างว่าคะแนนดีขึ้นเพราะเน็ตไม่หลุด เนื่องจาก D099/D100 ใช้คนละช่วงข่าวและผลตัดสินไม่นิ่ง

**ผล:** ต้องมี reference ที่ไม่ว่างและวิธีตรวจความเห็นต่าง/semantic identity ที่พร้อมก่อน freeze; ค่าเงินจริงและ tokens ของงานตัดสินทั้งหมดไม่มีหลักฐานที่แยกครบ จึงไม่ประมาณแทน

### 4. Metadata D100 เก็บครบ แต่ข้อจำกัดของ D099 ยังอยู่

28/28 body pins ตรง hash และขนาด เปรียบ manifest D100 กับ retained later-refresh manifest ของ D099 ได้ bytes เดียวกัน รักษา retrieval timestamps เดิมและทุกชุดมาก่อน capture launch ตรวจ selected domain → resolver DID → DID document/alsoKnownAs → DNS TXT → profile binding ครบทั้ง 2 issuer และ roster ตรง prelaunch roster เดิมของ D099

นี่เป็นหลักฐานที่ seal ก่อนเปิด D100 ไม่ใช่การคืนต้นฉบับ 8 bodies ที่ถูกเขียนทับใน D099 ยังคงระบุ `d099_lost_originals_restored=false` ไม่มีการดึง metadata สดเพื่อแทนหลักฐานเดิมใน review นี้

## สิ่งที่ผ่านแล้ว

- Declaration จำกัดไม่เกิน 2 captures เลือกจากความครบ/การเชื่อมต่อเท่านั้น Retained stage มี attempt-1 ครั้งเดียว จึงไม่มี retry-conditioned selection และ pooled coverage เท่ารอบที่เลือก
- Raw archive ครบ **101,583 frames / 101,583 unique cursors** ตรวจทุก hash, offset/length, previous-frame chain, local sequence, cursor/nondecreasing receive order และ highwater ผ่าน
- Logs มี connecting → connected → disconnected ด้วย `time_limit` เท่านั้น ไม่มี error/retry/forced reconnect/unexpected drop จบครบ bounds 1,200 วินาทีและก่อนถึง event/byte cap
- Connected seconds 1,198.1176355999196 / full-wall 1,200.2520278000738 = **0.9982217133146059** ผ่านข้อเสนอ >=0.99 รอบนี้ Acquisition denominator ให้ 0.9983960673693809 แยกไว้ ไม่เลือก denominator ที่ได้คะแนนสูงกว่า
- Log span connected-to-disconnected ยาวกว่า accumulator 0.0225722 วินาที เพราะ collector หยุด `connected_until` ก่อนออก socket context แล้วค่อย log disconnected เป็นคนละ boundary ไม่ใช่หลักฐานว่ามี outage แอบหายไป
- ตรวจ 7 repo artifact pins จาก exact D100 commit และ 159 external catalog pins ก่อนแก้เอกสาร ผ่าน Source seal 28 pins ตรง D100; source/test implementation ตรง D099 ด้วย Declaration/attribute entries เป็นรายการประกาศใหม่ที่อนุญาต ไม่ตีความว่าต้องมีใน D099
- Tests เดิมรันใหม่ **89/89 PASS** ไม่แก้ tests/code/rubric/threshold/seeds สร้าง replay จาก raw เดิมในโฟลเดอร์ใหม่ แล้วสร้าง reference/joint ใหม่ด้วย core CLI ผล **10 content outputs ตรง bytes ทุกไฟล์**
- Saved labels ผ่าน strict ID validation; adjudication packet และ finalization aggregate/label-map คำนวณซ้ำตรงทุก field Primary nulls/residual separation ถูกต้อง

ข้อจำกัด source ที่ยังอยู่: local connected fraction ไม่พิสูจน์ upstream completeness และ flush ไม่ใช่ fsync/crash-durability guarantee D099 raw log ยืนยัน `ConnectionClosedError: no close frame received or sent` 1 ครั้งเท่านั้น ไม่พิสูจน์ว่าอินเทอร์เน็ตทั้งเครื่องดับ หรือทำให้คุณภาพล้มเหลว

## Invalid pass และเวลาที่ต้องนับ

ตรวจ `pass-b-invalid-1.json` ด้วย validator เดิม ถูกปฏิเสธจริงเพราะ pair row 1 รายการไม่มี reason string ไฟล์และ timing ทั้ง 3 pins เก็บครบ Declaration เดิมอนุญาตทดแทน operationally invalid pass ทั้ง pass บน packet/rubric เดิม Accepted B ครบทุก ID และเริ่มหลัง invalid B จบ ไม่ใช่แก้เฉพาะ row ที่ไม่ผ่านหรือเลือกจากคะแนน

| ขอบเขต | วินาที |
|---|---:|
| Accepted A + B + adjudication รวม pass wall | 634.2760694 |
| Invalid first B | 275.8005555 |
| รวม pass wall ทั้ง accepted และ invalid | **910.0766249** |
| Elapsed จากเริ่ม A ถึงจบ adjudication รวมช่องว่างและช่วงรันทับกัน | 903.287392 |

ผลรวม pass wall ต่างจาก elapsed makespan และไม่ใช่ human judge-hours ไม่มีการลดเวลาทิ้งเพราะ output ใช้ไม่ได้ ประโยคในรายงาน D100 ว่า invalid pass ไม่ได้ “replace any judgment content” ควรอ่านร่วมกับ declaration: มีการทดแทน **ทั้ง invalid pass** แต่ไม่มี selective row editing ไม่แก้รายงานเก่าหรือ artifacts เพื่อกลบเรื่องนี้

## ข้อสรุปและงานต่อ

**Source gate: ผ่านสำหรับช่วงที่เก็บนี้; clustering quality gate: ไม่ผ่าน; primary reference/supply gate: ยังประเมินไม่ได้; freeze/S20: ไม่อนุมัติ** ไม่ผ่อน .90/.20/.99 ไม่เริ่ม Code/Fly/locked acquisition และไม่แก้ A5

ขั้นต่อไปที่เสนอคือเตรียมแผน S10 ใหม่สำหรับ issuer supply/reference workload และช่วงเวลาที่มีเหตุผลรองรับ >=30 unique primary ROUTE โดยเลือกขอบเขตจากกฎก่อนเห็น labels; แยกการแก้ recurring-URL anchors และความน่าเชื่อถือผู้ตัดสิน แล้ววัด joint quality บน reference ที่ไม่ว่าง ไม่เริ่ม probe อัตโนมัติจาก review นี้

หลักฐานสำหรับเริ่มงานครั้งหน้า:

- [D100 declaration](S10_DECLARATION_D100.md), [D100 report](S10_RERUN_D100.md), [reproduction](S10_REPRODUCTION.md)
- [D100 checkpoint](manifests/d100-rerun/checkpoint.json) และ [catalog](manifests/d100-rerun/external-catalog.json)
- [D101 journal](../../journal/2026-10-07-d101-rex-d100-review.md), [D101 checkpoint](manifests/d101-rex-review/checkpoint.json)
- External review ใหม่: `C:/Users/Topkisser/Desktop/Top_Team4_ZeroFootprint_DesktopBridge_v2/workspaces/LabFlyBain-72eb84f3ee/artifacts/lab002-d101-rex-review` เก็บ receipts, logs และ fresh outputs ไม่มีการเขียนทับ stage D100

ความมั่นใจส่วนบุคคลต่อข้อสรุปจากหลักฐานที่เก็บ: **95%** ไม่ใช่ statistical confidence interval; upstream completeness และคุณภาพธุรกิจที่ไม่มี reference ยังไม่ทราบ
