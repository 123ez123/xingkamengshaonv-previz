import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v08.blend'))
s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s;N=s.frame_end
rows=json.loads((OUT/'镜头表_v08.json').read_text(encoding='utf-8'));old=json.loads((OUT/'镜头表_v07_保留.json').read_text(encoding='utf-8'));R={r['id']:r for r in old}
def ob(n):return bpy.data.objects[n]
def fr(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def ramp(f,a,b):return smooth((f-a)/max(1,b-a))
def val(points,f):
    if f<=points[0][0]:return points[0][1]
    for (a,x),(b,y) in zip(points,points[1:]):
        if a<=f<=b:return x+(y-x)*smooth((f-a)/(b-a))
    return points[-1][1]
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for fc in b.fcurves]
def deletekeys(o,prop,a,b):
    for fc in curves(o):
        if fc.data_path==prop:
            for idx in range(len(fc.keyframe_points)-1,-1,-1):
                if a<=fc.keyframe_points[idx].co.x<=b:fc.keyframe_points.remove(fc.keyframe_points[idx],fast=True)
            fc.update()
def root(w):return ob(w+'_整体移动')
def head(w):return ob(w+'_头部朝向').matrix_world.translation.copy()
girls=['桃子','欧阳雪','严诺一'];guards=['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']
rootturn={
'桃子':[(1,math.pi),(fr(10,1),math.pi),(fr(14,.2),3.6),(fr(16)-1,3.6),(fr(16,.4),4.2),(fr(16,.8),4.2),(fr(17),3.6),(fr(20,1),3.6),(fr(23)+8,math.pi),(fr(26,1),math.pi)],
'欧阳雪':[(1,math.pi),(628,math.pi),(666,2.0),(720,math.pi),(fr(13,1),math.pi),(fr(14)+18,2.0),(fr(20,1),2.0),(fr(21)+8,math.pi),(fr(26,1),math.pi)],
'严诺一':[(1,math.pi),(fr(7,.7),math.pi),(fr(8,.3),4.2),(fr(9),4.2),(fr(10),math.pi),(fr(13,1),math.pi),(fr(14,.3),4.7),(fr(20,1),4.7),(fr(22)+8,math.pi),(fr(26,1),math.pi)]}
gaze={
'桃子':[(1,math.pi),(fr(8),math.pi),(550,4.1),(627,4.1),(720,math.pi),(fr(13,1),math.pi),(fr(14)+18,4.25),(fr(16)-1,4.25),(fr(16,.4),4.95),(fr(16,.8),4.95),(fr(17),4.1),(fr(18),2.1),(fr(18,1),2.1),(fr(19)+12,4.1),(fr(20,1),4.1),(fr(23)+8,math.pi),(fr(26,1),math.pi)],
'欧阳雪':[(1,math.pi),(628,math.pi),(666,1.15),(720,math.pi),(fr(13,1),math.pi),(fr(14)+18,1.15),(fr(19,1),1.15),(fr(20,.3),1.72),(fr(20,1),1.72),(fr(21)+8,math.pi),(fr(26,1),math.pi)],
'严诺一':[(1,math.pi),(fr(7,.7),math.pi),(fr(8,.3),4.9),(fr(9),4.9),(fr(10),math.pi),(fr(13,1),math.pi),(fr(14,.3),5.25),(fr(19,1),5.25),(fr(20,.3),4.86),(fr(20,1),4.86),(fr(22)+8,math.pi),(fr(26,1),math.pi)]}
for wi,w in enumerate(girls):
    rr=root(w);bb=ob(w+'_重心');hh=ob(w+'_头部朝向')
    deletekeys(rr,'rotation_euler',1,fr(26,1));deletekeys(hh,'rotation_euler',1,fr(26,1))
    deletekeys(bb,'location',1,fr(10,1));deletekeys(bb,'rotation_euler',1,fr(10,1))
    for f in sorted(set(range(1,fr(26,1)+1,3))|{fr(26,1)}):
        s.frame_set(f);bpy.context.view_layer.update();yaw=val(rootturn[w],f);gyaw=val(gaze[w],f)
        key(rr,'rotation_euler',(0,0,yaw),f)
        pitch=-.24*ramp(f,15,60) if f<fr(5) and w=='桃子' else 0
        key(hh,'rotation_euler',(pitch,0,gyaw-yaw-bb.rotation_euler.z),f)
        hit=fr(5)+wi*3;land=fr(6,.65)+wi*3
        a=[fr(10,.15),fr(8,.55),fr(7,.7)][wi];b=[fr(10,.65),fr(10,.12),fr(8,.3)][wi]
        fall=ramp(f,hit,land)*(1-ramp(f,a,b))
        if f<=fr(10,1):
            key(bb,'location',(0,0,.512-.312*fall),f)
            key(bb,'rotation_euler',(-1.48*fall,[.16,-.24,.24][wi]*fall,[.20,-.22,.14][wi]*fall),f)
    # Early warning has an observable preparation rather than a blank held pose.
    if w=='桃子':
        for f,a in [(1,-.12),(36,-.35),(72,-.55),(90,-.55),(120,-.12)]:key(ob(w+'_肩-1'),'rotation_euler',(a,-.25,0),f)

