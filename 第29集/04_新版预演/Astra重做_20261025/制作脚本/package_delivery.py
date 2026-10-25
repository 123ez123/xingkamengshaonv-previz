from pathlib import Path
import json,shutil,subprocess,hashlib,csv,sys
ROOT=Path(__file__).resolve().parents[1];EP=ROOT.parents[1];ASSET=EP/'02_资产/Astra重做_20261025';OUT=EP/'06_输出/Astra重做_20261025'
shots=json.loads((ROOT/'镜头表_交付.json').read_text(encoding='utf8'));dialogs=json.loads((ROOT/'对白时间表.json').read_text(encoding='utf8'));segments=json.loads((ROOT/'分段计划.json').read_text(encoding='utf8'))
manifest=json.loads((ASSET/'迁移核验.json').read_text(encoding='utf8'))
refs={Path(x['local']).name:x for x in manifest};params=json.loads((ASSET/'角色参数.json').read_text(encoding='utf8'))
mapping={'桃子':'桃子变身装.png','欧阳雪':'欧阳雪模卡.png','严诺一':'严诺一变身装.png','君子兰精灵':'君子兰精灵.jpg','冰麒麟':'冰麒麟.jpg','幽冥精灵':'幽冥精灵.jpg','玄舞精灵':'玄舞精灵.jpg','AI精灵':'Ai精灵模卡.png','信号精灵':'信号精灵.jpg','热搜精灵':'热搜精灵.jpg','苍冥夜':'苍冥夜.jpg','粉桃':'吉卜星愿狐粉桃.png','冰果':'吉卜星愿狐冰果.png','紫珞':'吉卜星愿狐紫珞.png'}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p):
 return json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames,duration','-of','json',str(p)],check=True,capture_output=True,text=True).stdout)['streams'][0]
