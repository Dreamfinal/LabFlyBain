# D-062 — พัก Luna จูน Code/แมลงวันให้ขยายประเด็นก่อน

เจ้าของให้พัก Luna เพราะการ replay หนึ่งครั้งใช้เกือบชั่วโมง และให้จูน Code/แมลงวันบนข่าวดิบเดิมให้แต่ละตัวขยายมุมที่ใช้ได้และไม่ซ้ำมากกว่า 686 ก่อน แล้วค่อยกลับไป Luna

อ่าน current_state/ROADMAP/STATE_MACHINE/LAB_CHARTER/DECISIONS/journal D061 และตรวจ checkpoint4bb2016 clean ก่อนเริ่ม คง S10 development ที่ได้รับอนุญาต ไม่เริ่มยก3 ไม่เปิด holdout ไม่แก้ผลหรือโมดูล v2 ไม่เรียก native/API/auth

แบ่ง ownership ใหม่ CodeAnglesV3/FlyAnglesV3 คนละโมดูลและ tests นักกีฬาแต่ละตัวต้องอ่านข่าวเองและไม่รับคู่สัมพันธ์จากผู้คุมระหว่าง replay Root ทำ runner บาง ๆ ที่เรียก validator v2 เดิมและเก็บ trial ใหม่ภายนอก repo ไม่สร้าง team-control ใน repo

การ inventory แรกอ่าน feed ผิดว่า JSONL หนึ่งบรรทัดเป็นหนึ่งข่าวและเกิด KeyError:title แก้ flatten chunks แล้วพบ 40 chunks/686 records/415 normalized titles (lowercase+ตัดเครื่องหมาย ไม่ใช่ semantic event dedup) top exact-normalized duplicate: แนะนำหนัง66, วิธีดูเที่ยวบินMAX956, MAX9กลับบิน41, Kayakfilter31 เก็บข่าวดิบเหมือนเดิม ไม่ถือ415เป็นจำนวนเหตุการณ์จริง

เป้าอย่างน้อย687 usable nonduplicate ต่อหนึ่งตัว ไม่ใช่รวมสองตัวหรือ ID quota ตรวจ candidate-generation กับ editorial quality แยกกัน ใช้เกณฑ์เดิม WATCH hypothesisได้ หากพลาดเป้าหรือยังไม่ตรวจครบต้องระบุชัด ผลทดลอง/เวลา/ข้อจำกัดจะเติมจากไฟล์จริง

## ผลระหว่างพัฒนา

Validatorเดิม10 unittestผ่าน Pythonที่ติดตั้งไม่มีpytest (คำสั่งแรก No module named pytest) เปลี่ยนใช้unittestที่repoใช้อยู่โดยไม่ติดตั้งdependencyเพิ่ม Freezeแหล่งv2ทุกhashยังตรงเดิม Independentreviewชี้ว่าจำนวนIDไม่ใช่usable และpartialtrialห้ามใช้ยืนยันเป้า Runnerเพิ่มfull_feed_completed40/686และtarget_reachedเป็นnullเมื่อยังต้องreview ไม่มีautomaticqualitysuccess

Fly baseline trial fly-v3-baseline-r1หยุดหลัง2รอบด้วยevidence_order เก็บfailure/commitsไว้ นักกีฬาแก้เอง รุ่นbaseline-r3จบ40/686เสนอ67ID144emissions wall0.7592735sCPU0.734375s0inference ยังไม่ผ่าน687ก่อนตรวจคุณภาพ และยังไม่ได้ให้จำนวนผ่านบก. Reviewerตรวจทุก67มุมจากsnapshot baseline Rootทวนพบnearest-role selection/ระยะ6ticks/IDรวมactor+roleและคำถามgenericยังเป็นคอขวด จึงให้Flyปรับอีกขั้นเรื่องeventidentity/wholeobservedhistory/specificbridge ไม่เพิ่มจำนวนด้วยทุกคู่หรือคำถามสำเร็จรูป

Codeยังอยู่ระหว่างพัฒนา ณcheckpointนี้ Lunaไม่ถูกเรียกและautomation.tomlยืนยันluna-40PAUSED ข้อมูลrawยังdevelopmentเดิม

## เปลี่ยนวิธีตามคำสั่งเจ้าของ: โพย matrix ร่วม

