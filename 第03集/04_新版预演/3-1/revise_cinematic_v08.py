"""Revise the current saved project locally; keep v07 and its audio intact."""
import bpy,math,json,wave
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
OUT=P/'第03集_3-1_电影化关系运镜与对白_v08.blend'
if OUT.exists():raise RuntimeError('Preserve existing output')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v07.blend'))
s=bpy.context.scene;s.frame_set(1)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def remove_curves(o,path,indices=None):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in list(bag.fcurves):
                    if fc.data_path==path and (indices is None or fc.array_index in indices):bag.fcurves.remove(fc)
def linear(o):
    for fc in curves(o):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def ease(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def lerp(a,b,t):return a*(1-t)+b*t
def way(f,points,smooth=True):
    if f<=points[0][0]:return Vector(points[0][1])
    for (f0,p0),(f1,p1) in zip(points,points[1:]):
        if f<=f1:return Vector(p0).lerp(Vector(p1),ease((f-f0)/(f1-f0)) if smooth else (f-f0)/(f1-f0))
    return Vector(points[-1][1])
def scalar(f,points):return way(f,[(t,(v,0,0)) for t,v in points]).x
names=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','粉桃']
root={n:bpy.data.objects[n+'_整体移动'] for n in names}
# Capture current spatial paths before applying authorized local revisions.
saved={n:[] for n in ['男生A','男生B','男生C']}
for f in range(1,1489):
    s.frame_set(f)
    for n in saved:saved[n].append(tuple(root[n].location))
s.frame_set(1)
actors=bpy.data.collections['11_新版_极简角色'];pivots={}
offsets={'男生A':(-.15,-.15,0),'男生B':(-.07,.11,0),'男生C':(-.02,-.28,0)}
for n in saved:
    o=root[n];remove_curves(o,'location')
    for f,old in enumerate(saved[n],1):
        fade=1 if f<=937 else 1-ease((f-937)/40)
        o.location=Vector(old)+Vector(offsets[n])*fade;o.keyframe_insert(data_path='location',frame=f)
    pivot=bpy.data.objects.new(n+'_倾身与躲闪_极简控制',None);actors.objects.link(pivot);pivot.parent=o;pivot.location=(0,0,.78);pivot.empty_display_size=.10
    for childname in [n+'_身体',n+'_头部朝向']:
        child=bpy.data.objects[childname];child.parent=pivot;child.location.z-=.78
    pivot['用途']='仅上身整体倾斜/压低代理；不增加手臂或膝踝表演'
    pivots[n]=pivot;linear(o)
lean={
'男生A':[(1,10,-6,0),(169,12,-9,0),(349,15,-10,-.015),(464,11,-5,0),(913,13,-8,0),(937,14,-7,0),(944,25,-13,-.075),(950,18,13,-.05),(958,21,17,-.08),(971,12,8,-.02),(989,14,-7,-.02),(1032,10,-6,0),(1081,9,-4,0),(1201,12,-8,-.02),(1280,9,-4,0),(1345,16,-10,-.04),(1488,12,-7,-.02)],
'男生B':[(1,15,11,-.02),(169,13,9,-.02),(349,17,14,-.03),(464,12,9,-.01),(913,11,8,-.01),(937,10,12,-.01),(946,15,22,-.04),(954,26,-14,-.09),(965,28,-19,-.10),(976,16,12,-.03),(992,14,8,-.02),(1032,12,9,-.02),(1153,8,7,0),(1201,-11,9,-.02),(1274,-9,7,-.01),(1310,13,10,-.03),(1488,16,12,-.03)],
'男生C':[(1,9,-12,-.02),(169,11,-9,-.02),(349,15,-14,-.04),(464,12,-8,-.02),(913,13,-5,-.02),(937,15,-8,-.025),(944,23,-24,-.075),(952,17,-26,-.09),(960,18,9,-.06),(973,11,13,-.03),(992,9,-11,-.025),(1032,10,-8,-.02),(1201,12,-9,-.025),(1321,17,-12,-.04),(1345,-18,-6,-.055),(1357,-12,5,-.035),(1361,-10,4,-.02),(1373,-20,7,-.03),(1380,-9,4,-.01),(1392,-22,6,-.035),(1404,-10,4,-.01),(1441,13,-9,-.03),(1465,12,-7,-.02),(1488,14,-8,-.025)]}
for n,pts in lean.items():
    pivot=pivots[n]
    for f,x,y,dz in pts:
        pivot.rotation_euler=(math.radians(x),math.radians(y),0);pivot.location.z=.78+dz
        pivot.keyframe_insert(data_path='rotation_euler',frame=f);pivot.keyframe_insert(data_path='location',frame=f)
    linear(pivot)
# Avoid drifting attention for many seconds: reactions have an onset and a hold.
def yaw_to(pos,target):return -math.atan2(target[0]-pos[0],target[1]-pos[1])
for n in ['男生A','男生B','男生C']:
    o=root[n];remove_curves(o,'rotation_euler',[2]);prev=None
    for f,t in [(1,(4.45,3.5)),(464,(4.45,3.5)),(481,(1.26,7)),(505,(4.45,3.5)),(937,(4.45,3.5)),(977,(4.45,3.5)),(1201,(4.45,3.5)),(1310,(4.45,3.5)),(1321,((6.1,4.95) if n=='男生C' else (4.45,3.5))),(1345,((7.06,6.95) if n=='男生C' else (4.45,3.5))),(1441,((7.06,6.95) if n=='男生C' else (4.45,3.5))),(1455,(4.45,3.5)),(1488,(4.45,3.5))]:
        s.frame_set(f);a=yaw_to(o.location,t)
        if prev is not None:
            while a-prev>math.pi:a-=2*math.pi
            while a-prev<-math.pi:a+=2*math.pi
        o.rotation_euler.z=a;o.keyframe_insert(data_path='rotation_euler',index=2,frame=f);prev=a
    linear(o)
# Peach acknowledges the pet, with only a head glance and a small body turn.
peach=root['桃子'];s.frame_set(1);baseyaw=peach.rotation_euler.z
remove_curves(peach,'rotation_euler',[2])
for f,a in [(1,0),(157,0),(181,.25),(205,.25),(238,0),(1488,0)]:
    peach.rotation_euler.z=baseyaw+a;peach.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
linear(peach)
ph=bpy.data.objects['桃子_头部朝向'];remove_curves(ph,'rotation_euler')
for f,x,z in [(1,0,0),(165,0,0),(183,-.48,1.20),(205,-.48,1.20),(232,0,0),(1488,0,0)]:
    ph.rotation_euler=(x,0,z);ph.keyframe_insert(data_path='rotation_euler',frame=f)
linear(ph)
fox=root['粉桃'];remove_curves(fox,'location');remove_curves(fox,'rotation_euler')
for f in range(1,1489):
    s.frame_set(f)
    # Pet approaches the actual shoulder/clothing point, pauses to appeal, then seeks help.
    local=way(f,[(1,(-.25,.015,1.29)),(145,(-.27,.045,1.17)),(173,(-.30,.10,1.105)),(188,(-.30,.10,1.105)),(197,(-.33,.12,1.12)),(207,(-.30,.10,1.105)),(238,(-.32,.08,1.14)),(409,(-.32,.08,1.14)),(433,(-.32,.08,1.14))])
    if f<=433:pos=peach.matrix_world@local
    else:pos=way(f,[(433,tuple(peach.matrix_world@Vector((-.32,.08,1.14)))),(445,(2.4,5.95,1.38)),(453,(1.26,6.9,1.38)),(457,(1.3,7.8,1.38)),(463,(1.3,9,1.38)),(1488,(1.3,9,1.38))],False)
    if f<413:target=peach.matrix_world@Vector((0,0,1.19))
    else:target=Vector((1.26,7.1,1.5))
    fox.location=pos;fox.rotation_euler=(0,0,yaw_to(pos,target));fox.keyframe_insert(data_path='location',frame=f);fox.keyframe_insert(data_path='rotation_euler',frame=f)
linear(fox)
# Representative projectile passes toward the wall, clear of the new body lean.
ball=bpy.data.objects.get('球茎_01_高速路径占位')
if ball:
    for fc in curves(ball):
        if fc.data_path=='location':
            for k in fc.keyframe_points:
                if round(k.co.x)>=944:k.co.y=(6.75,6.98,1.35)[fc.array_index]
            fc.update()
# Keep any user modification markers. Archive source cameras; new cutting is explicitly authorized.
oldmarkers=[{'name':m.name,'frame':m.frame,'camera':m.camera.name if m.camera else None} for m in s.timeline_markers]
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
oldcol=bpy.data.collections['14_新版3-1_剧情相机'];oldcol.name='14_v07镜头留档_隐藏';oldcol.hide_render=True;oldcol.hide_viewport=True
for o in list(oldcol.objects):o.name='REF_V07_'+o.name
camcol=bpy.data.collections.new('16_v08_电影化关系运镜');s.collection.children.link(camcol)
focuscol=bpy.data.collections.new('17_v08_叙事焦点');s.collection.children.link(focuscol)
def h(n):
    if n=='粉桃':return fox.matrix_world@Vector((0,.025,.14))
    return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
def mixh(a,b,t):return h(a).lerp(h(b),t)
def frame(pos,look,focus):return Vector(pos),Vector(look),Vector(focus)
def opening(f):
    p=way(f,[(1,(5.35,4.65,1.63)),(72,(5.25,4.57,1.60)),(96,(5.25,4.57,1.60))])
    look=mixh('桃子','水仙花精灵',.40)
    w=scalar(f,[(1,0),(44,0),(64,1),(77,1),(96,0)])
    return frame(p,look,mixh('桃子','水仙花精灵',w))
def boys_relation(f):
    p=way(f,[(97,(6.8,4.1,1.48)),(168,(7.05,4.12,1.48))]);t=group(['男生A','男生B','男生C'])-Vector((0,0,.32))
    return frame(p,t,group(['男生A','男生B','男生C']))
def persuasion(f):
    p=way(f,[(169,(5.2,4.7,1.50)),(205,(5.18,4.65,1.45)),(264,(5.15,4.60,1.48))])
    q=scalar(f,[(169,.35),(185,.62),(208,.62),(241,.22),(264,.22)])
    look=mixh('桃子','粉桃',q)-Vector((0,0,.025))
    w=scalar(f,[(169,0),(183,1),(205,1),(229,0),(264,0)])
    return frame(p,look,mixh('桃子','粉桃',w))
def relapse(f):
    p=way(f,[(265,(5.45,4.6,1.62)),(348,(5.34,4.66,1.62))]);t=mixh('桃子','风铃草精灵',.4)
    w=scalar(f,[(265,0),(304,0),(326,1),(348,1)])
    return frame(p,t,mixh('桃子','风铃草精灵',w))
def fear(f):
    p=way(f,[(349,(5.15,4.8,1.55)),(408,(5.23,4.85,1.53))]);t=mixh('男生A','男生B',.40)-Vector((0,0,.10))
    return frame(p,t,h('男生A'))
def rescue(f):
    p=way(f,[(409,(5.35,4.2,1.6)),(433,(4.5,4.8,1.75)),(451,(2.4,5.4,1.75)),(463,(1.95,5.6,1.65))]);return frame(p,h('粉桃'),h('粉桃'))
def command_master(f):
    p=way(f,[(464,(7.75,4.5,1.70)),(504,(7.1,4.9,1.70)),(545,(5.3,4.65,1.63)),(768,(5.28,4.68,1.63)),(912,(5.25,4.7,1.63))])
    t=mixh('桃子','水仙花精灵',.43)
    u=scalar(f,[(464,0),(487,0),(529,1),(912,1)])
    look=h('男生C').lerp(t,u)
    fo=h('男生C').lerp(h('桃子'),scalar(f,[(464,0),(495,0),(529,1),(912,1)]))
    if f>=545:
        w=scalar(f,[(545,0),(650,0),(673,1),(780,1),(793,0),(837,0),(859,1),(912,1)])
        fo=mixh('桃子','水仙花精灵',w)
    return frame(p,look,fo)
def threat(f):return frame((7.25,6.83,1.88),mixh('桃子','水仙花精灵',.35),h('水仙花精灵'))
def missile(f):
    a=Vector((3.75,3.85,1.45));b=Vector((6.75,6.98,1.35));v=(b-a).normalized();p=a.lerp(b,(f-937)/7)+v*.16
    return frame(p,p+v*2,p+v*2)
def dodge(f):
    p=way(f,[(944,(7.4,4.9,1.6)),(960,(7.3,4.65,1.65)),(984,(7.2,4.4,1.7)),(1032,(7.4,3.3,1.8))])
    ab=group(['男生A','男生B'])-Vector((0,0,.22));c=h('男生C')-Vector((0,0,.15))
    u=scalar(f,[(944,0),(952,0),(970,1),(984,1),(1032,1)])
    t=c.lerp(ab,u)
    if f>984:t=t.lerp(group(['男生A','男生B','男生C'])-Vector((0,0,.25)),ease((f-984)/48))
    return frame(p,t,t)
def a_question(f):
    p=way(f,[(1033,(5.75,3.3,1.6)),(1152,(5.76,3.40,1.58))]);return frame(p,mixh('男生A','男生B',.3)-Vector((0,0,.07)),h('男生A'))
def reply(f):
    hd=bpy.data.objects['桃子_头部朝向'];fw=hd.matrix_world.to_quaternion()@Vector((0,1,0));ri=Vector((fw.y,-fw.x,0));p=h('桃子')+fw*1.50+ri*.18-Vector((0,0,.025))
    p-=fw*.09*ease((f-1153)/47);return frame(p,h('桃子'),h('桃子'))
def whisper_escape(f):
    p=way(f,[(1201,(5.8,3.3,1.6)),(1286,(6.1,3.45,1.6)),(1321,(7.15,4.6,1.65)),(1344,(7.15,4.6,1.65))])
    ab=mixh('男生A','男生B',.60)-Vector((0,0,.08));w=scalar(f,[(1201,0),(1281,0),(1319,1),(1344,1)])
    return frame(p,ab.lerp(h('男生C'),w),h('男生B').lerp(h('男生C'),w))
def door_sequence(f):
    p=way(f,[(1345,(7.45,5.3,1.50)),(1360,(7.82,6.35,1.47)),(1398,(7.82,6.35,1.47)),(1441,(7.83,6.72,1.68)),(1465,(7.3,6.85,1.8)),(1488,(7.3,6.85,1.8))])
    handle=Vector((7.4,6.963,1.04));t=h('男生C').lerp(handle,scalar(f,[(1345,0),(1357,0),(1370,1),(1393,1),(1415,0),(1488,0)]))
    if f>=1441:t=t.lerp(h('桃子'),ease((f-1441)/24))
    return frame(p,t,t)
specs=[
(1,96,'挣扎中的桃子与精灵',50,opening,'桃子→水仙→桃子','前景桃子脸，后景水仙；情绪挣扎触发缓推与焦点往返',2.2),
(97,168,'男生错落的退缩关系',35,boys_relation,'男生','侧移带出三人的前后距离、倾身与相互躲靠',5.6),
(169,264,'粉桃劝阻与桃子收手',40,persuasion,'粉桃→桃子','粉桃靠衣服嘤叫；俯摇/拉焦发现它，桃子低头回应、麦克风下压',2.8),
(265,348,'失控回返与风铃草担忧',50,relapse,'桃子→风铃草','前景脸部失控，焦点转入后景精灵的担忧',2.2),
(349,408,'男生看到危险回返',45,fear,'男生A/B','两人不同程度退缩，前后景读反应，略推加强不安',4.0),
(409,463,'粉桃决意求援与离开',40,rescue,'粉桃','目光从桃子转出口，跟移与摇镜连贯送出前门',4.0),
(464,912,'命令拒绝服从的关系长镜',50,command_master,'男生→桃子↔水仙','先随男生回望，再移入桃子前景/水仙后景；按四句对白拉焦，留犹疑',1.8),
(913,936,'肩后看威胁蓄势',35,threat,'男生','肩后看到精灵准备，人物关系仍可读',5.6),
(937,943,'高速弹丸逼近',24,missile,'攻击路径','瞬间逼近墙与男生边侧，切入躲闪',8.0),
(944,1032,'错位躲闪与余波',28,dodge,'男生C→男生A/B→三人','跟着C倾身，短摇发现A/B分散，再退开读到破碎阵形',5.6),
(1033,1152,'男A发问男B在后景',50,a_question,'男生A/B','前景A惊恐发问，后景B反应与接近；保留身体歪斜',4.0),
(1153,1200,'桃子厉声回答',85,reply,'男A所见','短推回应刺激，保留本段必要情绪近景',2.8),
(1201,1344,'男B低语摇出男C决定',40,whisper_escape,'男生B→男生C','双人低语后循视线摇移到C求生决定，焦点换人而非硬切',4.0),
(1345,1488,'奔门失败回望连续镜',40,door_sequence,'男生C','跟跑、俯摇看门把失败、抬摇看反应，随回头看桃子并拉焦',2.8)]
rows=[]
for i,(start,end,title,lens,fn,view,motive,aperture) in enumerate(specs,1):
    name='CAM_%02d_%s'%(i,title);d=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,d);camcol.objects.link(cam)
    focus=bpy.data.objects.new('v08_焦点_%02d'%i,None);focuscol.objects.link(focus);focus.empty_display_size=.04
    d.lens=lens;d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_start=.035;d.clip_end=100;d.passepartout_alpha=1
    d.dof.use_dof=True;d.dof.focus_object=focus;d.dof.aperture_fstop=aperture
    cam.rotation_mode='QUATERNION';cam['视角']=view;cam['运镜与拉焦动机']=motive
    for f in range(start,end+1):
        s.frame_set(f);pos,look,fo=fn(f)
        cam.location=pos;cam.rotation_quaternion=(look-pos).to_track_quat('-Z','Y');focus.location=fo
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);focus.keyframe_insert(data_path='location',frame=f)
        if i==7:
            d.dof.aperture_fstop=lerp(4.0,1.8,ease((f-504)/41));d.keyframe_insert(data_path='dof.aperture_fstop',frame=f)
    linear(cam);linear(focus)
    m=s.timeline_markers.new('%02d_%s'%(i,title),frame=start);m.camera=cam
    rows.append({'number':i,'start':start,'end':end,'camera':name,'title':title,'view':view,'motive':motive,'lens':lens,'fstop':aperture,'seconds':(end-start+1)/24})
