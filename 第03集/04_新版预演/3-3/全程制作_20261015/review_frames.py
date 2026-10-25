from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;src=P/'内部粗剪帧_v05';dst=P/'全场连续帧审核';dst.mkdir(exist_ok=True)
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
def board(name,frames,w=320,cols=4):
    h=round(w*270/480);line=23;out=Image.new('RGB',(cols*w,((len(frames)+cols-1)//cols)*(h+line)),(25,25,28));d=ImageDraw.Draw(out)
    for i,f in enumerate(frames):
        x=i%cols*w;y=i//cols*(h+line);out.paste(Image.open(src/('f_%04d.jpg'%f)).resize((w,h)),(x,y));r=next(r for r in rows if r['start']<=f<=r['end']);d.text((x+4,y+h+2),'%02d f%04d %.2fs'%(r['id'],f,(f-1)/24),font=font,fill='white')
    out.save(dst/(name+'.jpg'),quality=90)
fs=list(range(1,4327,48))
for i in range(4):board('全场每2秒_%d'%(i+1),fs[i*24:(i+1)*24])
board('第一轮与三处命中_每2帧',list(range(R[30]['start'],R[33]['end']+1,2))+list(range(R[36]['start'],R[38]['end']+1,2)),w=240,cols=6)
board('冲入拥抱_每2帧',list(range(R[49]['start'],R[53]['end']+1,2)),w=240,cols=6)
board('拥抱恢复_每12帧',list(range(R[53]['start'],R[60]['end']+1,12)),w=320,cols=4)
board('前门进退_每8帧',list(range(R[16]['start'],R[17]['end']+1,8))+list(range(R[23]['start'],R[23]['end']+1,8)),w=320,cols=4)
board('托脸承诺',[(R[i]['start']+R[i]['end'])//2 for i in [65,66,67,68]],w=320,cols=4)
print('Reviewed-frame boards generated')
