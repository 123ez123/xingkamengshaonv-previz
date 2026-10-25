from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
R=Path(__file__).resolve().parents[1];A=R/'审核';D=A/'动作密查';D.mkdir(exist_ok=True)
cases=[('01_第一次受击',range(129,169,3)),('02_第二次躲闪',range(681,733,4)),('03_爆炸黑场',range(1961,2001,3)),('04_信号翻腾',range(3241,3298,4)),('05_单车接触与倾倒',range(4081,4129,4)),('06_垃圾桶接触与倾倒',range(4129,4177,4)),('07_商品僵住再放下',range(4705,4825,9)),('08_防线挡下冲击',range(5977,6025,4)),('09_玄舞补缺口',range(6457,6529,6)),('10_炮仗花支撑',range(6529,6601,6)),('11_宠物接近相抵闭眼',range(6961,7129,12)),('12_耳尾与三色星光',range(7129,7201,6)),('13_舞台幕墙叠化',range(3957,3977,2))]
cases.append(('14_桃子转头避遮镜',range(5929,5977,3)))
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16);index=[]
for name,frames in cases:
 frames=list(frames)
 paths=[(A/'v07_超市修正'/f'{f:06}.jpg') if 4705<=f<=4824 else (A/'v08_垃圾桶修正'/f'{f:06}.jpg') if 4129<=f<=4176 else (A/'v09_补位镜修正'/f'{f:06}.jpg') if 6457<=f<=6528 else (A/'v10_支撑镜修正'/f'{f:06}.jpg') if 6529<=f<=6600 else (A/'final'/f'{f:06}.jpg') for f in frames]
 if name.startswith('14'):paths=[A/'v11_反应镜修正'/f'{f:06}.jpg' for f in frames]
 if not all(p.exists() for p in paths):continue
 if name.startswith('13') and not (A/'最终帧来源.json').exists():continue
 im=Image.new('RGB',(1280,212*math.ceil(len(frames)/4)),(16,22,28));draw=ImageDraw.Draw(im)
 for i,(f,p) in enumerate(zip(frames,paths)):
  x=i%4*320;y=i//4*212;pic=Image.open(p).convert('RGB').resize((320,180));im.paste(pic,(x,y));draw.text((x+4,y+182),f'{f} | {(f-1)/24:.3f}s',font=font,fill=(230,240,250))
 im.save(D/(name+'.jpg'),quality=92);index.append({'name':name,'frames':frames,'source':'v07商品补片' if name.startswith('07') else 'v08垃圾桶补片' if name.startswith('06') else 'v09补位镜' if name.startswith('09') else 'v10支援镜' if name.startswith('10') else '最终渲染帧'})
(D/'索引.json').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf8');print('ACTION_PAGES',len(index),flush=True)
