from pathlib import Path
import json,shutil,hashlib
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;EP=P.parents[2];V=Path('V:/TG真人剧/资产清单/集数资产/第3集');A=EP/'02_资产'
items=[
('桃子_校服','角色/桃子/桃子模卡.png','角色/桃子/桃子模卡.png'),
('桃子_变身','角色/桃子变身装/桃子变身装.png','角色/桃子/桃子变身装.png'),
('严诺一_变身衣装','角色/严诺一变身装/严诺一变身装.png','角色/严诺一/严诺一变身装.png'),
('水仙花精灵','角色/水仙花精灵/水仙花模卡.png','角色/水仙花精灵/水仙花模卡.png'),
('风铃草精灵','角色/风铃草精灵/风铃草精灵.png','角色/风铃草精灵/风铃草精灵.png'),
('粉桃','角色/吉卜星愿狐粉桃/吉卜星愿狐粉桃整合图.png','角色/粉桃/吉卜星愿狐粉桃整合图.png'),
('男生A','角色/男生ABC/同学A/同学A.jpg','角色/男生A/同学A.jpg'),
('男生B','角色/男生ABC/同学B/同学B.png','角色/男生B/同学B.png'),
('男生C','角色/男生ABC/同学C/同学C.png','角色/男生C/同学C.png'),
('答案之书_粉色','道具/答案之书粉色.png','道具/答案之书粉色.png'),
('护花铜铃_三视图','道具/铜铃三视图.png','道具/铜铃三视图.png'),
('护花铜铃_召唤','道具/03-虚拟形态铜铃（攻击召唤）.png','道具/03-虚拟形态铜铃（攻击召唤）.png'),
('桃子持物_待核对是否麦克风','道具/桃子的星卡棒.jpg','道具/桃子的星卡棒.jpg')]
report=[]
for tag,a,b in items:
 src=V/a;dst=A/b;dst.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256(src.read_bytes()).hexdigest()
 if dst.exists() and hashlib.sha256(dst.read_bytes()).hexdigest()!=h:raise RuntimeError('保留已有不同文件，停止覆盖：'+str(dst))
 if not dst.exists():shutil.copy2(src,dst)
 assert hashlib.sha256(dst.read_bytes()).hexdigest()==h
 report.append(dict(tag=tag,source=str(src),target=str(dst),sha256=h))
(P/'本场角色与道具补齐核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
for page in range(0,len(report),6):
 subset=report[page:page+6];board=Image.new('RGB',(1200,1200),(35,35,35));dr=ImageDraw.Draw(board)
 for k,r in enumerate(subset):
  pic=Image.open(r['target']).convert('RGB');pic.thumbnail((392,552));x=k%3*400;y=k//3*600;board.paste(pic,(x+(400-pic.width)//2,y+40));dr.text((x+4,y+5),r['tag'],font=font,fill='white')
 board.save(P/('本场补齐资产核对_%d.jpg'%(page//6+1)),quality=93)
print('SCENE_ASSETS_COPIED',len(report))
