from pathlib import Path
import json,math,csv,hashlib,subprocess
P=Path(__file__).resolve().parent;SRC=P.parent/'情感摄影重拍_20261015';EP=P.parents[2]
rows=json.loads((SRC/'镜头表.json').read_text(encoding='utf-8'));dialogue=json.loads((SRC/'对白时间表.json').read_text(encoding='utf-8'))
plans=[(1,545,'铜铃禁锢与男生惊恐'),(546,1240,'求救、桃子宣泄与朋友真实劝阻'),(1241,1828,'桃子误听与命令水仙'),(1829,2408,'诺一受伤变身与解释失败'),(2409,3071,'发现黑雾、冒险拥抱与清醒'),(3072,3768,'说出恐惧、托脸承诺与真心共鸣'),(3769,4326,'愧疚、禁忌与手机威胁')]
required=[['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C'],['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一校服','欧阳雪校服','粉桃','紫珞','冰果'],['桃子','水仙花精灵','风铃草精灵','严诺一校服','欧阳雪校服','粉桃','紫珞','冰果'],['桃子','水仙花精灵','风铃草精灵','严诺一校服','严诺一变身','粉桃','紫珞'],['桃子','水仙花精灵','风铃草精灵','严诺一变身','粉桃','紫珞'],['桃子','水仙花精灵','风铃草精灵','严诺一变身','粉桃','紫珞'],['桃子','水仙花精灵','风铃草精灵','严诺一变身','粉桃','紫珞','男生A','男生B','男生C']]
def tc(frame):
 q=frame-1;return '%02d:%02d:%02d'%(q//1440,q//24%60,q%24)
def local(f,start):return '%.3f'%((f-start)/24)
segments=[]
for i,(a,b,title) in enumerate(plans,1):
 shots=[r for r in rows if a<=r['start']<=b];assert shots and shots[0]['start']==a and shots[-1]['end']==b
 ds=[]
 for d in dialogue:
  end=d['start_frame']+math.ceil(d['duration']*24)-1
  if a<=d['start_frame']<=b:
   assert end<=b,(i,d['id'],'dialogue crosses cut');ds.append(dict(**d,local_start=(d['start_frame']-a)/24,local_end=(end+1-a)/24))
 segments.append(dict(id=i,title=title,start=a,end=b,frames=b-a+1,seconds=(b-a+1)/24,shots=[r['id'] for r in shots],dialogue=ds,assets_to_check=required[i-1]))
assert sum(s['frames'] for s in segments)==4326 and all(s['seconds']<=30 for s in segments)
assert sum(len(s['dialogue']) for s in segments)==47
(P/'分段与本地对白.json').write_text(json.dumps(segments,ensure_ascii=False,indent=2),encoding='utf-8')
lines=['# 3-3 分段交付准备','', '2026-10-16。从情感摄影重拍v06继续；原工程与交付哈希一致，未发现新增已保存批注。以下沿用项目已有30秒规划上限作为准备方案，不宣称已核对当前Seedance平台能力。若实际入口限制不同，需按其参数重分段。','', '本目录审核片来自640×360 Workbench带声粗剪，供检查分段和连戏，不是含真实景深的最终Eevee/Seedance参考导出。正式角色与道具图尚未齐备，提示词是待绑定草稿，未进行平台生成。','', '|段|全局时间码|帧|秒|情绪/动作单元|审核片|','|---|---|---|---|---|---|']
for s in segments:lines.append('|%02d|%s—%s|%d—%d|%.6f|%s|[查看](审核分段/P%02d_带声审核.mp4)|'%(s['id'],tc(s['start']),tc(s['end']+1),s['start'],s['end'],s['seconds'],s['title'],s['id']))
lines+=['','切点均在镜头边界，没有割断47条临时对白、命中/拥抱接触或360环绕。没有重复衔接帧，也没有拉慢动作补整数秒。第05段从崩溃到识别黑雾、迎击拥抱、清醒并重新埋肩，保留整次情绪变化；第06段从说出误听恐惧开始，完成承诺与解释。','', '## 上传与制作前仍需处理','', '- 当前审核片只用于分段审阅。最终参考要从已确认最新blend以Eevee导出，保留真实景深、罩体透明和1280×720/24fps。','- 补齐实际出镜的独立正式图，再把草稿中的角色名替换成平台实际点选的图片/视频标签；不能只写文字标签就称已绑定。','- 本次不使用旧工作包文件，不以其他人物替代缺失角色。缺项见《素材待绑定清单.csv》。']
(P/'分段方案与状态.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

base='''以本段预演作为摄影机、构图、景别、运动方向、站位、面朝、关键时机和因果参考。极简代理全部替换成正式角色的完整自然人体、服装和表情；不保留圆头、面片、圆点眼睛、雪人轮廓、无臂无腿、硬管接触弧、漂浮持物或机械步态。角色外观及比例以正式素材为准。场景为S02打斗后教室，固定建筑、门窗及桌椅连戏；男生始终在关闭的后门区域，桃子与两精灵在中部，朋友只能从前门进出。两精灵轻微上下悬浮，萌宠小于肩部且不能挡主脸。桃子右手魔法麦克风、左手答案之书。
'''
notes=[
'本段跟随风铃草迟疑与男生受压迫的体验。精灵先看桃子、意识到禁忌而犹豫，受强令后无奈施法。C被一罩、AB共一罩，铃罩原地落下，不搬运男生。三人受音波而重心不稳、缩退眩晕，A/B相互依靠而非整齐站直；C焦急求救。透明钟形边界不生成铁笼或竖条。',
'先由桃子的羞辱与委屈进入失控。男C眼位仰看桃子近景，桃子俯看C反应；“而你们呢”“拖后腿”落在更近脸部，AB恐惧反应插入。诺一、欧阳雪及萌宠从前门闯入；先明确给真实的停手、身份禁忌和去拿卷轴的信息。诺一焦急且真诚，欧阳雪压低声音作出决定，不能提前演成嫌弃。',
'本段贴近桃子的误读。先看到她接收失败的眼神，再进入她听见朋友疏远的主观体验；这不是客观背叛。雪带冰果从前门离开。诺一在真实场面困惑、担忧，桃子越怕被抛弃越厉声控诉。解释和反应遵循既定主观反打。水仙听命攻击时看见对方是朋友，痛苦迟疑，然后受强令服从。',
'本段从诺一的疼痛与坚持体验攻击。发射、近闪、肩腹腿三击保持参考的快速爆发，不拉长弹丸飞行；受击有重心、惯性和疼痛反应。紫珞焦急护主。诺一受伤后短闪变身，仍是同一人物，不加变身舞蹈。她越解释越焦急，桃子把关心听成累赘；按近景/反应/大特写读出语言无法抵达。',
'本段是从争执转向信任的完整变化。诺一先目光停住，再沿她视线进入桃子双眼大特写，极细黑雾表示黑灵力寄生，不复制占位曲线成睫毛、纹身或实体线。诺一思考后下定决心，迎攻击靠近，肩耳擦过仍不停。桃子误以为她要出手；随后抱住，桃子惊讶僵住。接触后完整360环绕保留一整圈，不能硬切替代、反转或重复转圈。粉桃上浮避开主脸，精灵退让，依旧留中部。诺一自然侧脸靠肩，桃子从僵住到温暖和落泪；极小黑碎片随泪落地即淡烟消散。她认出朋友伤痕，诺一温柔回应，桃子重新埋肩哭泣。',
'本段跟随桃子终于说出害怕与诺一稳定接住她的体验。埋肩哭泣有呼吸、吞咽和迟疑，不用哭声形容词代替眼神反应。诺一的承诺有清楚近景与大特写，桃子双眼恢复清澈、真正听进去并点头。托脸双人关系只建立接触，随后回主脸与接收反应；自然双手托脸，不能照搬硬管。粉桃和紫珞落各自主人头顶，不挡眼睛。解释黑灵力的语气平稳温柔。',
'本段从愧疚回到现实危险。桃子先看到朋友脸伤，再扫视破坏的教室与受困同学、低头看自己的手，意识到身份禁忌。A/B各自惊恐求饶，姿态不同；C一直在罩内举手机威胁。手机是C手中实体手机，参考持握目标需补自然手臂，不生成漂浮黑板。桃子、诺一与萌宠循C的声音/手机转头，末镜双方脸部反应可读，危机尚未解除。'
]
for s,note in zip(segments,notes):
 out=['# P%02d %s｜待资产绑定提示词草稿'%(s['id'],s['title']),'', '本地0秒对应全局%s，帧%d；本段%.6f秒。'% (tc(s['start']),s['start'],s['seconds']), '', '**素材待实际绑定：** S02背景、'+ '、'.join(s['assets_to_check'])+'；桃子魔法麦克风/答案之书，实际出现的铃罩/球茎/手机。角色需求为初步核对，正式导出后按可见出场再删去未出现素材。','', base,note,'','## 本地镜头与情绪时机','', '|本地秒|镜号|视角与行动/情绪|','|---|---|---|']
 for r in rows:
  if s['start']<=r['start']<=s['end']:out.append('|%s—%s|%02d|%s；%s|'%(local(r['start'],s['start']),local(r['end']+1,s['start']),r['id'],r['view'],r['title']))
 out+=['','## 临时对白的本地时机','', '声音是临时节奏参考，正式声线与自然口型按角色生成；心声/幻听不强行做现场说话口型。','', '|本地秒|身份|台词|','|---|---|---|']
 for d in s['dialogue']:out.append('|%.3f—%.3f|%s|%s|'%(d['local_start'],d['local_end'],d['speaker'],d['text']))
 out+=['','完整镜头动作和对白按本地时间顺序执行，不重演上段。真人自然肢体、微表情、衣发与发力补全，摄影与站位遵循参考；正式图未绑定前不能称平台可直接生成。']
 (P/('P%02d_提示词草稿.md'%s['id'])).write_text('\n'.join(out)+'\n',encoding='utf-8')
assets=[]
with (EP/'00_项目交接/资产清单.csv').open(encoding='utf-8-sig',newline='') as f:
 for r in csv.DictReader(f):
  if r['状态'].startswith('待补'):
   original=r['原始来源'];assets.append(dict(角色或道具=r['资产'],项目状态=r['状态'],原始指定文件可读=bool(original and Path(original).is_file()),项目目标=r['新项目相对位置'],备注='未以其他人物替代；正式标签待平台实际点选'))
with (P/'素材待绑定清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(assets[0]));writer.writeheader();writer.writerows(assets)
(P/'准备核验.json').write_text(json.dumps(dict(source_hash=hashlib.sha256((SRC/'第03集_3-3_情感摄影重拍_v06.blend').read_bytes()).hexdigest(),segments=len(segments),frames=4326,seconds=180.25,dialogue_count=47,no_dialogue_split=True,no_overlap_frames=True,assumed_planning_cap_seconds=30,platform_limit_verified=False,formal_asset_bindings_complete=False),ensure_ascii=False,indent=2),encoding='utf-8')
print('SEGMENT_PLAN_READY',len(segments),47,sum(a['原始指定文件可读'] for a in assets))
