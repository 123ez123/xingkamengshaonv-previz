from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
P=Path(__file__).resolve().parent;src=P/'内部粗剪帧_v04';dst=P/'连续帧审核_v04';dst.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
rows=json.loads((P/'新版镜头表.json').read_text(encoding='utf-8'))
def board(name,frames,cols=4,w=320):
    height=round(w*270/480);line=28;count=(len(frames)+cols-1)//cols
    out=Image.new('RGB',(cols*w,count*(height+line)),(24,25,29));d=ImageDraw.Draw(out)
    for i,f in enumerate(frames):
        x=(i%cols)*w;y=(i//cols)*(height+line)
        out.paste(Image.open(src/('f_%04d.jpg'%f)).resize((w,height)),(x,y))
        row=next(r for r in rows if r['start']<=f<=r['end'])
        d.text((x+6,y+height+3),'%02d  f%04d  %.2fs'%(row['id'],f,(f-1)/24),font=font,fill='white')
    out.save(dst/(name+'.jpg'),quality=90)
frames=list(range(1,1345,12))
for i in range(4):board('全场_%d'%(i+1),frames[i*28:(i+1)*28])
board('劝阻与收手_每8帧',list(range(133,277,8)),cols=3,w=400)
board('攻击躲闪_每3帧',list(range(793,901,3)),cols=6,w=240)
board('拉门回望_每6帧',list(range(1217,1345,6)),cols=4,w=320)
