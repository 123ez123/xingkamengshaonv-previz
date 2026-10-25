import bpy,math,json,wave,csv
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
OUT=P/'第03集_3-1_摄影机与临时对白_v01.blend'
if OUT.exists():raise RuntimeError('Preserve saved version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_极简站位走位_v04.blend'))
s=bpy.context.scene
def curves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def remap(f):
    if f<=553:return 1+(f-1)*408/552
    if f<=601:return 409+(f-553)*24/48
    if f<=631:return f-168
    if f<=673:return 463+(f-631)*18/42
    return f-192
# Retiming changes timing only, retains all spatial paths and hover period.
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in curves(o):
            hover=o.name in ['水仙花精灵_整体移动','风铃草精灵_整体移动'] and fc.data_path=='location' and fc.array_index==2
            if hover:continue
            for k in fc.keyframe_points:
                old=k.co.x;new=remap(old);d=new-old;k.co.x=new;k.handle_left.x+=d;k.handle_right.x+=d
            fc.update()
for m in s.timeline_markers:m.frame=round(remap(m.frame))
s.frame_end=1488;s.render.fps=24;s.render.resolution_x=1600;s.render.resolution_y=900;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
camcol=bpy.data.collections.new('14_新版3-1_剧情相机');s.collection.children.link(camcol)
focuscol=bpy.data.collections.new('15_相机焦点_不渲染');s.collection.children.link(focuscol)
root={n:bpy.data.objects[n+'_整体移动'] for n in ['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','粉桃']}
def head(n):
    if n=='粉桃':return root[n].matrix_world@Vector((0,.025,.14))
    return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def front(n):
    obj=bpy.data.objects[n+'_头部朝向'] if n!='粉桃' else root[n]
    return (obj.matrix_world.to_quaternion()@Vector((0,1,0))).normalized()
def right(n):
    f=front(n);return Vector((f.y,-f.x,0)).normalized()
def portrait(n,dist,lateral=0,lift=0):
    target=head(n);return target+front(n)*dist+right(n)*lateral+Vector((0,0,lift)),target
def fixed(loc,target):return Vector(loc),Vector(target)
def group(names):return sum((head(n) for n in names),Vector())/len(names)
def boy_group():
    t=group(['男生A','男生B','男生C']);return t+Vector((-1.55,-2.0,.08)),t-Vector((0,0,.15))
def shoulder_peach():
    t=group(['男生A','男生B','男生C']);p=head('桃子');return p-front('桃子')*.40+right('桃子')*.35+Vector((0,0,.08)),t
def fox_close():return portrait('粉桃',.70,.04,.02)
def fox_follow():
    p=head('粉桃');return p+Vector((.55,-.85,.10)),p+Vector((-.15,.15,0))
def door_fox():return fixed((1.9,5.5,1.65),(1.26,6.92,1.52))
def threat_boys():
    p=head('男生A');return p+Vector((.4,.35,.07)),head('桃子')
def missile(f):
    a=Vector((3.75,3.85,1.45));b=Vector((6.45,6.75,1.25));u=(f-937)/7
    p=a.lerp(b,u);return p,(p+(b-a).normalized()*2)
def boy_c_side():
    p=head('男生C');return p+Vector((-.8,-.75,.12)),p-Vector((0,0,.15))
def boy_ab_action():
    t=group(['男生A','男生B']);return t+Vector((-1.3,-1.2,.15)),t-Vector((0,0,.28))
def boy_ab_dialogue():
    t=group(['男生A','男生B']);return t+Vector((-1.15,-1.05,.06)),t-Vector((0,0,.08))
def c_run():
    p=head('男生C');return p+Vector((.7,-.65,.03)),p-Vector((0,0,.14))
