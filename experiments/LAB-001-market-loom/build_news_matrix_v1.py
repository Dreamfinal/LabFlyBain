"""Build the owner's shared development cheat sheet from the pinned raw feed.

The catalog is an openly curated semantic prior, not a raw-only competitor.
Cells retain exact witness IDs; co-mentions are not claims of causality.
"""
import csv
import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('matrix_arena', BASE/'angle_arena_v2.py')
arena = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arena)
DEST = arena.WORKSPACE/'artifacts/news-matrix-v1'

# Topic labels and editorial lenses are shared equally, and their preparation
# is counted separately from Code/Fly runtime. No development IDs in rules.
ROWS = [
 ('boeing','Boeing / เครื่องบิน',r'boeing|737|airbus|akasa|alaska airlines'),
 ('intel','Intel / ชิป',r'\bintel\b|\bumc\b|lunar lake|arrow lake'),
 ('google','Google / แพลตฟอร์ม',r'google|alphabet|chrome|pixel|bard|nest hub'),
 ('samsung','Samsung / อุปกรณ์',r'samsung|galaxy|wear os|baidu'),
 ('disney','Disney / สื่อและท่องเที่ยว',r'disney|iger|lorcana'),
 ('walmart','Walmart / ค้าปลีก',r'walmart'),
 ('att','AT&T / โทรคมนาคม',r'at&t|verizon'),
 ('fedex','FedEx / ขนส่ง',r'fedex'),
 ('alibaba','Alibaba / จีน',r'alibaba'),
 ('gilead','Gilead / ยา',r'gilead|\bgild\b'),
]
COLS = [
 ('finance','ผลประกอบการ',r'earnings|revenue|profit|\beps\b|financial results|forecast|outlook|guidance'),
 ('market','หุ้น / นักลงทุน',r'stock|shares?|nasdaq|investor|analyst|rating|price target|\bpt\b'),
 ('customers','ลูกค้า / ผู้ใช้',r'consumer|customer|passenger|traveler|airline|users?|owners?|household|shopping|buy|usage|bookings'),
 ('supply','ผลิต / ส่งมอบ',r'production|manufactur|factory|foundry|supply|deliver|orders?|capacity|backlog|shortage'),
 ('regulation','กฎ / ความปลอดภัย',r'\bfaa\b|regulat|\bftc\b|\bfda\b|clearance|antitrust|lawsuit|safety|inspection|ground|accountable|legal action'),
 ('technology','ผลิตภัณฑ์ / เทคโนโลยี',r'launch|feature|device|phones?|smartphone|browser|\barm\b|chip|processor|\bcpu\b|\bgpu\b|app\b|\bai\b|wear os|vr|invention'),
 ('partners','พันธมิตร / คู่แข่ง',r'partner|joint|deal|collaborat|rival|compet|nvidia|\bamd\b|baidu|\bumc\b|airbus|hugging face|samsung'),
 ('workers','แรงงาน / ปรับองค์กร',r'layoff|job cuts|workforce|employees?|workers?|restructur'),
 ('reliability','ความพร้อมใช้ / ความเชื่อมั่น',r'reputation|trust|faith|unusable|outage|guarantee|fail|quality|filter|worr|accountable|delay'),
 ('privacy','ข้อมูล / ความเป็นส่วนตัว',r'privacy|incognito|tracked|cookies|censorship|deplatform|email|advertis|\bads\b'),
 ('geography','ตลาด / ประเทศ',r'china|chinese|india|indian|europe|\beu\b|taiwan|paris'),
 ('content','เนื้อหา / ประสบการณ์',r'streaming|linear|movie|theatr|disney\+|theme park|hotel|show|series|game|lorcana|experience'),
]

