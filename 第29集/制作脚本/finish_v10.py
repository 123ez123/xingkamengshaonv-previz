import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v09.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v09.json').read_text(encoding='utf-8'));old=json.loads((OUT/'镜头表_v07_保留.json').read_text(encoding='utf-8'));R={r['id']:r for r in old};N=s.frame_end
def ob(n):return bpy.data.objects[n]
def fr(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def scalar(points,f):
    if f<=points[0][0]:return points[0][1]
    for (a,x),(b,y) in zip(points,points[1:]):
        if a<=f<=b:return x+(y-x)*smooth((f-a)/(b-a))
    return points[-1][1]
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for fc in b.fcurves]
girls=['桃子','欧阳雪','严诺一'];guards=['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']
# Give the explanatory beats clear coarse gestures, keeping hands away from the face.
gestures={
'欧阳雪':[(451,-1.05,.15,-.45),(550,-.85,.25,-.55),(628,-.70,.25,-.70),(719,-.25,.15,-.30),(828,-.80,.45,-.65),(964,-.90,.45,-.75),(1081,-.70,.35,-.75),(1189,-.25,.15,-.35)],
'桃子':[(1190,-.45,.65,-1.0),(1254,-.50,.75,-1.0),(1319,-.20,.25,-.45),(1356,-.65,.25,-.85),(1431,-.70,.35,-.65),(1507,-.25,.20,-.30),(1580,-.60,.30,-.75),(1674,-.85,.30,-.55),(1753,-.25,.18,-.35)]}
for w,keys in gestures.items():
    for suffix in ['_肩1','_肘1']:
        for fc in curves(ob(w+suffix)):
            for idx in range(len(fc.keyframe_points)-1,-1,-1):
                if keys[0][0]<=fc.keyframe_points[idx].co.x<=keys[-1][0]:fc.keyframe_points.remove(fc.keyframe_points[idx],fast=True)
    for f,a,y,e in keys:key(ob(w+'_肩1'),'rotation_euler',(a,y,0),f);key(ob(w+'_肘1'),'rotation_euler',(e,0,0),f)
    if w=='桃子':
        for f,a,y,e in keys[:3]:key(ob(w+'_肩-1'),'rotation_euler',(a,-y,0),f);key(ob(w+'_肘-1'),'rotation_euler',(e,0,0),f)

# The defensive proxy is an energy arc rather than an apparent doorway.
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'))
for w in guards:
    arc=ob('守护能量边界_'+w);cu=arc.data;cu.splines.clear();sp=cu.splines.new('POLY');sp.points.add(16);p=Vector(params[w]['pos'])
    for j,point in enumerate(sp.points):
        a=.06*math.pi+j/16*.88*math.pi;point.co=(*(p+Vector((.76*math.cos(a),.55,.66+.88*math.sin(a)))),1)
    arc['用途']='曲线表示能量防护的空间范围，不是实体门框或正式资产'
    for o in [x for x in bpy.data.objects if x.name.startswith(w+'_伤痕占位')]:
        o.parent=ob(w+'_重心');o.matrix_parent_inverse.identity();o.location=(.06 if o.name.endswith('1') else -.06,-.18,.75 if o.name.endswith('1') else .98)

# Keep the Chinese spear forward, the bow upright, and the oath sword raised.
sword=ob('君子兰_剑柄');bow=ob('冰箭_弓');spear=ob('幽冥_中式黑缨枪')
mount=bpy.data.objects.new('信号_设备握持',None);ob('信号_录音机').users_collection[0].objects.link(mount);mount.parent=ob('信号精灵_肘1');mount.location=(0,-.1,-.25)
rec=ob('信号_录音机');rec.parent=mount;rec.location=(0,0,0)
ant=ob('信号_拉长天线');ant.parent=mount;ant.location=(.12,0,.27)
for f in range(1,N+1,6):
    s.frame_set(f);bpy.context.view_layer.update()
    for w,weapon,aim in [('君子兰精灵',sword,0),('冰箭精灵',bow,0),('幽冥精灵',spear,math.pi/2)]:
        sh=ob(w+('_肩-1' if w=='冰箭精灵' else '_肩1'));el=ob(w+('_肘-1' if w=='冰箭精灵' else '_肘1'));bb=ob(w+'_重心')
        if w=='君子兰精灵' and fr(24)<=f<=fr(25):aim=math.pi/2
        key(weapon,'rotation_euler',(aim-sh.rotation_euler.x-el.rotation_euler.x-bb.rotation_euler.x,0,0),f)
    angle=-ob('信号精灵_肩1').rotation_euler.x-ob('信号精灵_肘1').rotation_euler.x
    key(mount,'rotation_euler',(angle,0,0),f)

