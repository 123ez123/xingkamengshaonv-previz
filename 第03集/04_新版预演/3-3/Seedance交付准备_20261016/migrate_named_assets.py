from pathlib import Path
import csv,hashlib,json,shutil
from PIL import Image,ImageDraw,ImageFont,ImageOps
P=Path(__file__).resolve().parent;EP=P.parents[2];ROOT=EP.parent;manifest=EP/'00_项目交接/资产清单.csv'
with manifest.open(encoding='utf-8-sig',newline='') as f:rd=csv.DictReader(f);fields=rd.fieldnames;rows=list(rd)
report=[]
for r in rows:
 src=Path(r['原始来源']) if r['原始来源'] else None
 if not(src and str(src).lower().startswith('v:') and src.is_file()):continue
 dst=ROOT/r['新项目相对位置']/src.name;dst.parent.mkdir(exist_ok=True,parents=True)
 sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
 h=sha(src)
 if dst.exists():
  if sha(dst)!=h:report.append(dict(asset=r['资产'],source=str(src),target=str(dst),status='目标已存在且不同，保留用户文件，未覆盖'));continue
 else:shutil.copy2(src,dst)
 assert sha(dst)==h
 with Image.open(dst) as im:size=list(im.size)
 r['状态']='已复制并校验（2026-10-16补齐）';r['新项目相对位置']=dst.relative_to(ROOT).as_posix();r['说明']='V盘原指定正式图现可读，复制本地；SHA256一致，不作为外部运行依赖'
 report.append(dict(asset=r['资产'],source=str(src),target=str(dst),status='已复制并校验',sha256=h,size=size))
shutil.copy2(manifest,P/'补齐前资产清单.csv')
with manifest.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
(P/'六张指定原图迁移核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
valid=[r for r in report if r['status']=='已复制并校验'];board=Image.new('RGB',(1200,1220),(30,30,30));dr=ImageDraw.Draw(board);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
for k,r in enumerate(valid):
 pic=Image.open(r['target']).convert('RGB');pic.thumbnail((394,558));x=(k%3)*400;y=(k//3)*610;board.paste(pic,(x+(400-pic.width)//2,y+40));dr.text((x+6,y+5),r['asset'],font=font,fill='white')
board.save(P/'六张补齐原图_核对板.jpg',quality=92);print('NAMED_ASSETS_COPIED',len(valid))