# Preserve all 8 original dialogue strips. Add a clearly labelled temporary pet call.
audiofile=P/'临时对白_新版/09_粉桃_劝阻拟声.wav'
st=s.sequence_editor.strips.new_sound('临时拟声_粉桃嘤叫_劝阻节奏',str(audiofile),channel=4,frame_start=173)
st.volume=.75;st.mute=False;st['用途']='嘤！嘤嘤！临时象声词合成，仅劝阻节奏，不是真实萌宠音效'
bpy.ops.file.pack_all()
for strip in s.sequence_editor.strips:
    if strip.type=='SOUND':strip.sound.filepath=bpy.path.relpath(strip.sound.filepath)
# Real depth of field rather than a Workbench-only geometric preview.
for m in bpy.data.materials:
    if m.name.startswith('新版'):
        color=tuple(m.diffuse_color);m.use_nodes=True;node=m.node_tree.nodes.get('Principled BSDF')
        if node:node.inputs['Base Color'].default_value=color;node.inputs['Roughness'].default_value=.70
s.render.engine='BLENDER_EEVEE'
if hasattr(s,'eevee'):
    s.eevee.taa_render_samples=32
    s.eevee.taa_samples=16
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.render.use_sequencer=False
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.shading.type='RENDERED'
            if hasattr(space.shading,'use_dof'):space.shading.use_dof=True