# Update the detail camera after mounting the recorder so the actual antenna is visible.
for r in rows:
    if r['source_shot'] not in [52,71]:continue
    cam=ob(r['camera']);cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear()
    cam.data.lens=50 if r['source_shot']==52 else 42;r['lens']=cam.data.lens
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update()
        target=ob('信号_录音机').matrix_world.translation+Vector((0,0,.2)) if r['source_shot']==52 else ob('幽冥_中式黑缨枪').matrix_world.translation+Vector((0,.45,.05))
        pos=target+Vector((-1.2,-.8,.3) if r['source_shot']==52 else (3,2,.25))
        key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(focus,'location',target,f)

# The point/line/plane inserts share a continuous rise instead of three reset camera moves.
for r in rows:
    if r['source_shot'] not in [61,62,63]:continue
    cam=ob(r['camera']);cam.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.lens=28;focus=cam.data.dof.focus_object;focus.animation_data_clear()
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        t=smooth((f-fr(61))/(fr(63,1)-fr(61)));target=Vector((165,0,1.6));pos=Vector((165+1.5*t,-17+1.4*t,24+1.2*t));key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(focus,'location',target,f)

# Shorten two introductory holds and the city diagram. Speech and actual action bursts keep their duration.
newlength={1:42,2:30,61:40,62:40,63:40};segments=[];cursor=1
for r in old:
    n=newlength.get(r['id'],r['frames']);segments.append((r['start'],r['end']+1,cursor,cursor+n));cursor+=n
newN=cursor-1
def warp(x):
    if x<1:return x
    for a,b,c,d in segments:
        if a<=x<b:return c+(x-a)*(d-c)/(b-a)
    return newN+1+(x-(N+1))
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:
                        p.co.x=warp(p.co.x);p.handle_left.x=warp(p.handle_left.x);p.handle_right.x=warp(p.handle_right.x);p.interpolation='LINEAR'
                    fc.update()
soundlog=[]
for strip in s.sequence_editor.strips:
    if strip.type!='SOUND':continue
    before=strip.frame_start;strip.frame_start=round(warp(before))
    if strip.frame_final_end>newN+1:strip.frame_final_end=newN+1
    soundlog.append(dict(name=strip.name,old_start=before,new_start=strip.frame_start,end=strip.frame_final_end))
for r in rows:
    r['v09_frames']=[r['start'],r['end']];r['start']=round(warp(r['start']));r['end']=round(warp(r['end']+1))-1;r['frames']=r['end']-r['start']+1;r['seconds']=r['frames']/24
    cam=ob(r['camera']);cam['帧段']=[r['start'],r['end']]
for m in s.timeline_markers:m.frame=round(warp(m.frame))
s.frame_end=newN;s['当前版本']='v10_最终预演_交付核验前';s['总秒数']=newN/24;s['导演修订']='连续调度、目光与反应覆盖；角色粗姿态；能量防线受压；净空萌宠接触；实际武器与设备方向；压缩开头和城市传播等待'
s['审核边界']='白模预演最终交付；歌曲、造型细节与正式成片不在本工程完成范围；实际核验记录与连续审片记录见本集交接'
s.frame_set(1);s.camera=ob(rows[0]['camera']);s.render.use_sequencer=False;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.engine='BLENDER_EEVEE'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v10.blend'))
(OUT/'镜头表_v10.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v10收尾与时长记录.json').write_text(json.dumps(dict(old_frames=N,new_frames=newN,old_seconds=N/24,new_seconds=newN/24,retimed_shots=newlength,sounds=soundlog,unchanged='24条原文对白、人物比例、场景建筑及正式参考不变；未重建现有工程'),ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.sound.mixdown(filepath=str(REV/'全片临时混音_v10.wav'),container='WAV',codec='PCM',format='S16',mixrate=24000,channels='STEREO',accuracy=1024)
print('V10_SAVED',len(rows),newN,newN/24,flush=True)