def handle():return fixed((7.68,6.46,1.18),(7.40,6.96,1.04))
def c_door():return fixed((7.73,6.13,1.68),head('男生C'))
def c_turn():return fixed((6.39,6.05,1.68),head('男生C'))
def c_shoulder():return fixed((7.35,6.89,1.68),head('桃子'))
# Door handle is a simple spatial target, not an animated hand.
props=bpy.data.collections['12_新版_道具与弹丸']
bpy.ops.mesh.primitive_cube_add(size=1)
handleobj=bpy.context.object;handleobj.name='后门把手_极简接触目标';handleobj.location=(7.4,6.963,1.04);handleobj.scale=(.115,.035,.025)
for c in list(handleobj.users_collection):c.objects.unlink(handleobj)
props.objects.link(handleobj)
handleobj['用途']='门把局部镜头位置；抓握与拉门动作由提示词完成'
shots=[]
def add(start,end,title,view,lens,fn,motive,performance,shake=0,fstop=4):
    shots.append(dict(start=start,end=end,title=title,view=view,lens=lens,fn=fn,motive=motive,performance=performance,shake=shake,fstop=fstop))
add(1,72,'桃子挣扎特写','桃子',85,lambda f:portrait('桃子',1.06-.10*(f-1)/71,.16,.025),'抵抗自身失控，缓慢贴近','眼神挣扎、呼吸浅，努力保持自我')
add(73,96,'麦克风指向局部','桃子',85,lambda f:fixed((5.33,4.32,1.13),bpy.data.objects['麦克风_指向占位_非手腕表演'].matrix_world.translation),'沿她的注意落到持物','右手颤抖，麦克风瞄准男生；生成完整手臂')
add(97,132,'男生看见异常','男生',50,lambda f:boy_group(),'让威胁落到受压迫者','三人恐惧，靠拢，望着桃子')
add(133,168,'桃子肩后空间关系','桃子',24,lambda f:shoulder_peach(),'交代她与男生的距离','双精灵在后侧，桃子不近身攻击')
add(169,204,'粉桃阻止','粉桃',85,lambda f:fox_close(),'粉桃确认她还能否听见','焦急嘤叫、扯衣服阻止；动作由提示词完成')
add(205,240,'桃子短暂恢复','桃子',85,lambda f:portrait('桃子',1.12,.12,.01),'粉桃刺激唤回她一瞬','看粉桃、眼神软下来、想停止')
add(241,264,'水仙看到动摇','水仙花精灵',85,lambda f:portrait('水仙花精灵',1.30,.12,.01),'水仙看到桃子仍在抵抗','担忧里出现一瞬期待')
add(265,300,'桃子失控回返','桃子',100,lambda f:portrait('桃子',1.20-.08*(f-265)/35,.11,0),'希望被黑雾压下，收紧观看距离','黑雾再次涌起，挣扎转成报复的肯定')
add(301,324,'桃子指向再抬起','桃子',50,lambda f:portrait('桃子',1.85,.20,-.12),'让内心变化落实为威胁状态','麦克风重新抬起，左手仍持答案之书')
add(325,348,'风铃草担忧反应','风铃草精灵',85,lambda f:portrait('风铃草精灵',1.35,.20,.02),'读到同伴看到失控','风铃草看着桃子，忧虑，不做机械施法')
add(349,372,'男生恐惧反应','男生C',85,lambda f:portrait('男生C',1.45,-.25,.035),'他们察觉刚才的松动已经消失','男C意识到危险回来了，退路在身后')
add(373,408,'桃子报复决意','桃子',85,lambda f:portrait('桃子',1.08,.17,-.025),'回到失去控制的桃子','目光冷下来，保留一丝痛苦痕迹')
add(409,432,'粉桃想到求援','粉桃',85,lambda f:fox_close(),'看桃子再看出口，决定离开','想到办法，确认出口，焦急做决定')
add(433,451,'粉桃急飞','粉桃',35,lambda f:fox_follow(),'求援决定触发快速跟拍','快速飞向前门，脸朝运动方向')
add(452,463,'粉桃穿出前门','粉桃',50,lambda f:door_fox(),'交代出口，结束跟随','穿过前门求援；后门保持关闭')
add(464,504,'男生追看后回望','男生',50,lambda f:boy_group(),'看求援者离开，再面对留下的危险','视线从出口回到桃子，紧张升级')
add(505,624,'桃子命令发动技能','桃子/水仙',50,lambda f:portrait('桃子',2.15,.25,-.12),'深吸气后发出命令','冷冽：水仙花精灵，发动技能……')
add(625,768,'水仙拒绝报复','水仙花精灵',85,lambda f:portrait('水仙花精灵',1.55,.16,.02),'把拒绝留给真正承受命令的人','迟疑但认真：桃子，花语力量不能拿来报复。')
add(769,840,'桃子厉声压迫','水仙所见',85,lambda f:portrait('桃子',1.38-.12*(f-769)/71,.18,-.025),'命令触发短推，改变权力关系','厉声：听我的命令！')
add(841,912,'水仙被迫服从','水仙花精灵',85,lambda f:portrait('水仙花精灵',1.45,.15,.01),'迟疑后低声回应，随后转向威胁目标','低声：……是。痛苦服从；准备施法交给提示词')
add(913,936,'男生肩后看威胁','男生A',35,lambda f:threat_boys(),'注意从声音转为马上来临的攻击','读清桃子与水仙的方向，男生预感不妙')
add(937,943,'高速弹丸视点','攻击路径',24,lambda f:missile(f),'发射爆发，仅一瞬逼近','球茎高速扑来，快速接受攻击者反应',fstop=8)
add(944,955,'男C急避','男生C',35,lambda f:boy_c_side(),'跟随第一反应，身体体验危险','猛地躲开，恐惧喊叫；肢体由提示词',shake=.008,fstop=5.6)
add(956,983,'男A与B四散','男生A/B',35,lambda f:boy_ab_action(),'侧跟撤步，威胁迫使他们移动','躲闪、桌椅被球茎打中、狼狈喊叫',shake=.012,fstop=5.6)
add(984,1032,'男C攻击余波','男生C',50,lambda f:boy_c_side(),'收势后读惊魂未定','墙桌椅受击余波，男C惊恐喘息',shake=.004)
add(1033,1152,'男A惊恐发问','男生A',85,lambda f:portrait('男生A',1.62,-.22,.035),'攻击间隙才敢开口','害怕：你、你是什么东西？')
add(1153,1200,'桃子厉声回答','男A所见',85,lambda f:portrait('桃子',1.4,.18,-.02),'刺激后立即给她的反应','我不是东西！仍保持压迫')
add(1201,1320,'男B低声吐槽','男生A/B',50,lambda f:boy_ab_dialogue(),'发现男B的小动作，短暂松一口气','男B扯男A袖子，怯懦：这是个狠人，连自己都骂。笑点不消除恐惧')
add(1321,1344,'男C决定逃跑','男生C',85,lambda f:portrait('男生C',1.42,-.18,.025),'危险促成求生选择','快跑。突然决定冲门')
add(1345,1360,'男C冲后门','男生C',35,lambda f:c_run(),'跟随求生动作','急奔后门，衣服与手臂自然动作由提示词',shake=.006,fstop=5.6)
add(1361,1404,'后门把手拉不开','男生C',85,lambda f:handle(),'希望落在门把上，但没有回应','抓住门把用力拉，门不打开，第二次仍失败')
add(1405,1440,'男C意识到无路','男生C',85,lambda f:c_door(),'动作失败后给消化时间','惊恐，呼吸急促，意识到退无可退')
add(1441,1464,'男C回头','男生C',85,lambda f:c_turn(),'回望身后的威胁','回头看桃子，表情绝望')
add(1465,1488,'男C肩后余量','男生C',50,lambda f:c_shoulder(),'危险仍在，衔接下一场','桃子仍在中央，铜铃尚未出现；保留结尾反应',fstop=5.6)
assert shots[0]['start']==1 and shots[-1]['end']==s.frame_end
assert all(a['end']+1==b['start'] for a,b in zip(shots,shots[1:]))
rows=[]
for i,sh in enumerate(shots,1):
    name='CAM_%02d_%s'%(i,sh['title'])
    d=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,d);camcol.objects.link(cam)
    d.lens=sh['lens'];d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.035;d.clip_end=200;d.passepartout_alpha=1
    fo=bpy.data.objects.new('焦点_%02d'%i,None);focuscol.objects.link(fo);fo.empty_display_size=.05
    d.dof.use_dof=True;d.dof.focus_object=fo;d.dof.aperture_fstop=sh['fstop']
    cam.rotation_mode='QUATERNION';cam['视角']=sh['view'];cam['运镜动机']=sh['motive'];cam['生成表演']=sh['performance']
    for f in range(sh['start'],sh['end']+1):
        s.frame_set(f);pos,target=sh['fn'](f)
        if sh['shake']:
            # Small corrective motion only while the threat is active.
            a=sh['shake'];u=f-sh['start'];pos+=Vector((math.sin(u*.7)*a,math.sin(u*.53)*a,math.sin(u*.83)*a*.6))
        cam.location=pos;cam.rotation_quaternion=(target-pos).to_track_quat('-Z','Y');fo.location=target
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
    for obj in [cam,fo]:
        for fc in curves(obj):
            for k in fc.keyframe_points:k.interpolation='LINEAR'
    mark=s.timeline_markers.new('%02d_%s'%(i,sh['title']),frame=sh['start']);mark.camera=cam
    rows.append({k:v for k,v in sh.items() if k!='fn'}|{'number':i,'camera':name,'seconds':round((sh['end']-sh['start']+1)/24,3)})