เจ้าของถามถึงตารางmatrixจาก686ข่าวเพื่อเป็นโพยก่อนให้Code/Flyจับsignal จึงเปลี่ยนแนวทางตามD062เพิ่ม: Rootเตรียมsemanticpriorร่วมอย่างเปิดเผยจากdevelopmentทั้งชุด ทั้งสองใช้mapเดียวกัน ไม่มีข้ออ้างraw-onlyหรือunseenbenchmark เหตุการณ์ที่ใช้ส่งผลงานยังต้องอยู่ในprefixที่ได้รับจริง runtime-priorไม่มีrawIDs/พาดหัวอนาคต ค่าเตรียมsemanticmapเป็นR&Dแยกจากreplay0inferenceของนักกีฬา

ก่อนเปลี่ยนวิธี CodeV3 code-dev-v3-r2จบ40/6861768candidateIDs3366emissions wall268.8547572s CPU264.406s RSS102776832bytes อ้าง198rawIDs ไม่ถือ1768เป็นusable; FlyV3 broad-facts-r1จบ1201IDs1201emissions7.5815673s อ้าง183IDs ไม่ถือ1201เป็นusable ทั้งสองผลเก็บก่อนเปลี่ยนวิธี ไม่ใช้จำนวนIDประกาศผ่าน687 ReviewerตรวจbaselineFly67ครบ:20PASS16DUP31REJECTจากsnapshotเก่า นักกีฬาปรับlivecodeแล้วจึงไม่ให้gradeเก่ากับsourceใหม่

สร้างbuild_news_matrix_v1.py/plot_news_matrix_v1.py โพย10กลุ่มเรื่อง×12ประเด็น120ช่อง55พบheadlinewitness จำนวนในภาพคือnormalizedtitlesไม่ใช่semantic events/angles มี22คำถามตั้งต้นพร้อมกลุ่มเหตุการณ์ที่ต้องรอ เก็บmatrix.json/witnesses.json/CSV/PNG/runtime-priorภายนอกrepo รุ่น1review14PASS_WITH_GUARDS8REPAIR_REQUIRED (ประเมินทิศทางค้นหา ไม่ใช่gradeนักกีฬา)

แก้v2พาดหัวทับกลุ่ม/คำถามเกินscopeและแยกhypothesisจากข้อเท็จจริง v3คืนUMCdeal-vs-stockที่guardเดิมตัดvalidsinglecompoundstocktitleออก เพราะregexdealกว้างไป ใช้กลุ่มประกาศ12nmคู่หุ้นตกที่แยกกันแทน ทุกwitnesspooldisjoint กระบวนการนี้เก็บรุ่นเก่าตามเดิม ไม่ลดเกณฑ์WATCHที่อนุญาตให้ถามข้อเท็จจริงที่ยังไม่รู้คำตอบ

CodeMatrixV1/FlyMatrixV1ใหม่รับpriorในconstructor ไม่อ่านfeedตรง/witness file รุ่นแรกtrialcode-matrix-v3-r1หลัง1รอบ/fly-matrix-v3-r1หลัง2รอบหยุดdiscovery_order เก็บfailure.json แต่runnerรุ่นนั้นไม่ได้เก็บrejectedpayloadเต็ม เพิ่มบันทึกrejectedinput/outputสำหรับความล้มเหลวถัดไป ทั้งสองแก้finalcardsortตามconfidenceที่ส่งจริงด้วยrealvalidatorinteroperabilitytests

รุ่นmatrix-v3-r2ทั้งสอง40/68622ID priorhashเดียวa85471ff...08442 Code104emissions1.3445048s Fly439emissions.7548519s reviewerตรวจ44cardsv3ครบ:Code22PASS/Fly19PASS3REJECT (Messages/analystincrease/Verizonไม่มีในหลักฐานFlyที่เลือก) ไม่ช่วยแต่งคำตอบให้ผ่านและไม่แก้cardsเก่า

