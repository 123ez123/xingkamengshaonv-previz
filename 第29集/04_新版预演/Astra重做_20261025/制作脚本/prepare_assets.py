from pathlib import Path
import shutil,hashlib,json,wave
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[3]
A=P/'02_资产'/'Astra重做_20261025'; S=Path('V:/TG真人剧/资产清单/集数资产/第29集')
refs=['场景/步行街.png','场景/舞台.jpg','场景/舞台2.png','场景/操场/操场.png','场景/操场/操场3.png','场景/操场/夜晚的操场1.jpg','场景/操场/夜晚的操场2.jpg','角色/苍冥夜.jpg','角色/AI精灵/Ai精灵模卡.png','角色/信号精灵/信号精灵.jpg','角色/热搜精灵/热搜精灵.jpg','角色/君子兰精灵/君子兰精灵.jpg','角色/幽冥精灵/幽冥精灵.jpg','角色/玄舞精灵/玄舞精灵.jpg','角色/冰麒麟精灵/冰麒麟.jpg','角色/冰鉴精灵/冰鉴精灵.png','角色/贺岁花精灵/贺岁花精灵.png','道具/08-冰箭卡牌.png','道具/冰鉴精灵动作.png','道具/05-冰弓箭.png','道具/01-幽冥长枪.jpeg','角色/桃子变身装/桃子变身装.png','角色/欧阳雪变身装/欧阳雪模卡.png','角色/严诺一变身装/严诺一变身装.png','角色/吉卜星愿狐粉桃/吉卜星愿狐粉桃.png','角色/吉卜星愿狐冰果/吉卜星愿狐冰果.png','角色/吉卜星愿狐紫珞/吉卜星愿狐紫珞.png']
manifest=[]
for rel in refs:
    src=S/rel;dst=A/'正式参考'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    assert digest(src)==digest(dst)
    manifest.append({'source':str(src),'local':str(dst.relative_to(A)),'sha256':digest(dst),'size':Image.open(dst).size})
src=S.parent/'第30集/道具/13-君子兰长剑.jpeg';dst=A/'正式参考/共享道具/君子兰长剑.jpeg';dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
manifest.append({'source':str(src),'local':str(dst.relative_to(A)),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'size':Image.open(dst).size})
shutil.copytree(P/'02_资产/声音',A/'声音',dirs_exist_ok=True)
shutil.copytree(P/'02_资产/字体',A/'字体',dirs_exist_ok=True)
shutil.copy2(P/'02_资产/角色参数.json',A/'角色参数.json')
(A/'迁移核验.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
for page in range((len(manifest)+5)//6):
    canvas=Image.new('RGB',(1440,1020),'#e6e8ec');d=ImageDraw.Draw(canvas)
    for j,m in enumerate(manifest[page*6:page*6+6]):
        im=Image.open(A/m['local']).convert('RGB');im.thumbnail((470,450));x=(j%3)*480;y=(j//3)*510
        canvas.paste(im,(x+(480-im.width)//2,y));d.text((x+6,y+454),str(page*6+j+1)+' '+Path(m['local']).name,font=font,fill='black')
    canvas.save(A/f'核图_{page+1:02}.jpg')
dur={}
for f in (A/'声音').glob('D*.wav'):
    with wave.open(str(f)) as w:dur[f.name]=round(w.getnframes()/w.getframerate(),3)
print(json.dumps(dur,ensure_ascii=False));print('assets',len(manifest))