# A lens specifies a concrete question and distinct fact families. It is a
# search direction, never an assertion that every possible pair is a story.
LENSES = [
 ('boeing-supply','boeing','supply','ข้อจำกัดการผลิตกระทบแผนรับเครื่องของสายการบินใด และมีทางเลือกจากผู้ผลิตอื่นหรือไม่?',
  [r'boeing.*(?:production|manufactur).*(?:restrict|halt|freez)|(?:restrict|halt|freez).*boeing.*production',r'akasa.*(?:buys|orders)|airlines.*(?:waiting|wait)|airbus.*delivery slots']),
 ('boeing-trust','boeing','reliability','การกลับมาบินของ MAX 9 ต่างจากความเชื่อมั่นและการเลือกเที่ยวบินของผู้โดยสารอย่างไร?',
  [r'(?:max 9|737).*?(?:return|resume|back in service|flying again)',r'kayak.*filter|filter.*kayak|boeing.*reputation|boeing.*(?:supplier|passenger).*faith']),
 ('boeing-airline-loss','boeing','finance','ต้นทุน grounding กับผลประกอบการของ Alaska ต่างกันอย่างไร และใครรับภาระชดเชย?',
  [r'alaska.*(?:150|loss|reimburse)',r'alaska.*earnings.*(?:soar|growth)|alaska.*(?:resume|return).*flight']),
 ('boeing-markets','boeing','geography','การอนุญาตส่งมอบ MAX 8 ในจีนกับข้อจำกัดการผลิตในสหรัฐกระทบแผนส่งมอบคนละส่วนอย่างไร?',
  [r'china.*boeing.*(?:permission|deliver)',r'(?:faa|regulator|us allows).*boeing.*(?:production|manufactur)|boeing.*production']),
 ('boeing-accountability','boeing','regulation','สายการบินเรียกร้องความรับผิดชอบด้านใดบ้าง และมาตรการตรวจคุณภาพตอบโจทย์นั้นหรือไม่?',
  [r'(?:ceo|execs|executives).*boeing.*(?:accountable|accountability|act together|failures)|boeing.*(?:quality control|safety|inspection)',r'boeing.*(?:reimburse|150)|alaska.*(?:reimburse|150)']),
 ('intel-ai-gap','intel','partners','ยอดขายชิป AI ที่คาดว่าจะเพิ่มช่วยปิดช่องว่างกับคู่แข่งได้แค่ไหน เมื่อแนวโน้มรายได้ยังอ่อน?',
  [r'intel.*(?:ai chip sales|year of ai pc|capitalize on ai)',r'intel.*(?:weak|bleak|dour|muted|gap|behind|disappoint|nosedive)']),
 ('intel-earnings-price','intel','finance','เหตุใดตลาดให้ความสำคัญกับแนวโน้มข้างหน้ามากกว่ากำไรหรือผลไตรมาสที่ผ่านมา?',
  [r'intel.*(?:profit|eps beat|financial results|mixed financial|15.4)',r'intel.*(?:stock|shares|tumbles|slump|sinks|plummet|plunge)']),
 ('intel-opposing-views','intel','market','นักวิเคราะห์ที่เพิ่มและลดราคาเป้าหมายใช้สมมุติฐานต่างกันอย่างไร เมื่อ CEO มองว่าการขายหุ้นเกินเหตุ?',
  [r'intel.*(?:cuts rating|price target|benchmark|analyst)|(?:analyst|benchmark|needham).*intel',r'intel.*(?:overreaction|overstated|overreaction)']),
 ('intel-launch-outlook','intel','technology','กำหนดเปิดตัว Arrow Lake ยังเดินหน้าท่ามกลางแนวโน้มธุรกิจอ่อน ส่วนใดของตลาดที่สินค้านี้ตอบโจทย์?',
  [r'arrow lake.*(?:2024|launch|desktop|target)',r'intel.*(?:weak|bleak|muted|outlook|forecast|guidance)']),
 ('intel-manufacturing','intel','supply','ข้อตกลงผลิต 12nm กับ UMC และการใช้หน่วยความจำ Samsung อยู่คนละชั้นของห่วงโซ่ผลิตอย่างไร?',
  [r'intel.*umc|umc.*intel',r'lunar lake.*samsung|samsung.*(?:lunar lake|lpddr5x)']),
 ('umc-deal-price','intel','market','เหตุใดหุ้น UMC ลดลงแม้มีข้อตกลง Intel ตลาดกังวลเงื่อนไขหรือแนวโน้มใด?',
  [r'intel.*umc.*(?:join|deal|12)|umc.*intel.*(?:deal|12)',r'umc.*shares.*(?:tumble|fall|drop)']),
 ('google-pixel-readiness','google','reliability','ปัญหาอัปเดต Pixel กระทบรุ่นและเวอร์ชันที่รองรับแอปวัดอุณหภูมิที่ผ่าน FDA หรือไม่?',
  [r'pixel.*(?:unusable|system update)',r'pixel.*(?:thermometer|fda)|fda.*pixel']),
 ('google-chrome-changes','google','technology','Chrome ที่รองรับ Arm กับฟีเจอร์ AI เปลี่ยนความพร้อมใช้งานและภาระเครื่องของผู้ใช้กลุ่มใด?',
  [r'chrome.*arm|arm.*chrome',r'chrome.*(?:generative ai|ai features|ai-powered)']),
 ('google-privacy','google','privacy','การเพิ่มความสามารถของ Chrome เดินคู่กับข้อจำกัดความเป็นส่วนตัวอย่างไร ผู้ใช้เข้าใจ Incognito ตรงกับการติดตามจริงหรือไม่?',
  [r'chrome.*(?:generative ai|ai features|ai-powered)',r'chrome.*incognito|incognito.*(?:track|google)|google.*cookies']),
 ('google-assistant','google','customers','Google ลดฟังก์ชันบน Nest Hub แต่เพิ่มความสามารถบน Messages/Android Auto ผู้ใช้แต่ละกลุ่มเสียหรือได้อะไร?',
  [r'nest hub.*(?:delet|feature)|google.*nest hub',r'google.*(?:bard|assistant).*(?:messages|android auto)|android auto.*assistant']),
 ('google-ai-platform','google','partners','ความร่วมมือ Google Cloud–Hugging Face เปิดทางพัฒนา AI ต่างจากเครื่องมือสำเร็จรูปของผู้ให้บริการอื่นอย่างไร?',
  [r'google cloud.*hugging face|hugging face.*google',r'alibaba.*(?:presentation|slide)|lumiere.*(?:ai|video)|google.*lumiere']),
 ('samsung-market-partner','samsung','partners','Samsung เลือก Baidu ในจีนแต่ร่วม Wear OS กับ Google ความร่วมมือแบ่งตามประเทศและผลิตภัณฑ์อย่างไร?',
  [r'samsung.*(?:baidu|china)|galaxy.*(?:baidu|china)',r'google.*samsung.*wear os|samsung.*google.*wear os']),
 ('bigtech-jobs-price','google','workers','การลดงานของ Big Tech กับราคาหุ้นที่ทำสถิติสะท้อนความต่างระหว่างแรงงานกับนักลงทุนอย่างไร?',
  [r'(?:tech|alphabet|google).*layoff|(?:google|alphabet).*job cuts',r'(?:alphabet|google).*record|wall street rally.*(?:alphabet|google)']),
 ('disney-jobs-assets','disney','workers','Disney รักษาสินทรัพย์ทีวีเดิมขณะมีข่าวลดงาน กลยุทธ์ปรับต้นทุนและพอร์ตสื่อสัมพันธ์กันอย่างไร?',
  [r'disney.*(?:linear assets|tv assets)|iger.*(?:sell|linear)',r'media layoffs.*disney|disney.*job cuts']),
 ('disney-release-channel','disney','content','การปรับช่องทาง Young Woman and the Sea ไปโรงหนังต่างจากการเติมรายการ Disney+ อย่างไร?',
  [r'young woman.*sea.*(?:theatrical|theatr|disney)',r'disney\+.*(?:february|arrival slate|percy jackson|doc)']),
 ('disney-parks','disney','content','การเปิดโรงแรม Disney กับการปรับเครื่องเล่น/การแสดงเพิ่มประสบการณ์และค่าใช้จ่ายท่องเที่ยวส่วนใด?',
  [r'disney.*(?:five.star hotel|royalty.*hotel)|hotel.*disney',r'disney.*(?:jamboree|revamp|transformation|vr experiences|new invention)']),
 ('att-customer-finance','att','reliability','ปัญหาบริการ AT&T กับผลประกอบการและการแข่งขัน Verizon มีประเด็นให้ตรวจผลต่อลูกค้าและการรักษาฐานผู้ใช้ใด?',
  [r'at&t.*outage',r'at&t.*(?:earnings|verizon|challenges)']),
]

