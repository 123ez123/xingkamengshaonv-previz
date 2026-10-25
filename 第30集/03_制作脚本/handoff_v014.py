from pathlib import Path
import json,hashlib,wave,datetime
import numpy as np
R=Path(__file__).resolve().parents[1];H=R/'00_项目交接';A=R/'05_内部审核';D=R/'02_资产/声音/v012'
shots=json.loads((H/'镜头清单_v014.json').read_text(encoding='utf-8'))
(H/'镜头清单.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')
head='|镜号|场|帧段|秒|视角|焦段|内容|运镜动机|\n|---|---|---|---|---|---|---|---|\n'
table=head+'\n'.join('|'+ '|'.join(str(x) for x in [s['镜号'],s['场'],f"{s['起帧']}—{s['止帧']}",s['秒'],s['视角'],s['焦段'],s['内容'],s['运镜动机']])+'|' for s in shots)+'\n'
(H/'镜头清单.md').write_text('# 第30集 v014 镜头清单\n\n'+table,encoding='utf-8')
(H/'镜头清单_v014.md').write_text('# 第30集 v014 镜头清单\n\n'+table,encoding='utf-8')
audit=json.loads((A/'v014_技术检查.json').read_text(encoding='utf-8'));lines=json.loads((D/'对白时间表_v012.json').read_text(encoding='utf-8'))
wav=D/'E30_v012_全段临时混音.wav'
with wave.open(str(wav),'rb') as w:
 audio={'duration':w.getnframes()/w.getframerate(),'sample_rate':w.getframerate(),'channels':w.getnchannels()};arr=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
audio['peak_dbfs']=float(20*np.log10(np.max(np.abs(arr))));audio['clipped_samples']=int(np.sum(np.abs(arr)>=.999))
assert len(lines)==21 and all(x['overrun']==0 for x in lines)
assert len(audit['sounds'])==26 and all(x['packed'] for x in audit['sounds'])
assert all(not x['mute'] and x['volume']==1 for x in audit['strips'])
assert all(not x['head_flags'] and not x['possible_eye_occlusions'] and not x['pet_clipping'] for x in audit['checks'])
paths=[R/'04_新版预演/E30_30-1_30-2_v014.blend',A/'E30_v014_悬浮萌宠_带声预览.mp4',D/'对白时间表_v012.json',wav]
checks={'version':'v014','created':datetime.datetime.now().isoformat(),'frames':3666,'fps':24,'duration':152.75,'audio':audio,'dialogue_count':21,'max_dialogue_overrun':max(x['overrun'] for x in lines),'packed_sounds':26,'files':[]}
for p in paths:
 assert p.exists(),p
 checks['files'].append({'path':str(p),'bytes':p.stat().st_size,'sha256':hashlib.file_digest(p.open('rb'),'sha256').hexdigest()})
(A/'交付校验_v014.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
state='''# 第30集 当前项目状态

2026年10月23日。当前工程：`04_新版预演/E30_30-1_30-2_v014.blend`。在v011节奏优化版上局部增加悬浮动态、萌宠位移表演、临时中文对白和动作声音；v011及中间版本保留，没有重跑初建脚本。剧本仍以E盘改1导演定稿及本集原文为准。

30-1：1—812帧，33.833秒。30-2：1—2854帧，118.917秒。24fps、16:9，总长152.750秒。延续v011的战斗节奏，52台相机、54个切镜点，未移动切镜标记。02_31及02_36的插入与返回仍是同一条连续台词，各说一次。

空中精灵加入不同周期和相位的整身起伏、轻微横漂与重心摆动。30-2守护精灵顶盾时依原文站稳地面，战后升至约30cm再悬浮。三宠加入警戒、冲撞缩退、祝福后错开弧跳、转向师父、认错段安静、结尾扑回各自主人的表演。共13个附加运动层，保留原调度；02_11和02_18机位配合新增动态修正遮挡及画框余量。

21条本地中文临时合成对白，含三人齐声的3条声音，另加环境、动作音效及无词旋律提示，共26个声音资源已打包，分轨可修改。用户确认“先用无词旋律作歌声位置提示”；旋律不是正式歌曲，声音不代表正式选角。声音源与时间表在`02_资产/声音/v012`，目录版本号表示首次生成来源，当前工程是v014。

带声预览：`05_内部审核/E30_v014_悬浮萌宠_带声预览.mp4`。480×270、24fps封装；交锋至净化结束及结尾扑怀逐帧渲染，其余12fps姿态采样，播放时长保持正常速度。全部画面来自v014。声音为48kHz双声道AAC。

已重开工程检查：26张图已打包、26个声音已打包、0外部库。54镜起中末共162张代表帧已检查；近景及宠物投影/双眼射线的抽样未再触发指定检查项。技术抽样不等于所有像素遮挡、碰撞或创作审核通过。音频文件、未静音状态、对白时长落点及波形峰值已核对；当前环境无法做人工听审，不宣称临时音色或配音表演听审通过。实际播放器回放范围另记`v014_动作声音审核.md`。

场景下拉切换`30-1_精灵世界`、`30-2_操场夜`，数字键盘0进相机。场景已设置音频同步播放。意见使用普通`【修改】镜号_意见`标记，保存后从最新工程局部修改另存，保留用户手改。

原尺寸、颜色、肩宠归属、场景估算及参考资产继续沿用。正式缺图仍为精灵C、炮仗花、冰箭及三主角升级服饰；不以贺岁花或冰鉴代替。正式配音、原歌曲及正式音效尚未提供。本轮不扩展30-3或Seedance内容。
'''
(H/'当前项目状态.md').write_text(state,encoding='utf-8');(H/'当前项目状态_v014.md').write_text(state,encoding='utf-8')
p=H/'资产与连续性.md';t=p.read_text(encoding='utf-8');t=t.replace('|歌声、正式对白、音效|未提供本次音源|本轮无声；对白时长为估读。未生成或导入临时对白|','|歌声、正式对白、音效|正式音源未提供|v014已加本地临时中文对白、原创程序音效和环境；按用户确认使用无词旋律标记歌声位置，全部打包。非正式音源|')
t+='\n## v014悬浮与声音补充\n\nv014为当前版本。30-1精灵原有约30cm悬浮上增加约3cm起伏；30-2守护者顶盾期间保持落地，战后恢复约30cm悬浮。苍冥夜增加约6.5cm动态，冲撞期间降低起伏幅度。三宠按剧情分段增加位移，认错段减弱。临时对白和音效在声音/v012本地目录并打包进v014；源目录号不代表当前工程号。详见当前项目状态和v014动作声音审核。\n'
if '## v014悬浮与声音补充' not in p.read_text(encoding='utf-8'):p.write_text(t,encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False))