# New WAVs only, loaded from this project; sound timing independent of camera keys.
dialogue=json.loads((P/'新版对白清单.json').read_text(encoding='utf-8-sig'))
seq=s.sequence_editor_create();aud=[]
for i,line in enumerate(dialogue):
    path=P/line['file']
    with wave.open(str(path)) as w:duration=w.getnframes()/w.getframerate()
    st=seq.strips.new_sound('临时对白_%s_%s'%(line['id'],line['role']),str(path),channel=i%3+1,frame_start=line['frame'])
    st.volume=.9;st.mute=False
    st['原剧本对白']=line['text'];st['用途']='临时节奏配音，不是成片配音'
    aud.append(line|{'duration_seconds':duration,'end_frame':int(st.frame_final_end),'sound':st.sound.name})
for line,nextline in zip(aud,aud[1:]):assert line['end_frame']<=nextline['frame'],'Dialogue overlap'
s.sync_mode='AUDIO_SYNC'
s.render.use_sequencer=False
s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='MATERIAL';s.display.shading.light='STUDIO'
s['当前阶段']='3-1剧情摄影机+临时原对白；33镜，62秒，24fps，16:9'
s['表演边界']='极简模型不演四肢和表情；每相机生成表演属性记录意图'
s['配音说明']='本地中文合成声，仅节奏审核。8句原剧本对白，无删改。粉桃叫声和男生喊叫暂未制音效。'
s['时长修订']='收紧开头空等，70秒暂排调整为62秒；人物空间路径不变，精灵4秒悬浮周期保留'
txt=bpy.data.texts.new('分镜与临时对白说明')
txt.write('新版剧情摄影机与临时对白，33镜/62秒。\n全部角色保持极简，无肢体表演。表情动作见各相机“生成表演”属性与镜头清单。\nVSE中8句新生成原对白，声音打包。播放需开启声音；AUDIO_SYNC按音频同步。\n粉桃叫声、攻击喊叫和其他音效尚未制作；非成片配音。\n修改意见请添加普通【修改】标记，不动相机切镜标记。\n')
for r in rows:txt.write('%02d %d—%d %s｜%s｜%s\n'%(r['number'],r['start'],r['end'],r['title'],r['view'],r['performance']))
for c in bpy.data.collections:
    if c.name=='13_新版_站位审核相机':c.hide_render=True;c.hide_viewport=True
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'新版摄影机_v01_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'新版摄影机_v01_对白对齐.json').write_text(json.dumps(aud,ensure_ascii=False,indent=2),encoding='utf-8')
with (P/'新版摄影机_v01_分镜.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['number','start','end','seconds','title','view','lens','motive','performance','camera'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
print('CAMERAS_AUDIO_BUILT',OUT)