# What an editor can investigate, and whose decision makes it newsworthy.
# These are hypotheses/questions, not newly asserted downstream facts.
AUDIENCES = {
 'boeing-supply':('สายการบินที่รอรับเครื่องและผู้จัดตารางบิน','แผนฝูงบินและทางเลือกจัดหาเครื่อง'),
 'boeing-trust':('ผู้โดยสารและผู้ให้บริการจองเที่ยวบิน','การเลือกเที่ยวบินและการสื่อสารความปลอดภัย'),
 'boeing-airline-loss':('Alaska, Boeing และผู้ลงทุนในสายการบิน','ภาระต้นทุนหยุดบินและการชดเชย'),
 'boeing-markets':('สายการบินจีน/อินเดียและผู้วางแผนส่งมอบ','ความต่างของข้อจำกัดตามประเทศและรุ่นเครื่องบิน'),
 'boeing-accountability':('ผู้บริหารสายการบิน หน่วยกำกับ และผู้โดยสาร','มาตรการตรวจคุณภาพกับข้อเรียกร้องความรับผิดชอบ'),
 'intel-ai-gap':('ลูกค้าชิป PC/AI และผู้ลงทุนใน Intel','โอกาสเติบโตกับความเสี่ยงแข่งขัน'),
 'intel-earnings-price':('ผู้ลงทุนใน Intel และนักวิเคราะห์','ความต่างระหว่างผลที่ผ่านมาและแนวโน้มข้างหน้า'),
 'intel-opposing-views':('ผู้ลงทุนใน Intel และผู้อ่านบทวิเคราะห์','สมมุติฐานที่ทำให้มุมมองมูลค่าหุ้นต่างกัน'),
 'intel-launch-outlook':('ผู้ซื้อ PC และผู้พัฒนาอุปกรณ์ที่ใช้ Intel','แผนเปิดตัวสินค้ากับความเสี่ยงธุรกิจ'),
 'intel-manufacturing':('ผู้ออกแบบชิปและคู่ค้า Intel/UMC/Samsung','บทบาทของผู้ผลิตและผู้ส่งมอบส่วนประกอบ'),
 'umc-deal-price':('ผู้ลงทุนใน UMC และผู้ติดตาม foundry','มูลค่าข้อตกลงเทียบกับความกังวลของตลาด'),
 'google-pixel-readiness':('เจ้าของ Pixel และผู้ใช้แอปวัดอุณหภูมิ','ความพร้อมใช้ของรุ่นและเวอร์ชันที่เกี่ยวข้อง'),
 'google-chrome-changes':('ผู้ใช้ Windows on Arm และผู้ใช้ Chrome AI','การรองรับอุปกรณ์กับฟังก์ชันที่ใช้ได้จริง'),
 'google-privacy':('ผู้ใช้ Chrome และผู้ดูแลข้อมูลส่วนบุคคล','การใช้ฟีเจอร์ใหม่และความเข้าใจข้อจำกัดความเป็นส่วนตัว'),
 'google-assistant':('ผู้ใช้ Nest Hub, Android Auto และ Messages','ฟังก์ชันที่ถูกลดหรือเพิ่มบนผลิตภัณฑ์แต่ละชนิด'),
 'google-ai-platform':('นักพัฒนา AI และผู้สร้างวิดีโอ','การเข้าถึงโครงสร้างพื้นฐานกับโมเดลสร้างวิดีโอ'),
 'samsung-market-partner':('ผู้ใช้ Galaxy และผู้พัฒนาแอป/อุปกรณ์สวมใส่','บริการ AI และพันธมิตรตามประเทศและผลิตภัณฑ์'),
 'bigtech-jobs-price':('พนักงาน Big Tech และผู้ลงทุนใน Alphabet','ความต่างของผลต่อแรงงานและผลตอบแทนผู้ถือหุ้น'),
 'disney-jobs-assets':('พนักงาน Disney และผู้ติดตามธุรกิจสื่อ','การปรับต้นทุนกับการรักษาพอร์ตสินทรัพย์ทีวี'),
 'disney-release-channel':('ผู้ชม ผู้จัดจำหน่ายภาพยนตร์ และสมาชิก Disney+','ช่องทางฉายกับรายการที่เข้าถึงได้'),
 'disney-parks':('ผู้วางแผนเที่ยว Disney และผู้ให้บริการท่องเที่ยว','ประสบการณ์โรงแรมและกิจกรรมในสวนสนุก'),
 'att-customer-finance':('ลูกค้า AT&T และผู้ติดตามการแข่งขันโทรคมนาคม','คุณภาพบริการเทียบกับความเสี่ยงธุรกิจและคู่แข่ง'),
}


