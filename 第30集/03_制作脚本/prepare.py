from pathlib import Path
import zipfile,xml.etree.ElementTree as ET,hashlib,shutil,json
from PIL import Image,ImageOps,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
SRC=Path(r'E:\真人剧文件夹目录\00_项目管理\03_剧本\AI标识-《星卡梦少女真人剧》_集数剧本（定稿）_260811\星卡梦少女真人剧30（导演最终稿）改1.docx')
ASSET=Path(r'V:\TG真人剧\资产清单\集数资产\第30集')
for folder in ['00_项目交接','01_剧本','02_资产','04_新版预演','05_内部审核']:(ROOT/folder).mkdir(parents=True,exist_ok=True)
ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
r=ET.fromstring(zipfile.ZipFile(SRC).read('word/document.xml'))
paras=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in r.findall('.//w:body/w:p',ns)]
text='\n'.join(paras); selected=text[text.index('30-1'):text.index('30-3')]
(ROOT/'01_剧本/30-1及30-2_原文.txt').write_text(selected,encoding='utf-8')
shutil.copy2(SRC,ROOT/'01_剧本'/SRC.name)
files=[p for p in ASSET.rglob('*') if p.suffix.lower() in ['.png','.jpg','.jpeg','.webp'] and (p.parent.name in ['角色','场景'] or any(s in str(p.relative_to(ASSET)) for s in ['精灵世界','操场','变身装','精灵\\','吉卜星愿狐粉桃\\吉卜星愿狐粉桃.png','吉卜星愿狐冰果\\吉卜星愿狐冰果.png','吉卜星愿狐紫珞\\吉卜星愿狐紫珞.png']) or p.name in ['桃子的星卡棒.jpg','欧阳雪星卡棒.png','严诺一星卡棒三视图.png','06-桃子星卡链.png','12-欧阳雪星卡链.png','13-严诺一星卡链.png','01-幽冥长枪.jpeg','02-流星锁链.png','05-冰弓箭.png','君子兰.png'])]
# Inspect source images before choosing final local bindings.
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
for page in range((len(files)+19)//20):
 sheet=Image.new('RGB',(1400,1100),'#eeeeee');d=ImageDraw.Draw(sheet)
 for j,p in enumerate(files[page*20:(page+1)*20]):
  x=(j%5)*280;y=(j//5)*275
  im=Image.open(p).convert('RGB');im.thumbnail((270,225));sheet.paste(im,(x+(270-im.width)//2,y))
  lab=f'{page*20+j:02} '+str(p.relative_to(ASSET))
  d.text((x+3,y+228),lab[:20],font=font,fill='black');d.text((x+3,y+250),lab[20:40],font=font,fill='black')
 sheet.save(ROOT/f'05_内部审核/素材核对_{page+1}.jpg')
(ROOT/'05_内部审核/source_inventory.json').write_text(json.dumps([str(p) for p in files],ensure_ascii=False,indent=2),encoding='utf-8')
print('Selected scenes chars:',len(selected),'source images for inspection:',len(files),'sheets:',(len(files)+19)//20)

