import csv,hashlib,json,shutil
from pathlib import Path
EP=Path(__file__).resolve().parents[1];SRC=EP/'06_输出/最终版_30秒内分段';OUT=EP/'04_新版预演'
ROOT=EP/'06_输出/逐段视频_资产_提示词';ROOT.mkdir(exist_ok=True)
manifest=json.loads((SRC/'分段核验.json').read_text(encoding='utf-8'))
states=json.loads((OUT/'逐段资产与连戏提取.json').read_text(encoding='utf-8'))
rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'))
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'))
formal=json.loads((EP/'02_资产/正式素材迁移记录.json').read_text(encoding='utf-8'))
sounds=json.loads((OUT/'最终技术核验_v16.json').read_text(encoding='utf-8'))['sounds']
formal={x['actor']:x for x in formal};by_source={r['source_shot']:r for r in rows if r.get('text')}
colors=dict(zip(params,['粉红人形','蓝色人形','紫色人形','橙色人形','金黄人形','青色人形','浅冰蓝人形','灰蓝人形','紫红人形','绿色人形','珊瑚红人形','黄绿色人形','粉红小型狐宠','粉蓝小型狐宠','粉紫小型狐宠']))
beats={
1:'跟随桃子察觉异常，再进入严诺一受击后的困惑和欧阳雪认清循环的判断。黑雾向同一处逆流、压缩、骤胀并喷射，爆发要陡然；三人各自失衡、寻找支撑并带着疼痛起身，不整齐同步后仰。诺一先抹灰、确认威胁还在，再问；街头负能量的插入给出原因。雪边看威胁边解释，桃子听到“无限重组”时感到压力。',
2:'威胁再次增大，跟随桃子的身体体验读到第二次袭击；三人沿参考中不同路径急避，动作落稳后仍有喘息和余惊。欧阳雪意识到硬攻无效，把净化任务交给桃子；桃子听懂的是任务重量而非立刻自信，目光在同伴和威胁间转移。解释声跨反应镜，不能每切一次就重说一句。',
3:'从桃子面对分散人群的无措进入发现网络办法的瞬间。先迟疑、搜寻，随后眼神找到AI、热搜和信号精灵，再转回伙伴提出办法。诺一追问，桃子说明重组前的时差；伙伴相互确认，紧张转为共同决定。三人保持同一套变身服，不在本段重做变身。',
4:'跟随三人把决定付诸行动。三人依次呼唤各自伙伴，六名守护精灵合击，攻击在释放、爆炸间紧凑完成；强光后保留参考黑场。左边投光灯先亮，照出欧阳雪与严诺一的预备姿势，再由右灯找到桃子；她们对视、起拍并开始合作歌舞。灯光为操场投光灯，不突然生成演唱会舞台。',
5:'以桃子和AI精灵的指令—理解—执行组织视角。桃子一边保持表演任务，一边交代直播匿名化；AI先听懂、调整手机，再在答应时移动到侧方，按参考让开三人的表演通道。随后回到三人配合，不让AI举着手机横挡主要人物的脸。手机中采用AI舞台化处理，不能泄露真实校徽、面部特征和精灵原形。',
6:'跟随欧阳雪的明确分工与信号精灵跃跃欲试的反应。信号精灵先兴奋翻跟斗，再落稳应答；翻转有身体重心和收势，录音机保持可辨。雪听到夸张的太空承诺后露出克制讪笑，短暂幽默不能抹掉危机。最后回到雪与诺一的配合。信号只接入公共屏、观看中的直播和主动打开的入口。',
7:'从严诺一的目标指令进入热搜精灵终于能帮忙的兴奋。热搜听令、看手机、准备操作，眼神和动作有清楚先后。三人表演延续；末尾按照参考的叠化，从操场歌舞转换为商场外幕墙正在播放的匿名舞台化直播。不要把叠化处理成新的空间传送或新增剪辑。',
8:'代入街头一组冲突中的普通人。先以推搡、砸踢和紧绷呼吸建立暴怒；歌声让挥起的手短暂松动，有人仍挣扎，随后才主动转头看屏幕。普通人看到屏幕闪烁、AI花瓣粒子、匿名虚拟舞者和听到歌声。只有最后明确的星卡师主观感知插入可看见金光剥离黑雾，不让路人集体看见实体魔法。',
9:'承接上一段情绪松动的结果：一名路人终于蹲下掩面无声流泪，超市中举起商品的人停住，天桥上吼叫的人缓慢放下手臂。恢复通过呼吸、重心、眼神表现，不集体瞬间咧嘴笑。之后切回操场的执行链：AI跟拍、信号精灵举录音机并拉天线、热搜操作手机，榜首出现“星岚唱跳社团”；桃子继续歌舞。',
10:'跟随桃子内心的坚定。桃子的净化心声作为OS跨近景和表演镜，不强迫现场口型逐字念心声；她握紧话筒，把净化意图融入持续歌声。发光先在桃子和传播屏幕中建立，再从手机光点扩展到城市点、线、面。城市光网属于星卡师感知示意，不把普通人的街道拍成真实的激光网。',
11:'先从断供后的苍冥夜恼怒进入反扑，再落到守护者的承压和桃子被迫继续唱的选择。黑团高速俯冲，六名守护精灵错位截住冲击、退让并补位，不站成不动的一堵墙。君子兰举剑立誓，冰箭拉弓回应；幽冥前指中式黑缨枪，叶形枪尖和黑缨清楚，不生成西式骑枪或火器。雪发现敌人衰退，桃子选择继续，不因守护受伤突然停唱。',
12:'从防线连续受击进入桃子情绪上的代价。守护者伤痛、脚下/悬浮重心被压退、再次支撑，伤痕连戏；桃子看到同伴受伤，眼眶泛红、短暂动摇后努力保留笑容继续唱。三只萌宠焦急盘旋，细小耳尾动作表达无计可施；粉桃忽然想到办法，以目光和专注的预备动作把下一段引出来。',
13:'跟随粉桃的决定进入三只萌宠的默契。冰果与紫珞沿参考路径靠近，三只在净空位置围拢、额头轻触，不穿过主角手臂、不变成碰撞。粉桃承接上一段已开始的闭眼预备，另两只在靠近时闭眼，相抵后保持；耳朵微动、尾巴轻摆，粉红/粉蓝/粉紫星点从身上升起。摄影追随实际星光进入夜空，保留原结尾停留，不额外延长或提前解决苍冥夜。'}
props={
1:['操场夜景','步行街夜景','普通路人与街头物件','苍冥夜','黑雾与能量球','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
2:['操场夜景','苍冥夜','黑雾与能量球','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
3:['操场夜景','桃子话筒','手机','录音机与伸缩天线','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
4:['操场夜景','苍冥夜','黑雾与合击爆炸','左右投光灯','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
5:['操场夜景','桃子话筒','手机','录音机与伸缩天线','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
6:['操场夜景','桃子话筒','手机','录音机与伸缩天线','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
7:['操场夜景','步行街夜景','桃子话筒','手机','幕墙屏与匿名虚拟直播','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
8:['步行街夜景','普通路人与街头物件','手机','幕墙屏与匿名虚拟直播','净化金光与黑雾剥离'],
9:['步行街夜景','超市夜景','天桥夜景','普通路人与街头物件','幕墙屏与匿名虚拟直播','操场夜景','桃子话筒','手机','录音机与伸缩天线','热搜榜页面'],
10:['操场夜景','城市夜景与公共屏','桃子话筒','手机','幕墙屏与匿名虚拟直播','净化点线面特效'],
11:['操场夜景','天台夜景','苍冥夜','黑雾与能量球','防护范围与受击伤痕','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
12:['操场夜景','苍冥夜','防护范围与受击伤痕','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪'],
13:['操场夜景','苍冥夜','三色萌宠星光','桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪']}
generic={'手机','录音机与伸缩天线','普通路人与街头物件','左右投光灯'}
designed={'桃子话筒','君子兰剑','冰箭弓','幽冥中式黑缨枪','苍冥夜'}
def save(p,t):p.write_text(t,encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def t(v):return '%.3f'%v
def relative_seconds(f,a):return (f-a)/24
summary=[];copies=[];all_dialogue=[]
for seg,st in zip(manifest['segments'],states['segments']):
    i=seg['segment'];a=seg['start_frame'];b=seg['end_frame'];dur=seg['seconds']
    folder=ROOT/('P%02d_%s'%(i,seg['title']));folder.mkdir(exist_ok=True)
    ad=folder/'资产/正式角色图';ad.mkdir(parents=True,exist_ok=True)
    refs=folder/'资产/白模构图与道具参照';refs.mkdir(parents=True,exist_ok=True)
    continuity=folder/'连戏参考';continuity.mkdir(exist_ok=True)
    video=folder/'预演参考.mp4';shutil.copy2(SRC/seg['file'],video);assert sha(video)==seg['sha256']
    part=[r for r in rows if a<=r['start']<=b]
    # In-frame head centers are only a conservative candidate inventory, supplemented by
    # explicit speaking/POV roles. Screen avatars need costume style references too.
    cast=set()
    for x in [st['start'],*st['shot_mid_states'],st['end']]:
        if '02' in x['active_collection_prefixes']:
            cast.update(w for w,v in x['actors'].items() if v['head_in_frame'])
    for r in part:
        if r['subject'] in params:cast.add(r['subject'])
    if any('05' in x['active_collection_prefixes'] or '06' in x['active_collection_prefixes'] for x in st['shot_mid_states']):cast.update(['桃子','欧阳雪','严诺一'])
    if i in [12,13]:cast.update(['粉桃','冰果','紫珞'])
    if i==7:cast.update(params)  # 51镜前0.5秒另有舞台覆盖源，不能只检查幕墙主机位。
    for weapon,holder in [('君子兰剑','君子兰精灵'),('冰箭弓','冰箭精灵'),('幽冥中式黑缨枪','幽冥精灵')]:
        if weapon in props[i]:cast.add(holder)
    cast=[w for w in params if w in cast]
    bindings=[]
    for who in cast:
        ref=formal.get(who); path='';hashvalue=''
        if ref:
            source=EP/ref['path'];dest=ad/source.name;shutil.copy2(source,dest)
            hashvalue=sha(dest);assert hashvalue==ref['sha256'];path=dest.relative_to(folder).as_posix()
            copies.append({'segment':i,'role':who,'file':path,'source':str(source.relative_to(EP)),'sha256':hashvalue})
        bindings.append({'标签':'@'+who,'身份或内容':who,'代理识别':colors[who],
          '本地文件':path,'状态':'已复制原图' if ref else '缺正式图，未绑定',
          '用途':'屏幕匿名舞者仅取服饰风格，不暴露真人面部' if i==8 else '本段身份/服装/比例；精确出镜时机以参考为准',
          'SHA256':hashvalue})
    for label in props[i]:
        status='缺正式视觉设定，白模仅示空间/功能'
        if label in generic:status='通用物件/群演，未指定独立正式图；段内参照见白模帧'
        if label in designed:status='缺指定正式图；不得用其他人物或武器替代'
        if label in ['热搜榜页面','幕墙屏与匿名虚拟直播']:status='按剧本和段内屏幕重制；不是现成正式UI资产'
        bindings.append({'标签':'@待补_'+label,'身份或内容':label,'代理识别':'见本段关键帧与视频',
          '本地文件':'','状态':status,'用途':'本段实际场景/道具/特效语义约束','SHA256':''})
    for r in part:
        f=(r['start']+r['end'])//2;source=EP/'06_输出/审核材料/最终24fps帧'/('f_%05d.jpg'%f)
        shutil.copy2(source,refs/('镜%03d_F%05d.jpg'%(r['id'],f)))
    for label,f in [('首帧',a),('尾帧',b)]:shutil.copy2(EP/'06_输出/审核材料/最终24fps帧'/('f_%05d.jpg'%f),continuity/(label+'.jpg'))
    old=continuity/'上段尾帧_只作连戏不重复.mp4.jpg'
    if old.exists():old.unlink()
    if i>1:shutil.copy2(EP/'06_输出/审核材料/最终24fps帧'/('f_%05d.jpg'%(a-1)),continuity/'上段尾帧_只作连戏不重复.jpg')
    if i==7:
        for f in [3891,3908]:shutil.copy2(EP/'06_输出/审核材料/最终24fps帧'/('f_%05d.jpg'%f),refs/('镜051_舞台与叠化_F%05d.jpg'%f))
    fields=list(bindings[0]);
    with (folder/'素材绑定表.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(bindings)
    missing=[x for x in bindings if not x['本地文件']]
    save(folder/'缺失资产.md','# 本段尚缺的正式资产\n\n下面项目没有假装已复制原图。白模帧只说明构图、位置与道具功能，不是正式外观图。\n\n'+'\n'.join('- '+x['身份或内容']+'：'+x['状态'] for x in missing)+'\n\n正式歌曲、歌词和精细舞蹈、最终角色声音均未提供；视频音轨只作节奏依据。\n')
    dialogue=[]
    for v in sounds:
        if not v['name'].startswith('临时对白_') or v['end']<=a or v['start']>b:continue
        source_id=int(v['name'].split('_')[1]);r=by_source[source_id]
        assert a<=v['start'] and v['end']<=b+1
        item={'local_start_seconds':(v['start']-a)/24,'local_end_seconds':(v['end']-a)/24,
          'global_start_frame':v['start'],'global_end_frame_exclusive':v['end'],'speaker':r['speaker'],'text':r['text']}
        dialogue.append(item);all_dialogue.append((source_id,i))
    prompt=['第29集 P%02d｜%s'%(i,seg['title']),'时长：%s秒；16:9，24fps。'%t(dur),'',
      '【参考的作用】','将本文件夹的“预演参考.mp4”绑定为@预演视频。严格遵循它的摄影机、构图、景别变化、运动方向、站位、面朝、动作次序、切点和时机；参考色块只表示身份。以对应正式角色图还原本剧真人奇幻剧的完整人物、服装、五官与自然表演，不保留白模圆头、圆点眼、粗几何躯干、僵硬关节、漂浮持物和机械步态。夜外空间与镜头关系按参考，真实夜景照明、景深和发光自然表现。',
      '','【资产对应】']
    prompt.append('只在参考实际出镜时还原相应身份；下列素材包含本段背景群像/屏幕风格备用，不要求每个镜头都出现所有角色。原图里额外的书、棒等手持物不自动加入本集。')
    for x in bindings:
        if x['身份或内容'] in params:
            prompt.append(x['代理识别']+' → '+x['身份或内容']+'；'+('绑定'+x['标签']+'＝'+x['本地文件'] if x['本地文件'] else '正式图缺失，待补齐后绑定，不能复制白模外观或借用别的角色。'))
    prompt+=['本段场景/道具/特效：'+'、'.join(props[i])+'。缺指定正式图的项目见“缺失资产.md”，不把白模参照当成正式设计。',
      '三主角约1.60米，均保持本集变身装；所有人形精灵（含人形冰麒麟）身高约1.55米，脚底离地约30厘米。萌宠约20厘米，平时在所属主角肩位悬浮或爬行；聚拢时按参考离开肩位，不放大成人形。画面左右按视频，人物自身左右以动作/持物为准，不能镜像翻转。',
      '','【本段体验与表演】',beats[i],
      '','【本地时间顺序｜秒】']
    for r in part:
        prompt.append('%s—%s秒｜镜%03d｜跟随%s：%s。摄影动机：%s。'%(t((r['start']-a)/24),t((r['end']+1-a)/24),r['id'],r['view'],r['title'],r['motive']))
    prompt+=['','【对白与声音】','原临时音轨用于节奏，不模仿合成声线。保持以下原文和先后顺序，实际说话有自然呼吸和口型，OS只作为心声、不强行现场逐字张嘴；同一句跨覆盖镜连续，不重说。正式歌曲尚缺，不擅自编造歌词。']
    if dialogue:
        for d in dialogue:prompt.append('%s—%s秒｜%s：%s'%(t(d['local_start_seconds']),t(d['local_end_seconds']),d['speaker'],d['text']))
    else:prompt.append('本段无新增原文台词；歌声/临时音乐按参考承接，不加解释对白。')
    prompt+=['','【连戏与约束】',
      '从“连戏参考/首帧.jpg”所示状态开始，以“尾帧.jpg”状态结束；上段尾帧只供位置、朝向、服装和持物匹配，不再播放一次上段动作。三维坐标记录在“本地时码与连戏.json”，只供制作核对，不能把坐标画进视频。']
    if any(x in props[i] for x in ['幕墙屏与匿名虚拟直播','城市夜景与公共屏']):
        prompt.append('普通人只看见屏幕闪烁和AI舞台特效；金光剥离黑雾、城市光网仅用于明确的星卡师主观感知镜。直播中的人物和精灵做匿名虚拟化，遮住校徽、真实面部特征及精灵真实形态。剧情屏幕内保留“作者声明：本视频由AI生成”，只在参考实际有屏幕的镜头出现，不在其他画面额外叠字。')
    if '热搜榜页面' in props[i]:prompt.append('热搜插入榜首为“星岚唱跳社团”，只在对应页面镜头出现。')
    prompt.append('不添加屏幕外字幕、镜号、软件UI、水印或无关标识。自然肢体补足发力、惯性、迟疑、疼痛、呼吸和情绪反应；不另编相机路线、不挪动场景出入口、不让萌宠/翅膀/道具遮主脸。')
    if '防护范围与受击伤痕' in props[i]:prompt.append('防护弧线是能量边界，不生成门框。')
    if '幽冥中式黑缨枪' in props[i]:prompt.append('幽冥武器保持中式黑缨枪。')
    prompt.append('保持原时长和动作速度，不用慢动作拖到整数秒，不追加结尾。平台素材标签需实际点选；本文的@名称仅为本地映射，尚未在平台上传或生成。')
    save(folder/'生成提示词.txt','\n'.join(prompt)+'\n')
    localrows=[dict(shot=r['id'],local_start_seconds=(r['start']-a)/24,local_end_seconds=(r['end']+1-a)/24,title=r['title'],view=r['view'],camera=r['camera'],lens_mm=r['lens'],motive=r['motive']) for r in part]
    detail=dict(segment=i,global_frame_range=[a,b],duration_seconds=dur,fps=24,dialogue=dialogue,shots=localrows,
      coordinates_note=states['coordinate_system'],start=st['start'],end=st['end'],
      continuity='无重复帧；上一段尾帧仅作连戏参考。场景切换时不把操场角色坐标套到路人/城市场景。手机、剑、弓、枪、录音机持物位置见props。',
      cast_inventory_method='段内起中末头中心投影候选加说话/主观角色；包含背景群像备用，不宣称逐像素可见性。正式图只复制当前段候选身份；屏幕匿名舞者用三主角服饰风格。')
    save(folder/'本地时码与连戏.json',json.dumps(detail,ensure_ascii=False,indent=2))
    save(continuity/'说明.md','# 连戏参考\n\n首尾图取自最终预览实际帧，保持原始画质；只约束构图与状态。上段尾帧不是本段内容，不重复生成/剪入。人物位置与朝向的世界坐标见上一层“本地时码与连戏.json”；这些坐标不等于画面左右。\n')
    save(refs/'说明.md','# 白模参照用途\n\n按本段镜号复制最终实际中间帧，可核对场景、道具和构图。不是正式场景或道具外观，不替代正式资产图；不要照搬白模人物或几何体材质。\n')
    doc=['# P%02d %s'%(i,seg['title']),'','1. 本段视频：预演参考.mp4。','2. 可复制的文字：生成提示词.txt。','3. 已有正式图：资产/正式角色图；文件为实际副本，不依赖其他集目录。','4. 对照素材绑定表.csv点选素材；空路径为缺失项，详见缺失资产.md。','5. 连戏参考与本地时码仅供制作核对。','',
      '本段%.6f秒，原全局F%d—F%d，镜%03d—%03d。480×270、24fps带声Workbench审核参考；不是720p Eevee正式生成参考。'%(dur,a,b,*seg['shot_range']),
      '正式图%d份，缺失/待设定条目%d项。原图中的额外手持物不自动加入本集。'%(sum(bool(x['本地文件']) for x in bindings),len(missing)),
      '尚未上传、点选平台素材或运行视频生成；本包只整理本地视频、资产和对应提示词。']
    save(folder/'先看这里.md','\n'.join(doc)+'\n')
    summary.append({'segment':i,'folder':folder.name,'seconds':dur,'video_sha256':sha(video),'formal_images_copied':sum(bool(x['本地文件']) for x in bindings),'missing_or_undesignated':len(missing),'cast':cast,'dialogue_count':len(dialogue)})
    print('PACKAGE_READY',i,'ASSETS',summary[-1]['formal_images_copied'],flush=True)
assert len(all_dialogue)==24 and len(set(x[0] for x in all_dialogue))==24
receipt={'segments':summary,'asset_copies':copies,'total_segments':13,'total_formal_image_copies':len(copies),
 'unique_formal_sources':sorted(set(x['source'] for x in copies)),'all_video_hashes_match':True,'all_copied_images_hashes_match':True,
 'dialogue_count':24,'dialogue_unique_assignment':all_dialogue,'unexecuted':'未上传/平台点选/付费生成；正式缺图未假装齐备。'}
save(ROOT/'打包核验.json',json.dumps(receipt,ensure_ascii=False,indent=2))
index=['# 第29集逐段视频、资产与提示词','','13段各自独立存放；每段都有视频、对应本地时间码提示词、实际已有的正式参考图副本、素材绑定表、缺失项及首尾连戏参考。无需从其他剧集文件夹取图。','','正式图只有当前已核验的三主角变身参考和三萌宠参考，共6个来源；缺失精灵/苍冥夜/场景/指定道具的正式外观没有补造。普通设备/群演为待定设计。提示词已写身份和尺寸约束，但缺图未补齐前不声称身份稳定或平台还原已验证。','','视频沿用上轮导出的480×270、24fps带声审核片，单段最长30秒；没有改动工程或重新导演。','', '|段|内容与入口|时长|已复制正式图|','|---|---|---|---|']
for x in summary:index.append('|%02d|[%s](%s/先看这里.md)|%.3f秒|%d份|'%(x['segment'],x['folder'],x['folder'],x['seconds'],x['formal_images_copied']))
index+=['','每段目录结构：','```text','Pxx_段落内容/','  预演参考.mp4','  生成提示词.txt','  素材绑定表.csv','  缺失资产.md','  本地时码与连戏.json','  先看这里.md','  资产/正式角色图/','  资产/白模构图与道具参照/','  连戏参考/','```','','全部24条原文对白均唯一归入对应片段，使用本地秒码，不在片段之间截断。文件复制SHA-256核验见打包核验.json。本文的@标签需在实际平台选择对应文件；未执行平台生成。']
save(ROOT/'从这里开始.md','\n'.join(index)+'\n')
print('PACKAGE_COMPLETE',len(summary),len(copies),len(all_dialogue),flush=True)