s['当前交付']='v08电影化修订；14镜/62秒；关系长镜、真实景深拉焦、粉桃劝阻、错位躲闪'
s['极简边界']='仅头身整体下部与倾身控制；无手臂手指；自然肢体与细腻表情仍由生成提示词补全'
txt=bpy.data.texts.new('v08_电影化修改说明')
txt.write('用户要求修正单人特写堆砌、没有关系、粉桃劝阻不清、男生整齐静止、全部硬切。\n本版14镜/62秒；原8句对白保持原时刻，新增粉桃嘤叫临时节奏占位。\n07镜464—912帧连续移机/拉焦完成命令、拒绝、强令、服从；03镜169—264帧拍粉桃贴衣劝阻及桃子收手。\n男生只新增整体倾身/压低/侧闪，不建手臂和复杂关节。\nEevee显示真实景深；相机视图渲染模式可看前后景清晰度转换。\n原v07工程不覆盖；当前文件可用普通【修改】标记写意见。\n')
for r in rows:txt.write('%02d %d—%d %s｜%s\n'%(r['number'],r['start'],r['end'],r['title'],r['motive']))
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v08_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'电影化_v08_原标记留档.json').write_text(json.dumps(oldmarkers,ensure_ascii=False,indent=2),encoding='utf-8')
# Render a few genuinely cinematic frames first, including both rack-focus endpoints.
folder=P/'电影化审核_v08';folder.mkdir(exist_ok=True)
for f in [24,63,184,224,286,334,590,720,813,884,945,965,1260,1382,1476]:
    row=next(r for r in rows if r['start']<=f<=r['end']);s.frame_set(f);s.camera=bpy.data.objects[row['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(row['number'],f)));bpy.ops.render.render(write_still=True)
print('CINEMATIC_V08_BUILT')
