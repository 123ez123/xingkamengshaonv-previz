from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];p=R/'00_项目交接/镜头清单_v011.json';shots=json.loads(p.read_text(encoding='utf-8'))
for s in shots:
 if s['镜号'].startswith('02_31'):
  s['连续对白组']='02_31，完整原文只说一次，跨细节插入持续'
  if s['镜号']=='02_31C':s['内容']='回到桃子，继续认错并等候答复（同一段台词）'
 if s['镜号'].startswith('02_36'):
  s['连续对白组']='02_36，完整原文只说一次，跨桃子反应持续'
  if s['镜号']=='02_36C':s['内容']='回到森木宇，继续说明守护使命（同一段台词）'
p.write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')
(R/'00_项目交接/镜头清单.json').write_text(p.read_text(encoding='utf-8'),encoding='utf-8')
rows=['# 第30集 前两场镜头清单 v011','\n本场本地帧号，24fps。对白保留原文，跨插入/反应镜头连续说一次；尚未配音。原v009清单另行保留。\n','|镜号|场|帧段|秒|视角|mm|表演与信息|运动或停留动机|','|---|---|---|---|---|---|---|---|']
for s in shots:rows.append('|'+ '|'.join(str(s[k]) for k in ['镜号','场'])+'|'+str(s['起帧'])+'—'+str(s['止帧'])+'|'+ '|'.join(str(s[k]) for k in ['秒','视角','焦段','内容','运镜动机'])+'|')
(R/'00_项目交接/镜头清单.md').write_text('\n'.join(rows),encoding='utf-8')
changes=json.loads((R/'05_内部审核/v010_时间重排.json').read_text(encoding='utf-8'))['changes']
rows=['# v009 至 v011 节奏调整','\n时长并非统一倍速：对白、攻击、判断和步行分别处理。完整剧本动作节点保留。\n','|场|原镜号|旧帧段|新帧段|旧秒|新秒|','|---|---|---|---|---|---|']
for x in changes:rows.append('|'+str(x['scene'])+'|'+x['shot']+'|'+str(x['old_frames'])+'|'+str(x['new_frames'])+'|'+str(x['old_seconds'])+'|'+str(round(x['new_seconds'],3))+'|')
(R/'00_项目交接/v011_节奏前后对照.md').write_text('\n'.join(rows),encoding='utf-8')
f=R/'04_新版预演/E30_30-1_30-2_v011.blend';record={'blend':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'source':'v009最新保存文件，无普通修改标记；局部修改，非重建','scene_frames':[812,2854],'total_seconds':3666/24,'cut_count':len(shots),'sound':'无声，对白估读未带声核对'}
(R/'00_项目交接/交付校验_v011.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print('Manifest and comparison updated')
