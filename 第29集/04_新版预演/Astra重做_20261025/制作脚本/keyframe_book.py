from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
ROOT=Path(__file__).resolve().parents[1];shots=json.loads((ROOT/'镜头表_交付.json').read_text(encoding='utf8'));out=ROOT/'审核/关键帧总览';out.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
index=[]
for i in range(0,len(shots),4):
 im=Image.new('RGB',(1200,1000),'#17212c');d=ImageDraw.Draw(im)
 for row,sh in enumerate(shots[i:i+4]):
  for col,(label,f) in enumerate([('起',sh['起帧']),('中',(sh['起帧']+sh['止帧'])//2),('末',sh['止帧'])]):
   candidates=[ROOT/'审核/v06_frames'/f'{f:06}.png',ROOT/'审核/v05_all'/f'{f:06}.png']
   p=next((p for p in candidates if p.exists()),None)
   if not p:continue
   src=Image.open(p).convert('RGB');src.resize((400,225));src.thumbnail((400,225));im.paste(src,(col*400,row*250))
   d.text((col*400+4,row*250+226),f'{sh["镜号"]}{label}｜f{f}｜{(f-1)/24:.3f}s｜{p.parent.name}',font=font,fill='white');index.append({'shot':sh['镜号'],'frame':f,'image':str(p.relative_to(ROOT))})
 im.save(out/f'页_{i//4+1:02}.jpg',quality=93)
(out/'索引.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf8');print(len(index),'frames')