def canonical(title):
    return re.sub(r'\W+', ' ', title.casefold()).strip()


def build(version=1):
    global DEST
    DEST = arena.WORKSPACE/f'artifacts/news-matrix-v{version}'
    if DEST.exists():
        raise ValueError('matrix_v1_exists_preserve_it_and_version_next')
    rows = [r for c in arena.load_feed() for r in c['records']]
    ids = {r['record_id']:r for r in rows}
    row_defs, col_defs, catalog = list(ROWS), list(COLS), list(LENSES)
    extension = {}
    extension_path = BASE/'NEWS_MATRIX_EXTENSION_V6.json'
    if version >= 6:
        extension = json.loads(extension_path.read_text(encoding='utf-8'))
        for definitions, additions, key in ((row_defs, extension['rows'], 'row_pattern_additions'),
                                           (col_defs, extension['columns'], 'column_pattern_additions')):
            definitions[:] = [(ident,label,pattern+'|'+extension[key][ident] if ident in extension[key] else pattern)
                              for ident,label,pattern in definitions]
            definitions.extend((x['id'],x['label'],x['pattern']) for x in additions)
            if len({x[0] for x in definitions}) != len(definitions):
                raise ValueError('duplicate_matrix_axis_id')
        catalog.extend((x['lens_id'],x['row'],x['column'],x['writer_question'],
                        [g['pattern'] for g in x['fact_patterns']]) for x in extension['lenses'])
        if len({x[0] for x in catalog}) != len(catalog):
            raise ValueError('duplicate_matrix_lens_id')
        for ident,row,col,question,patterns in catalog:
            if row not in {x[0] for x in row_defs} or col not in {x[0] for x in col_defs} or len(patterns)<2:
                raise ValueError('invalid_extension_lens')
    extra_lenses = {x['lens_id']:x for x in extension.get('lenses',[])}
    if any(re.search(pattern,'',re.I) is not None for _,_,pattern in row_defs+col_defs):
        raise ValueError('matrix_axis_pattern_matches_empty_text')
    cells = []
    for row_id,label,pattern in row_defs:
        subject = [r for r in rows if re.search(pattern,r['title'],re.I)]
        for col_id,col_label,col_pattern in col_defs:
            witnesses = [r for r in subject if re.search(col_pattern,r['title'],re.I)]
            lenses = [x[0] for x in catalog if x[1]==row_id and x[2]==col_id]
            cells.append({'row':row_id,'column':col_id,'raw_mentions':len(witnesses),
                          'unique_titles':len({canonical(r['title']) for r in witnesses}),
                          'evidence_record_ids':[r['record_id'] for r in witnesses],
                          'lens_ids':lenses,'status':'HEADLINE_WITNESS' if witnesses else 'NO_HEADLINE_WITNESS'})
    tracks = []
    for ident,row_id,col_id,question,patterns in catalog:
        groups = []
        if version >= 2:
            repairs = {
                'boeing-airline-loss':'การกลับมาบินของ Alaska เปลี่ยนการประเมินต้นทุน grounding และข้อเรียกร้องชดเชยต่อ Boeing อย่างไร?',
                'google-chrome-changes':'Chrome รองรับ Arm และเพิ่มฟีเจอร์ AI ผู้ใช้ได้รับความสามารถคนละด้านอย่างไร และอุปกรณ์ใดรองรับแต่ละส่วน?',
                'google-ai-platform':'Google Cloud–Hugging Face กับ Lumiere อยู่คนละส่วนของเครื่องมือพัฒนา AI อย่างไร นักพัฒนาจะใช้แต่ละส่วนเพื่ออะไร?',
                'disney-parks':'การเปิดโรงแรม Disney กับการปรับเครื่องเล่น/การแสดงตอบผู้เที่ยวกลุ่มใด และประสบการณ์แต่ละส่วนต่างกันอย่างไร?',
                'bigtech-jobs-price':'ข่าวลดงานของ Big Tech กับความเคลื่อนไหวหุ้น Alphabet สะท้อนมุมมองของแรงงานและนักลงทุนต่างกันอย่างไร?',
            }
            question=repairs.get(ident,question)
            if ident=='google-ai-platform':
                patterns=[patterns[0],r'google.*lumiere|lumiere.*(?:ai|video)']
                question='โครงการ AI แบบเปิดบน Google Cloud กับโมเดลวิดีโอ Lumiere เปิดให้ผู้พัฒนาเข้าถึงต่างกันอย่างไร ต้องตรวจข้อจำกัดของเครื่องมือแต่ละส่วนใด?'
            if ident=='umc-deal-price':
                # Distinguish the partnership announcement from the headline
                # which already contains the stock reaction and the deal.
                patterns=[r'(?:intel.*umc|umc.*intel).*(?:join forces|12.nanometer|12.nm)',patterns[1]]
            if ident=='google-privacy':
                patterns=[patterns[0],r'chrome.*incognito|incognito.*(?:track|google)']
            if ident=='bigtech-jobs-price':
                patterns=[patterns[0],r'alphabet.*stock.*(?:outperform|strong trading|gain|rise)']
            if version>=5 and ident=='intel-opposing-views':
                patterns=[r'intel.*price target.*(?:increased|raised)|benchmark.*intel.*(?:raise|increase)',
                          r'(?:lowers|cuts?|reduces).*intel.*price target|intel.*price target.*(?:cut|lower|reduce)|intel.*needham.*cuts rating',
                          r'intel.*(?:overreaction|overstated)']
            if version>=5 and ident=='google-assistant':
                question='Google ลดฟังก์ชัน Nest Hub ขณะที่มีข่าวปรับ Messages และ Android Auto ผู้ใช้แต่ละผลิตภัณฑ์จะได้รับผลต่างกันอย่างไร?'
                patterns=[patterns[0],r'google.*bard.*(?:messages|text messages)|bard.*messages',
                          r'google.*assistant.*android auto|android auto.*assistant']
            if version>=5 and ident=='att-customer-finance':
                patterns=[patterns[0],r'at&t.*earnings',r'at&t.*verizon|verizon.*at&t']
        if ident in extension.get('lens_pattern_overrides',{}):
            patterns=extension['lens_pattern_overrides'][ident]
        for number,pattern in enumerate(patterns,1):
            members = [r['record_id'] for r in rows if re.search(pattern,r['title'],re.I)]
            groups.append({'role':f'fact_{number}','pattern':pattern,'matching_record_ids':members,
                           'event_family_id':f'{ident}-fact-{number}',
                           'event_family_scope':'curated search family; semantic event identity still requires review'})
        memberships={rid:sum(rid in g['matching_record_ids'] for g in groups)
                     for g in groups for rid in g['matching_record_ids']}
        overlap={rid for rid,count in memberships.items() if count>1}
        if version>=2:
            # Ambiguous multi-role titles cannot fill both required facts.
            for group in groups:
                group['matching_record_ids']=[rid for rid in group['matching_record_ids'] if rid not in overlap]
                group['exclude_pattern']='|'.join(f'(?:{p})' for p in patterns if p!=group['pattern'])
        can_disjoint = all(g['matching_record_ids'] for g in groups)
        if version==1:
            can_disjoint = can_disjoint and any(a!=b for a in groups[0]['matching_record_ids'] for b in groups[1]['matching_record_ids'])
        audience,decision=AUDIENCES.get(ident,(extra_lenses.get(ident,{}).get('affected_parties',''),''))
        tracks.append({'lens_id':ident,'row':row_id,'column':col_id,'writer_question':question,
                       'relationship_hypothesis':f'ข้อเท็จจริงหลายส่วนทำให้ตั้งข้อสงสัยเฉพาะเรื่องว่า {question} ยังไม่ยืนยันเหตุเป็นผล',
                       'affected_parties':audience,
                       'why_newsworthy':f'{audience} มีประเด็นตัดสินใจเรื่อง{decision} จึงควรตรวจหลักฐานและขอบเขตผลกระทบของคำถามนี้ต่อ',
                       'relationship_kind':'POSSIBLE_LINK','state':'WATCH','fact_patterns':groups,
                       'development_evidence_ready':can_disjoint,
                       'readiness_scope':'different IDs only; NOT distinct verified events or editor acceptance',
                       'ambiguous_multi_role_record_ids':sorted(overlap),
                       'distinct_events_verified':False,'editorial_pass':None})
        if ident in extra_lenses:
            for key in ('relationship_kind','relationship_hypothesis','affected_parties','why_newsworthy',
                        'new_question_distinction_th'):
                tracks[-1][key]=extra_lenses[ident][key]
    for track in tracks:
        for key in ('writer_question','relationship_hypothesis','affected_parties','why_newsworthy'):
            if not isinstance(track[key],str) or not track[key].strip():
                raise ValueError('matrix_semantic_field_invalid:'+track['lens_id']+':'+key)
        # Fly's identifying label includes the hypothesis and question. Validate
        # the existing output contract here, before creating a new map folder.
        if len(track['relationship_hypothesis']+': '+track['writer_question'])>500:
            raise ValueError('matrix_label_too_long:'+track['lens_id'])
    runtime_strings=[]
    for track in tracks:
        runtime_strings.extend(track[k].casefold() for k in ('writer_question','relationship_hypothesis',
                                                            'affected_parties','why_newsworthy'))
        runtime_strings.extend(g[k].casefold() for g in track['fact_patterns']
                               for k in ('pattern','exclude_pattern') if k in g)
    if any(len(r['title'])>20 and any(r['title'].casefold() in s for s in runtime_strings) for r in rows):
        raise ValueError('runtime_prior_contains_full_source_headline')
    matrix = {'version':version,'mode':'shared_semantic_prior_from_known_development_not_unseen',
              'owner_authorization':'D062 follow-up: build matrix cheat sheet from686news then Code/Fly observe signals',
              'feed_sha256':arena.FEED_SHA,'raw_records':len(rows),
              'normal_unique_titles':len({canonical(r['title']) for r in rows}),
              'prepared_at_utc':arena.now(),'rows':[{'id':a,'label':b,'pattern':c} for a,b,c in row_defs],
              'columns':[{'id':a,'label':b,'pattern':c} for a,b,c in col_defs],
              'cells':cells,'lenses':tracks,
              'rules':{'cell_is_candidate_map_not_causal_proof':True,'same_cheat_sheet_for_both':True,
                       'runtime_require_observed_prefix_ids':True,'minimum_distinct_events':2,
                       'all_groups_need_specific_bridge':True,'multievent_allowed':True,
                       'no_cartesian_pair_count_as_angles':True,'luna_paused':True},
              'semantic_preparation_inference_cost':None,'athlete_replay_inference_tokens':0}
    covered={rid for c in cells for rid in c['evidence_record_ids']}
    matrix['coverage']={'raw_records_scanned':len(rows),'raw_records_in_at_least_one_matrix_cell':len(covered),
                        'raw_records_not_mapped':len(rows)-len(covered),
                        'normal_unique_titles_in_matrix':len({canonical(ids[rid]['title']) for rid in covered}),
                        'normal_unique_titles_not_mapped':len({canonical(r['title']) for r in rows if r['record_id'] not in covered}),
                        'scope':'topic/issue taxonomy coverage only, not paired-news or editorial-angle count'}
    if extension:
        matrix['extension_catalog_sha256']=hashlib.sha256(extension_path.read_bytes()).hexdigest()
    DEST.mkdir(parents=True)
    arena.save(DEST/'matrix.json',matrix)
    # Raw witnesses remain external and are never committed to the project.
    arena.save(DEST/'witnesses.json',ids)
    with (DEST/'matrix.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['เรื่อง / ประเด็น']+[b for _,b,_ in col_defs])
        for row_id,label,_ in row_defs:
            writer.writerow([label]+[next(c['unique_titles'] for c in cells if c['row']==row_id and c['column']==col_id) for col_id,_,_ in col_defs])
    with (DEST/'editorial-lenses.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['lens_id','เรื่อง','ประเด็น','คำถามตั้งต้น','จำนวนกลุ่มข้อเท็จจริง','จำนวนหลักฐานแต่ละกลุ่ม','มีIDต่างกัน','ผ่านบก.'])
        for t in tracks:
            writer.writerow([t['lens_id'],t['row'],t['column'],t['writer_question'],len(t['fact_patterns']),
                             ','.join(str(len(g['matching_record_ids'])) for g in t['fact_patterns']),t['development_evidence_ready'],'ยังไม่ตรวจ'])
    # Runtime gets search rules only, not witness IDs or future raw titles.
    prior={k:matrix[k] for k in ('version','mode','feed_sha256','owner_authorization','rules')}
    prior['source_matrix_sha256']=hashlib.sha256((DEST/'matrix.json').read_bytes()).hexdigest()
    prior['rows']=[{'id':x['id'],'label':x['label']} for x in matrix['rows']]
    prior['columns']=[{'id':x['id'],'label':x['label']} for x in matrix['columns']]
    prior['lenses']=[{**{k:l[k] for k in ('lens_id','row','column','writer_question','relationship_kind','state',
                                      'relationship_hypothesis','affected_parties','why_newsworthy')},
                     'fact_patterns':[{k:g[k] for k in g if k!='matching_record_ids'} for g in l['fact_patterns']]}
                    for l in tracks if l['development_evidence_ready']]
    arena.save(DEST/'runtime-prior.json',prior)
    arena.save(DEST/'coverage.json',matrix['coverage'])
    with (DEST/'relationship-table.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['lens_id','เรื่อง','ด้านที่เชื่อม','ผู้เกี่ยวข้อง','สมมุติฐานความสัมพันธ์','คำถามให้บก.',
                         'พาดหัวตัวอย่างแต่ละกลุ่ม','จำนวนกลุ่ม','มีหลักฐานครบตามกฎ','ผลคุณภาพ'])
        for t in tracks:
            examples=' | '.join(g['role']+': '+(ids[g['matching_record_ids'][0]]['title'] if g['matching_record_ids'] else 'ยังไม่มีหลักฐาน') for g in t['fact_patterns'])
            writer.writerow([t['lens_id'],t['row'],t['column'],t['affected_parties'],t['relationship_hypothesis'],
                             t['writer_question'],examples,len(t['fact_patterns']),t['development_evidence_ready'],'ยังไม่ตรวจ'])
    with (DEST/'unmapped-headlines.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f); writer.writerow(['พาดหัวต้นทาง','จำนวนrawrecords','record_ids'])
        unmapped={}
        for r in rows:
            if r['record_id'] not in covered:
                unmapped.setdefault(canonical(r['title']),[]).append(r)
        for members in sorted(unmapped.values(),key=lambda xs:(-len(xs),xs[0]['title'])):
            writer.writerow([members[0]['title'],len(members),'|'.join(x['record_id'] for x in members)])
    print(json.dumps({'path':str(DEST),'raw_records':len(rows),'rows':len(row_defs),'columns':len(col_defs),'cells':len(cells),
                     'nonempty_cells':sum(c['unique_titles']>0 for c in cells),'editorial_lenses':len(tracks),
                     'lenses_with_distinct_ids':sum(t['development_evidence_ready'] for t in tracks),
                     'map_sha256':hashlib.sha256((DEST/'matrix.json').read_bytes()).hexdigest()},ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',type=int,default=1)
    build(parser.parse_args().version)
