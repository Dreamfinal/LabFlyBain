"""Plot the shared news matrix with Pillow; run with bundled artifact Python."""
import json
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WORKSPACE = Path(r'C:\Users\Topkisser\Desktop\Top_Team4_ZeroFootprint_DesktopBridge_v2\workspaces\LabFlyBain-72eb84f3ee')
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--version',type=int,default=1)
DEST = WORKSPACE/f'artifacts/news-matrix-v{parser.parse_args().version}'
data = json.loads((DEST/'matrix.json').read_text(encoding='utf-8'))
font_path = 'C:/Windows/Fonts/tahoma.ttf'
font = lambda n: ImageFont.truetype(font_path,n)
image = Image.new('RGB',(1550,1040),'#f7f8fa')
draw = ImageDraw.Draw(image)
draw.text((40,25),'โพยจับความสัมพันธ์จากข่าว 686 ชิ้น',font=font(38),fill='#183047')
draw.text((40,86),'ตัวเลข = พาดหัวไม่ซ้ำที่พบเรื่องและประเด็นร่วมกัน • ยังไม่ใช่จำนวนมุมข่าวที่ผ่าน',font=font(25),fill='#445366')
left,top,cw,rh = 345,165,96,62
short = ['งบ','หุ้น','ลูกค้า','ผลิต','กฎ','เทค','พันธมิตร','งาน','เชื่อมั่น','ข้อมูล','ประเทศ','สื่อ']
for i,label in enumerate(short):
    draw.text((left+i*cw+cw/2,top-40),label,anchor='mm',font=font(22),fill='#23364b')
maximum = max(c['unique_titles'] for c in data['cells'])
for ri,row in enumerate(data['rows']):
    y=top+ri*rh
    draw.text((35,y+rh/2),row['label'],anchor='lm',font=font(25),fill='#23364b')
    for ci,col in enumerate(data['columns']):
        cell = next(c for c in data['cells'] if c['row']==row['id'] and c['column']==col['id'])
        count=cell['unique_titles']
        ratio=(count/maximum)**0.5 if count else 0
        color=tuple(int(a+(b-a)*ratio) for a,b in zip((235,239,242),(27,112,151)))
        x=left+ci*cw
        draw.rectangle((x+2,y+2,x+cw-2,y+rh-2),fill=color)
        draw.text((x+cw/2,y+rh/2),str(count) if count else '—',anchor='mm',font=font(27),fill='#ffffff' if ratio>.55 else '#23435a')
legend_y=top+10*rh+28
for i,col in enumerate(data['columns']):
    x=40+(i%3)*490
    y=legend_y+(i//3)*34
    draw.text((x,y),short[i]+' = '+col['label'],font=font(22),fill='#445366')
draw.text((40,1000),'ช่องว่าง = ยังไม่พบพาดหัวรองรับในชุดนี้ | มุมต้องมีเหตุการณ์ต่างกันและคำถามเฉพาะก่อนส่ง บก.',font=font(23),fill='#23364b')
image.save(DEST/'matrix.png')
print(DEST/'matrix.png')
