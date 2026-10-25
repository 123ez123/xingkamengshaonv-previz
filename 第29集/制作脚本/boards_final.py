from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,sys,math
EP=Path(__file__).resolve().parents[1];ver=sys.argv[1];mode=sys.argv[2] if len(sys.argv)>2 else 'boards';REV=EP/'06_输出/审核材料';src=REV/(ver+'_'+mode);dst=REV/(ver+'_图板');dst.mkdir(exist_ok=True)
rows=json.loads((EP/'04_新版预演'/('镜头表_'+ver+'.json')).read_text(encoding='utf-8'));font=ImageFont.truetype(str(EP/'02_资产/字体/msyh.ttc'),16)
if mode=='boards':
    for k in range(0,len(rows),5):
        batch=rows[k:k+5];out=Image.new('RGB',(1440,298*len(batch)),(22,23,26));d=ImageDraw.Draw(out)
        for y,r in enumerate(batch):
            for x,f in enumerate([r['start'],(r['start']+r['end'])//2,r['end']]):
                p=src/('f_%05d.jpg'%f)
                if not p.exists():continue
                im=Image.open(p);im=im.resize((480,270));out.paste(im,(x*480,y*298+28));d.text((x*480+4,y*298+3),'%03d %s f%d'%(r['id'],r['title'][:15],f),font=font,fill='white')
        out.save(dst/('%03d-%03d.jpg'%(batch[0]['id'],batch[-1]['id'])),quality=91)
else:
    files=sorted(src.glob('*.jpg'))
    for k in range(0,len(files),9):
        out=Image.new('RGB',(1440,298*math.ceil(len(files[k:k+9])/3)),(22,23,26));d=ImageDraw.Draw(out)
        for j,p in enumerate(files[k:k+9]):
            f=int(p.stem.split('_')[1]);r=next(r for r in rows if r['start']<=f<=r['end']);x=j%3*480;y=j//3*298;out.paste(Image.open(p).resize((480,270)),(x,y+28));d.text((x+4,y+3),'%03d %s'%(r['id'],r['title'][:20]),font=font,fill='white')
        out.save(dst/('Eevee_%02d.jpg'%(k//9+1)),quality=92)
print('BOARDS_READY',ver,mode)