# All six guards are hit in the first blast; they recover on separate timings.
for gi,w in enumerate(guards):
    bb=ob(w+'_重心');deletekeys(bb,'rotation_euler',fr(5),fr(10,1))
    for f in range(fr(5),fr(10,1)+1,3):
        t=ramp(f,fr(5)+gi*2,fr(6,1)+gi*2)*(1-ramp(f,fr(8)+gi*5,fr(10)+gi*5))
        key(bb,'rotation_euler',(-1.20*t,(gi%3-1)*.15*t,(gi%2*2-1)*.12*t),f)

# Feet are horizontal at the support surface; the leg chain solves to the actual foot center.
for w in girls:
    for side in [-1,1]:
        for suffix in ['_髋','_预演膝']:
            o=ob(w+suffix+str(side));o.animation_data_clear()
        foot=ob(w+'_脚'+str(side));foot.animation_data_clear();foot.location=(0,0,-.24)
footproof=[]
for f in sorted(set(range(1,N+1,3))|{N}):
    s.frame_set(f);bpy.context.view_layer.update()
    for wi,w in enumerate(girls):
        rr=root(w);bb=ob(w+'_重心');hit=fr(5)+wi*3;land=fr(6,.65)+wi*3
        a=[fr(10,.15),fr(8,.55),fr(7,.7)][wi];b=[fr(10,.65),fr(10,.12),fr(8,.3)][wi]
        fall=ramp(f,hit,land)*(1-ramp(f,a,b));front=rr.matrix_world.to_quaternion()@Vector((0,-1,0))
        moving=f>=fr(31) or (fr(8)<=f<=fr(10,1)) or (fr(12)<=f<=fr(14))
        for side in [-1,1]:
            hip=ob(w+'_髋'+str(side));knee=ob(w+'_预演膝'+str(side));foot=ob(w+'_脚'+str(side))
            hp=bb.matrix_world@Vector((side*.104,0,0));stride=.09*math.sin(f*math.pi/12+side*math.pi/2) if moving else 0
            ankle=rr.matrix_world@Vector((side*.13,-.025-stride,.032));ankle.z=.032+max(0,stride)*.14*(1-fall)
            if fall>.1:ankle-=front*.17*fall
            d=ankle-hp;dist=d.length
            if dist>.479:ankle=hp+d.normalized()*.479;d=ankle-hp;dist=.479
            axis=d.normalized();bend=front-axis*front.dot(axis)
            if bend.length<.01:bend=Vector((0,-1,0))
            kp=(hp+ankle)*.5+bend.normalized()*math.sqrt(max(0,.24**2-(dist*.5)**2))
            qh=(kp-hp).to_track_quat('-Z','Y');qk=(ankle-kp).to_track_quat('-Z','Y')
            key(hip,'rotation_quaternion',bb.matrix_world.to_quaternion().inverted()@qh,f);key(knee,'rotation_quaternion',qh.inverted()@qk,f);key(foot,'rotation_quaternion',qk.inverted()@rr.matrix_world.to_quaternion(),f)
            if f in [1,199,235,451,2389,6241,6832]:footproof.append([w,side,f,float(ankle.z-.032)])
print('V09_BODY_FIXED',flush=True)

