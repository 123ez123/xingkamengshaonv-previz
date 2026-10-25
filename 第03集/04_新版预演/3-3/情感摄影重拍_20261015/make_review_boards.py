import json,math,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14);tiny=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',12)
version=sys.argv[1] if len(sys.argv)>1 else 'v01';src=P/('逐机位截图_'+version);out=P/('逐机位审核板_'+version);out.mkdir(exist_ok=True)
for j in range(0,len(rows),6):
 subset=rows[j:j+6];board=Image.new('RGB',(960,len(subset)*211),(25,25,25));dr=ImageDraw.Draw(board)
 if any(not (src/('%02d_%04d.jpg'%(r['id'],f))).exists() for r in subset for f in [r['start'],(r['start']+r['end'])//2,r['end']]):continue
 for k,r in enumerate(subset):
  fs=[r['start'],(r['start']+r['end'])//2,r['end']]
  for col,f in enumerate(fs):
   im=Image.open(src/('%02d_%04d.jpg'%(r['id'],f))).convert('RGB');im.thumbnail((320,180));board.paste(im,(320*col,k*211+31));dr.text((320*col+2,k*211+15),['起','中','末'][col]+' f'+str(f),fill='white',font=tiny)
  dr.text((3,k*211),('%02d '%r['id'])+r['title'],fill=(255,220,120),font=font)
 board.save(out/('机位_%02d-%02d.jpg'%(subset[0]['id'],subset[-1]['id'])),quality=90)
orb=next(r for r in rows if r['kind']=='orbit');fs=sorted({orb['start']+round((orb['end']-orb['start'])*k/12) for k in range(13)})
if any(not (src/('%02d_%04d.jpg'%(orb['id'],f))).exists() for f in fs):print('PARTIAL_BOARDS');sys.exit(0)
board=Image.new('RGB',(960,4*201),(25,25,25));dr=ImageDraw.Draw(board)
for k,f in enumerate(fs):
 x=(k%4)*240;y=(k//4)*201;im=Image.open(src/('%02d_%04d.jpg'%(orb['id'],f)));im.thumbnail((240,180));board.paste(im,(x,y+21));u=(f-orb['start'])/(orb['end']-orb['start']);angle=360*u*u*(3-2*u);dr.text((x+2,y+2),'f%d  约%.0f°'%(f,angle),fill='white',font=tiny)
board.save(out/'完整360环绕.jpg',quality=92)
print('BOARDS',len(list(out.glob('*.jpg'))))