def tc(sec):return f'{int(sec)//60:02}:{sec%60:06.3f}'
results=[];dialog_ids=[]
for seg in segments:
 code=seg['编号'];a=seg['开始秒'];b=seg['结束秒'];p=OUT/f'{code}_{seg["主题"]}';p.mkdir(parents=True,exist_ok=True)
 school=int(code[1:]) not in [9];street=int(code[1:]) in [1,8,9];screen=b>100
 chars=list(mapping) if school else ['桃子','欧阳雪','严诺一']
 if code=='P08':chars=['桃子','欧阳雪','严诺一','粉桃']
 used=[mapping[k] for k in chars]
 if school:used+=['夜晚的操场2.jpg','操场.png']
 if street:used+=['步行街.png']
 if screen:used+=['舞台.jpg']
 if school and int(code[1:]) in [1,2,4,11,12,13,14]:used+=['君子兰长剑.jpeg','05-冰弓箭.png','01-幽冥长枪.jpeg']
 amap=[]
 for filename in sorted(set(used)):
  rec=refs[filename];src=ASSET/rec['local'];dst=p/'资产'/filename;dst.parent.mkdir(exist_ok=True);shutil.copy2(src,dst);assert digest(dst)==rec['sha256']
  identity=next((k for k,v in mapping.items() if v==filename),filename.rsplit('.',1)[0]);amap.append({'本地标签':'@'+identity,'副本':str(dst.relative_to(p)),'SHA256':rec['sha256'],'状态':'本地映射，未平台点选','源记录':rec['source']})
 if school:
  for filename in ['冰鉴精灵.png','冰鉴精灵动作.png','08-冰箭卡牌.png','贺岁花精灵.png']:
   rec=refs[filename];src=ASSET/rec['local'];dst=p/'候选_勿自动绑定'/filename;dst.parent.mkdir(exist_ok=True);shutil.copy2(src,dst);assert digest(dst)==rec['sha256']
 rows=[x for x in shots if x['开始秒']>=a and x['结束秒']<=b]
 ds=[x for x in dialogs if a<=x['开始秒']<b]
 for d in ds:assert d['结束秒']<=b+.04;dialog_ids.append(d['id'])
 colorlines=[]
 for name,v in params.items():
  if name in chars or school:colorlines.append(f'{name}：身份色RGB {v["color"]}，身高{v["h"]}m'+('，脚底悬浮0.30m' if v['kind']=='fairy' else ''))
 text=['第29集 '+code+'｜'+seg['主题'],f'本段 {b-a:.3f}秒；全局 {tc(a)}—{tc(b)}，24fps。所有下述时间均是本段本地时间。','',
 '【参考职责】@预演参考 管运镜、构图、视线、走位、接触、光线时机与剪辑节奏。纯色白模只作身份和动作占位，替换成完整自然的人物，不复制几何外形、机械关节、无表情代理或皮肤颜色。外形与服装以本文件夹正式资产副本为准。所有@标签仅是本地映射；未在任何平台上传或点选。','',
 '【比例与身份】三主角约1.60m；人形精灵约1.55m、脚离地0.30m，冰麒麟为人形；萌宠0.20m，肩位随所属主角。'+('\n'+'\n'.join(colorlines)),'',
 '【连续表演与摄影】']
 for x in rows:text.append(f'{tc(x["开始秒"]-a)}—{tc(x["结束秒"]-a)}｜镜{x["镜号"]}｜{x["视角与动机"]}。沿参考运动与停留，人物有真实呼吸、重心和动作惯性；自然补足眼神、痛楚、犹疑、倾听及回应，不另创机位或任意延长攻击。')
 text+=['','【逐句对白，原文保留】']
 for d in ds:text.append(f'{tc(d["开始秒"]-a)}—{tc(d["结束秒"]-a)} {d["说话人"]}：{d["原文"]}')
 if not ds:text.append('本段无新对白。歌舞和动作按参考连续，不自编台词或歌曲歌词。')
 text+=['','【场面约束】',
 '普通人只见屏幕与歌声，直播为匿名虚拟舞台：遮住真实校徽、面部特征及真实精灵形态，画内保留“作者声明：本视频由AI生成”。金光剥雾和城市点线面属于星卡师主观感知；不能画成路人也看见现实金光。只覆盖公共屏、正在观看的直播、主动打开的推送入口；入口面向主动搜索者。',
 '守护线与表演线保持参考空间，幽冥持中式黑缨枪；君子兰长剑、冰箭弓箭不遮住情绪主脸。萌宠保持20cm体量，最终接近、额头相抵、闭眼、耳尾微动及三色星光完整连贯，不被主角手臂遮挡。',
 '歌舞参考仅规定拍点、队形与重心。正式歌曲尚未提供；审核片中的声音是临时节奏参考，不是正式演唱。自然补足细节，不能通过提示词改写已拍的因果和对白。',
 '真人奇幻剧质感；按正式图恢复面部、服饰、衣发、完整肢体和自然表演。保留实际镜头中的景深与夜景可读性。不要添加字幕、镜号、UI、水印；剧情内AI声明及热搜页面文字除外。','',
 '【本地资产映射】']
 text += [f'{x["本地标签"]} → {x["副本"]}' for x in amap]
 text+=['','【缺项与候选】']
 if school:text+=['冰箭正式身份映射待确认：冰鉴模卡、拉弓动作和名为冰箭的卡牌视觉一致，但卡牌画内仍写冰鉴。不得自行改名当作已确认。','炮仗花正式图待确认：贺岁花只有候选身份，不能自动替代炮仗花。']
 text+=['指定手机、录音机、麦克风设计未提供，白模只示意功能。路人、超市和天桥未见指定正式图；有这些画面时保留本段缺项，不用已有人物代替。正式歌曲/完整舞蹈未提供。']
 (p/'生成提示词.txt').write_text('\n'.join(text),encoding='utf8')
 (p/'本地素材映射.json').write_text(json.dumps(amap,ensure_ascii=False,indent=2),encoding='utf8')
 (p/'缺失与候选说明.txt').write_text('\n'.join(text[text.index('【缺项与候选】')+1:]),encoding='utf8')
 continuity={'segment':code,'global_seconds':[a,b],'global_frames':[round(a*24)+1,round(b*24)],'local_frames':[1,round((b-a)*24)],'overlap_frames':0,'对白':[{**d,'本地开始秒':d['开始秒']-a,'本地结束秒':d['结束秒']-a} for d in ds],'镜头':rows,'说明':'前后段无重叠、无缺帧；按前段末状态续演，不重演前段动作。实际首尾状态见连戏采样JSON。'}
 (p/'本地时码与连戏.json').write_text(json.dumps(continuity,ensure_ascii=False,indent=2),encoding='utf8')
 if '--docs-only' not in sys.argv:
  for name,source,audio in [('预演参考_无声.mp4',OUT/'完整预演_无声.mp4',False),('审核视频_临时对白.mp4',OUT/'完整审核_临时对白.mp4',True)]:
   dst=p/name
   if not dst.exists() or (code=='P12' and '--refresh-P12' in sys.argv):
    cmd=['ffmpeg','-v','error','-y','-ss',str(a),'-i',str(source),'-t',str(b-a),'-c:v','libx264','-preset','fast','-threads','4','-crf','18','-pix_fmt','yuv420p','-r','24']
    cmd+=['-c:a','aac','-b:a','160k'] if audio else ['-an'];cmd+=['-movflags','+faststart',str(dst)];subprocess.run(cmd,check=True)
   info=probe(dst);assert int(info['width'])==1280 and int(info['height'])==720 and info['r_frame_rate']=='24/1';assert abs(float(info['duration'])-(b-a))<.05
   subprocess.run(['ffmpeg','-v','error','-i',str(dst),'-f','null','-'],check=True)
  for frame,label in [(round(a*24)+1,'首帧'),(round(b*24),'尾帧')]:
   src=ROOT/'审核/final'/f'{frame:06}.jpg'
   if src.exists():shutil.copy2(src,p/f'{label}.jpg')
  results.append({'编号':code,'duration':b-a,'frames':round((b-a)*24),'assets':len(amap),'video':probe(p/'预演参考_无声.mp4'),'hash':digest(p/'预演参考_无声.mp4')})
assert len(dialog_ids)==24 and len(set(dialog_ids))==24
(OUT/'交付核验.json').write_text(json.dumps({'segments':results,'dialogue_unique_count':24,'total_duration':308,'uploaded':False,'platform_bound':False},ensure_ascii=False,indent=2),encoding='utf8')
with (ROOT/'镜头与对白表.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cols=list(shots[0])+['跨镜对白'];w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
 for sh in shots:w.writerow({**sh,'跨镜对白':' | '.join(f'{d["说话人"]}：{d["原文"]}' for d in dialogs if d['开始秒']<sh['结束秒'] and d['结束秒']>sh['开始秒'])})
print('Packaged',len(segments),'segments',len(dialog_ids),'unique dialogues')