# Remove superseded crowd keys: reactions stop the conflict, they do not keep flailing underneath new poses.
for idx,w in enumerate(['路人01','路人02']):
    rr=root(w);deletekeys(rr,'rotation_euler',fr(42),fr(44,1))
    face=math.pi if idx==0 else 0
    for f,y in [(fr(42),face),(fr(43,.8),face),(fr(44,.6),math.pi),(fr(44,1),math.pi)]:key(rr,'rotation_euler',(0,0,y),f)
    for side in [-1,1]:
        sh=ob(w+'_肩'+str(side));el=ob(w+'_肘'+str(side));deletekeys(sh,'rotation_euler',fr(42),fr(44,1));deletekeys(el,'rotation_euler',fr(42),fr(44,1))
        for f,a in [(fr(42),-.9 if side==1 else -.4),(fr(42,.55),-1.1 if idx==0 else -.8),(fr(43),-1.1 if idx==0 else -.8),(fr(43,.8),-.6),(fr(44,1),-.15)]:key(sh,'rotation_euler',(a,side*.22,0),f)
        for f,a in [(fr(42),-.6),(fr(43),-.6),(fr(44,1),-.18)]:key(el,'rotation_euler',(a,0,0),f)

# Move the huddle into clear air in front of the stage, away from Nuo's moving arms.
delta=Vector((0,-3.15,0));newcenter=Vector((-.05,-4.8,1.5))
for pi,w in enumerate(['粉桃','冰果','紫珞']):
    rr=root(w)
    # Recompute shoulder follow after the revised falls and gaze/body turns.
    deletekeys(rr,'location',1,fr(78)-1)
    for f in range(1,fr(78),6):
        s.frame_set(f);bpy.context.view_layer.update();p=ob(girls[pi]+'_重心').matrix_world@Vector((-.31,.03,.90));key(rr,'location',p+Vector((0,.03,.015*math.sin(f*.04+pi))),f)
    for fc in curves(rr):
        if fc.data_path=='location':
            for p in fc.keyframe_points:
                if p.co.x>=fr(78):
                    amount=ramp(p.co.x,fr(78),fr(79));v=delta[fc.array_index]*amount;p.co.y+=v;p.handle_left.y+=v;p.handle_right.y+=v
for o in bpy.data.objects:
    if o.name.startswith('萌宠三色星光_'):
        for fc in curves(o):
            if fc.data_path=='location':
                for p in fc.keyframe_points:p.co.y+=delta[fc.array_index];p.handle_left.y+=delta[fc.array_index];p.handle_right.y+=delta[fc.array_index]

def ht(w,z=0):return lambda f:head(w)+Vector((0,0,z))
def avg(*who,z=0):return lambda f:sum((head(w) for w in who),Vector())/len(who)+Vector((0,0,z))
def prop(w,z=0):return lambda f:ob(w).matrix_world.translation+Vector((0,0,z))
def fixed(p):return lambda f:Vector(p)
def change(r,target,offset,lens=50,motion=(0,0,0),style=None):
    cam=ob(r['camera']);cam.animation_data_clear();cam.rotation_mode='QUATERNION';cam.data.lens=lens;focus=cam.data.dof.focus_object;focus.animation_data_clear();last=None
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update();t=Vector(target(f));p=Vector(offset(f)) if callable(offset) else t+Vector(offset);p+=Vector(motion)*ramp(f,r['start'],r['end']);q=(t-p).to_track_quat('-Z','Y')
        if last and q.dot(last)<0:q.negate()
        last=q.copy();key(cam,'location',p,f);key(cam,'rotation_quaternion',q,f);key(focus,'location',t,f)
    r['lens']=lens
    if style:r['style']=style
    cam.data.dof.aperture_fstop=2.8 if r['source_shot'] in [79,80,81,82] else (4 if lens>=60 else 5.6);r['fstop']=cam.data.dof.aperture_fstop

