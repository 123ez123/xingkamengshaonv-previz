from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];D=R/'02_资产/声音/v012';D.mkdir(parents=True,exist_ok=True)
shots=json.loads((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'));by={s['镜号']:s for s in shots}
lines=[
('01_03','精灵A','Microsoft Yaoyao',0,'原来有人类星卡师为守护我们，努力跟黑暗力量战斗。'),
('01_04','精灵B','Microsoft Huihui',0,'人类竟然会为了保护精灵世界而愿意牺牲自己？'),
('01_05','精灵C','Microsoft Yaoyao',0,'居然有人类在危险关头时选择守护我们的世界。'),
('01_06','精灵A','Microsoft Yaoyao',1,'我们也出一份力吧！'),
('01_07','精灵B','Microsoft Huihui',1,'好啊！'),
('01_09','森木宇','Microsoft Kangkang',0,'竟然能得到精灵们的祝福。'),
('02_15','桃子','Microsoft Yaoyao',1,'我感觉全身充满力量。'),
('02_16','严诺一','Microsoft Huihui',1,'我也是。'),
('02_17','欧阳雪','Microsoft Huihui',0,'我们变得更强了。'),
('02_19','森木宇','Microsoft Kangkang',0,'那是精灵世界的精灵们为了感谢你们的守护，送给你们的祝福。'),
('02_20','桃子','Microsoft Yaoyao',1,'师父。'),
('02_20','欧阳雪','Microsoft Huihui',1,'师父。'),
('02_20','严诺一','Microsoft Huihui',0,'师父。'),
('02_21','苍冥夜','Microsoft Kangkang',1,'我绝不要功亏一篑！你们都给我消失！'),
('02_27','桃子','Microsoft Yaoyao',0,'应该消失的是你。花语净化力之精灵的祝福——'),
('02_31','桃子','Microsoft Yaoyao',0,'师父。我违反禁令，在人类面前当众变身，还被全网直播。上次您说过，再犯一次，星手链没收，不能再当星卡师。'),
('02_33','森木宇','Microsoft Kangkang',0,'你们三个都愿意一起承担责任？'),
('02_34','欧阳雪','Microsoft Huihui',0,'不是一起承担责任——是我们本来就是一起的。'),
('02_35','严诺一','Microsoft Huihui',0,'动用梦境卷轴是我们三个人共同决定，造成的后果也该一起弥补。'),
('02_36','森木宇','Microsoft Kangkang',0,'你们的星手链不会被没收，你们已经用行动证明，星卡师的使命正是守护精灵世界与人类世界之间的平衡。'),
('02_38','森木宇','Microsoft Kangkang',0,'那首歌还挺好听的，记得下载个文件给我。')]
records=[]
for i,(code,role,voice,rate,text) in enumerate(lines,1):
 s=by[code];end=by.get(code+'C',s)['止帧'];a=(s['起帧']-1)/24;b=end/24
 records.append({'id':f'D{i:02d}','scene':s['场'],'shot':code,'role':role,'voice':voice,'rate':rate,'text':text,'spoken_text':text.replace('——','，'),'frame_start':s['起帧'],'frame_end':end,'start':a,'end':b,'window':b-a,'raw':str(D/f'D{i:02d}_{role}_raw.wav'),'output':str(D/f'D{i:02d}_{role}.wav'),'status':'临时合成对白，非正式选角'})
(D/'对白原文与合成清单.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');print('DIALOGUE_FILES',len(records))
