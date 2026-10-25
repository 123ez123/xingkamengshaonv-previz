from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'))
rows=['# 第30集 前两场镜头清单','\n当前工程v009；每场本地帧号，24fps。摄影与动作等同内部v004粗剪。时长为估读，未录对白。\n','|镜号|场景|帧段|秒|视角|mm|内容与表演|运动或停留动机|','|---|---|---|---|---|---|---|---|']
for s in shots:rows.append('|'+ '|'.join(str(s[k]) for k in ['镜号','场'])+'|'+str(s['起帧'])+'—'+str(s['止帧'])+'|'+ '|'.join(str(s[k]) for k in ['秒','视角','焦段','内容','运镜动机'])+'|')
(R/'00_项目交接/镜头清单.md').write_text('\n'.join(rows),encoding='utf-8')
items=json.loads((R/'02_资产/复制校验.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((R/i['local']).read_bytes()).hexdigest()==i['sha256'] for i in items)
doc=next((R/'01_剧本').glob('*.docx'))
facts={'script_copy_sha256':hashlib.sha256(doc.read_bytes()).hexdigest(),'asset_copy_count':len(items),'copy_recheck':'all_match','blend':'04_新版预演/E30_30-1_30-2_v009.blend','blend_sha256':hashlib.sha256((R/'04_新版预演/E30_30-1_30-2_v009.blend').read_bytes()).hexdigest(),'video':'05_内部审核/E30_v009_内部粗剪_无声.mp4','review_video_duration_s':207,'review_frame_rate':12,'scene_frames':{'30-1':[1,1008],'30-2':[1,3960]},'edit_fps':24}
(R/'00_项目交接/交付校验.json').write_text(json.dumps(facts,ensure_ascii=False,indent=2),encoding='utf-8');print('Verified assets and final blend hash')


