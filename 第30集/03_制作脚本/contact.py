from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];ver=sys.argv[1] if len(sys.argv)>1 else 'v001'
manifest=R/('00_项目交接/镜头清单_'+ver+'.json');manifest=manifest if manifest.exists() else R/'00_项目交接/镜头清单.json'
shots=json.loads(manifest.read_text(encoding='utf-8'))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
for page in range((len(shots)+4)//5):
 im=Image.new('RGB',(1200,1250),'#efefef');d=ImageDraw.Draw(im)
 for j,s in enumerate(shots[page*5:(page+1)*5]):
  for k,label in enumerate(['a','m','z']):
   p=R/f'05_内部审核/{ver}_代表帧'/(s['镜号']+'_'+label+'.png')
   if not p.exists():continue
   f=Image.open(p).convert('RGB');f.thumbnail((400,225));im.paste(f,(k*400,j*250))
  d.text((3,j*250+226),s['镜号']+' '+s['内容'][:55],font=font,fill='black')
 im.save(R/f'05_内部审核/{ver}_镜头检查_{page+1:02}.jpg')