Rootทวนrelation/whyworthyยังgeneric จึงเพิ่มsemanticfieldsเฉพาะมุมจากโพยเดียวกันในv4 ไม่patchcardsหลังส่ง v5เพิ่ม3กลุ่มที่ต้องรอครบในมุมIntelup/down/CEO, Nest/Messages/AndroidAuto และAT&Toutage/earnings/Verizon เพื่อทุกส่วนที่คำถามพูดถึงมีหลักฐาน รุ่นสุดท้ายmatrix-v5-r1ทั้งสอง40/68622IDWATCH priorhashde9ca38c683fb4fbb3d9162f38e8ab91ba2883ed20d80265de7c7b780dbe9fa4 Code103emissions1.4278716sCPU1.40625sRSS35450880bytes/importinit.0132345s Fly417emissions.8466689sCPU.84375sRSS38453248bytes/importinit.061842s ทั้งสอง0inferenceในreplay scopeรวมvalidate/hashchecks/commitIOไม่รวมinterpreter/harnessstartup ยังไม่ถึง687เพราะโพยแรกมี22คำถามเท่านั้น ไม่ใช้22เป็นเพดานงานในอนาคต

Roottargetedtests19matrixผ่าน +46anglemodulesผ่าน +10arenaเดิมผ่าน ไม่มีfrozenv2sourcehashเปลี่ยน ไม่รันLuna/holdout/native/API ใหม่ Final44cardreviewv5กำลังตรวจแยกจากgradev3 ผลที่จะบันทึกต้องตามหลักฐานจริง ไม่ใช้การผ่านJSONแทนคุณภาพ

## Checkpoint โพยร่วมพร้อมใช้ แต่เป้าขยายยังไม่ผ่าน

Reviewerเก็บreview-v1ตามเดิม แล้วทวนเชิงความหมายv2ครบ44cardsจากพาดหัวจริง อธิบายภาษาไทยรายบัตร เทียบคำถามใกล้เคียงและไม่นับข่าวซ้ำเป็นเหตุการณ์เพิ่ม Code22PASS/Fly22PASS ไม่มีDUP/REJECT เป็นAIความเห็นWATCHให้ตรวจต่อ ไม่ใช่human gold/verifiedcausality ไม่บวกเป็น44uniqueข้ามตัว RootตรวจIDcoverage22ตรงlatestindexทั้งสอง/ทุกPASSchecksจริง/Thai nonempty reason/duplicate→sameplayerPASSครบ ผลในreview/root-integrity-v2.json review-v2SHA c1eacedb124faccfec75e323686bea9091c6b779559828d7213c667feb07af72

Rootauditพบtaxonomyแรกครอบคลุม362/686records (278normalizedtitles) ยังไม่เข้าช่อง324records/137normalizedtitles สร้างsupplementใหม่โดยไม่แก้frozenpriorหรือผลtrial: relationship-table.csvแสดง22คำถามพร้อมผู้เกี่ยวข้อง/actualfactsummaryจากบัตรที่ส่ง/unmapped-headlines.csv/coverage.json ภายนอก news-matrix-v5 ไม่เรียกตัวแข่งใหม่ PNGv5เปิดตรวจอ่านภาษาไทยชัด เก็บCSVภาษาไทยแบบUTF8BOM

ข้อควรปรับครั้งหน้า: Codeintel-manufacturing fact1มีUMCstocktitleปะปน reviewerใช้12nmdealจริงและไม่นับหุ้นตกเป็นfactผลิตเพิ่มเติม; กรองpoolให้ตรงเรื่องก่อนนับ/ส่งคำถามในรุ่นต่อไป ทุก22คำถามเป็นseedในprior ยังไม่มีการขยายคำถามนอกโพย ทั้งสองruntime0inferenceไม่รวมการเตรียมsemanticmap/AIreview/R&Dที่แยกต้นทุนไม่ได้ ไม่มีเหตุให้ประกาศถึง687หรือเปิดLuna

สร้าง MATRIX_SIGNAL_REPORT_V1.md รายงานไทยและupdatecurrent_state/SHARED_NEWS_MATRIX_V1.md จุดต่อชัด: ขยายsharedmapจาก324recordsที่ตกหล่นและความต่างของคำถามจริง สร้างmap/trialใหม่ด้วยprocessใหม่ทั้งสอง ตรวจคุณภาพทุกID เก็บoldresults/round2/sourcefreeze/LunaPAUSEDตามเดิม ไม่ใช่ยก3/holdout checkpointนี้ส่งมอบตารางตามคำสั่งเพิ่มเติม เป้าขยาย687ยังเปิดอยู่
