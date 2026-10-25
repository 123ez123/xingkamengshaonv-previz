from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math,sys
EP=Path(__file__).resolve().parents[1];REVIEW=EP/'06_输出/审核材料';rows=json.loads((EP/'04_新版预演/镜头表.json').read_text(encoding='utf-8'))
font=ImageFont.truetype(str(EP/'02_资产/字体/msyh.ttc'),17)
version=sys.argv[1] if len(sys.argv)>1 else 'v06'
src=REVIEW/('逐镜起中末_'+version+'_Workbench');dst=REVIEW/('逐镜审核图板_'+version);dst.mkdir(exist_ok=True)
for group in range(math.ceil(len(rows)/6)):
    batch=rows[group*6:group*6+6];o=Image.new('RGB',(1200,len(batch)*253),(22,24,28));draw=ImageDraw.Draw(o)
    for j,r in enumerate(batch):
        for c,f in enumerate([r['start'],(r['start']+r['end'])//2,r['end']]):
            im=Image.open(src/('f_%05d.jpg'%f));im.thumbnail((400,225));o.paste(im,(c*400,j*253+28));draw.text((c*400+3,j*253+3),'%02d %s f%d'%(r['id'],r['title'][:17],f),font=font,fill='white')
    o.save(dst/('镜%02d-%02d.jpg'%(batch[0]['id'],batch[-1]['id'])),quality=91)
eevee=sorted((REVIEW/('关键Eevee_'+version)).glob('*.jpg'))
for group in range(math.ceil(len(eevee)/9)):
    batch=eevee[group*9:group*9+9];o=Image.new('RGB',(1440,math.ceil(len(batch)/3)*298),(22,24,28));draw=ImageDraw.Draw(o)
    for j,path in enumerate(batch):
        f=int(path.stem.split('_')[1]);r=next(r for r in rows if r['start']<=f<=r['end']);im=Image.open(path);im.thumbnail((480,270));x=j%3*480;y=j//3*298;o.paste(im,(x,y+28));draw.text((x+3,y+3),'%02d %s'%(r['id'],r['title'][:20]),font=font,fill='white')
    o.save(REVIEW/('Eevee图板_'+version+'_%d.jpg'%(group+1)),quality=92)
print('FINAL_BOARDS',14,'EEVEE_FRAMES',len(eevee))