for r in rows:
    i=r['source_shot'];coverage=r['coverage'];n=r['id']
    if i==2:change(r,fixed((0,11,4.7)),fixed((.65,-1.8,1.25)),24,(.1,.15,.08))
    if i==8:change(r,ht('严诺一',-.1),lambda f:head('严诺一')+Vector((-1.7,2.1,.15+1.5*(1-ramp(f,235,276)))),55,style='close')
    if n==11:change(r,ht('桃子',-.05),(-1.5,2.2,.45),60)
    if n==12:change(r,ht('欧阳雪',-.15),(2.5,-1.5,.25),50)
    if n==16:change(r,ht('欧阳雪',-.16),(3,.7,.3),40)
    if n==17:change(r,ht('桃子',-.05),(-1.4,2.5,.15),60)
    if n==18:change(r,avg('欧阳雪','桃子',z=-.15),(4,.5,.3),38)
    if i==15:change(r,ht('桃子',-.05),(-1.7,2.3,.1),60)
    if i==16:change(r,fixed((.1,-2,1.25)),fixed((0,4.5,2.4)),22)
    if i==17:change(r,ht('桃子',-.05),(-1.5,2.35,.1),60)
    if i==18:change(r,ht('严诺一',-.12),(-1.6,-2.3,.2),55)
    if i==19 and coverage=='主镜':change(r,ht('桃子',-.20),(-1.2,3.5,.2),50)
    if i==19 and coverage!='主镜':change(r,ht('严诺一',-.12),(-1.6,-2.5,.15),55)
    if i==20:change(r,avg('欧阳雪','严诺一',z=-.18),(0,4.5,.25),38)
    if i==24:change(r,fixed((0,6,3.5)),fixed((7,-5,2.8)),24,(-.7,.3,0))
    if i==32 and r['subject']=='桃子':change(r,ht('桃子',-.16),(-1.25,-2.7,.12),55)
    if i==34:change(r,avg(*girls,z=-.35),lambda f:Vector((-1,-7,1.8))+Vector((1.1,.35,0))*ramp(f,r['start'],r['end']),38)
    if i==36 and coverage=='主镜':change(r,prop('信号精灵_整体移动',.8),(-4,.8,.3),38)
    if i==38:change(r,avg('欧阳雪','严诺一',z=-.35),(-2.5,-4.5,.2),45)
    if i==39 and coverage!='主镜':change(r,ht('热搜精灵',-.15),(-.8,2.8,.2),55)
    if i==43:change(r,ht('路人01',-.13),(1.1,2.5,.15),55)
    if i==52:change(r,prop('信号_录音机',.20),(-1.2,-.8,.3),50)
    if i==56 and n==67:change(r,prop('话筒头'),(.55,-.55,.06),65)
    if i==56 and n==68:
        change(r,avg(*girls,z=-.35),(0,-7.5,.3),35);r.update(title='三人持续唱跳承接净化',subject='三人',style='directed')
    if i==57:change(r,prop('话筒头'),(.5,-.8,.08),70)
    if i==68:change(r,ht('桃子',-.08),(2,1.5,.2),60,style='close')
    if i==69 and coverage!='主镜':change(r,ht('桃子',-.04),(-.7,-2.4,.1),65,style='close')
    if i==72:change(r,ht('欧阳雪',-.13),(-1.1,-2.5,.18),60)
    if i==74:change(r,avg(*guards,z=-.2),(6,-1.6,.5),30,(-.3,-.2,0))
    if i==79:change(r,ht('粉桃'),(-.5,-.25,.26),65)
    if i in [80,81,82]:
        offset={80:(-.6,-.6,.32),81:(-.65,-.22,.36),82:(-.5,-.12,.36)}[i]
        change(r,fixed(tuple(newcenter+Vector((0,0,.13)))),offset,60 if i==80 else 65)
    if i==83:
        def stars(f):
            visible=[o.matrix_world.translation for o in bpy.data.objects if o.name.startswith('萌宠三色星光_') and o.scale.x>.002]
            return sum(visible,Vector())/len(visible) if visible else newcenter+Vector((0,0,.15))
        change(r,stars,(.8,-2.4,.65),32)
    if i==84:
        def stars(f):return sum((o.matrix_world.translation for o in bpy.data.objects if o.name.startswith('萌宠三色星光_')),Vector())/48
        change(r,stars,fixed((1.1,-9,2.1)),32)

# Rebuild names/markers only for renamed coverage; user ordinary notes are untouched.
for r in rows:
    cam=ob(r['camera']);cam.name='CAM_%03d_%s'%(r['id'],r['title']);r['camera']=cam.name;cam['角色视角']=r['view'];cam['运动动机']=r['motive']
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
for r in rows:
    m=s.timeline_markers.new('%03d_%s'%(r['id'],r['title']),frame=r['start']);m.camera=ob(r['camera'])
for o in bpy.data.objects:
    for fc in curves(o):
        for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v09_导演重排修正_终检中';s.frame_set(1);s.camera=ob(rows[0]['camera'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v09.blend'))
(OUT/'镜头表_v09.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v09画面修正记录.json').write_text(json.dumps(dict(foot_support_samples=footproof,fixes=['倒地降至地面并加大躯干转角；诺一提前起身','对话用实际世界方向重排目光与身体，不延用站向','群像与数字精灵执行区避开前景遮挡','街头冲突清理旧动作，听歌后停止','萌宠相抵移到舞台前净空，不与诺一手臂重叠','星光镜头跟实际光点均值上移，结束看向夜空']),ensure_ascii=False,indent=2),encoding='utf-8')
print('V09_SAVED',len(rows),flush=True)
