import bpy,math,json,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v02.blend'));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
human=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪'];pets=['粉桃','紫珞','冰果']
roots={n:bpy.data.objects[n+'_整体移动'] for n in human+pets};heads={n:bpy.data.objects[n+'_头部朝向'] for n in human+pets};phone=bpy.data.objects['男C_手机_持握目标']
P0=Vector((4.45,3.5,0));NP=Vector((2.25,5.2,0));hugdir=(NP-P0).normalized();hugside=Vector((hugdir.y,-hugdir.x,0))
names=['st','en','mid','ease','way','val','yaw','key','linear','h','fw','close','group','between','camera_pose']
tree=ast.parse((P/'build_previs.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'<shared>','exec'))
def curves(o):
    ad=o.animation_data
    if not ad:return
    for l in ad.action.layers:
        for stp in l.strips:
            bag=stp.channelbag(ad.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
# No one waits visibly through the corridor windows before the scripted entrance.
for n in ['严诺一','欧阳雪']+pets:
    o=roots[n]
    for fc in list(curves(o)):
        if fc.data_path=='scale':
            ad=o.animation_data
            for l in ad.action.layers:
                for stp in l.strips:
                    bag=stp.channelbag(ad.action_slot)
                    if bag and fc in list(bag.fcurves):bag.fcurves.remove(fc)
    pts=[(1,0),(st(16)-1,0),(st(16),1)]
    if n in ['欧阳雪','冰果']:pts += [(en(23)+8,1),(en(23)+9,0),(N,0)]
    else:pts += [(N,1)]
    for f,v in pts:o.scale=(v,v,v);key(o,f,('scale',))
    for fc in curves(o):
        if fc.data_path=='scale':
            for k in fc.keyframe_points:k.interpolation='CONSTANT'
fox=roots['粉桃']
for f in range(st(16),en(17)+1):
    s.frame_set(f);bpy.context.view_layer.update();endpos=roots['桃子'].matrix_world@Vector((-.28,.04,1.27))
    fox.location=way(f,[(st(16),(1.42,8.0,1.40)),(st(16)+15,(1.42,6.65,1.45)),(en(16),(3.0,6.0,1.45)),(st(17)+9,(3.8,5.7,1.45)),(en(17),endpos)],False);key(fox,f,('location',))
linear(fox)
# A tear insert lands visibly in front of the feet, rather than under the body.
tear=bpy.data.objects['黑灵碎片_随泪落下_位置示意'];landing=None
for f in range(st(58),en(58)+1):
    s.frame_set(f);bpy.context.view_layer.update();front=fw('桃子');right=Vector((front.y,-front.x,0));landing=roots['桃子'].location+front*.26+right*.10;landing.z=.023
    source=heads['桃子'].matrix_world@Vector((.03,.13,-.03));tear.location=source.lerp(landing,(f-st(58))/(en(58)-st(58)));key(tear,f,('location',))
linear(tear)
changed=[13,15,18,25,50,51,58,74]
for row in rows:
    if row['id'] not in changed:continue
    cam=bpy.data.objects[row['camera']];focus=cam.data.dof.focus_object
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update();i=row['id'];p,t,fo,lens,ap=camera_pose(row,f)
        if i==13:
            u=ease((f-(st(13)+30))/20);p=Vector((7.45,4.20,1.10+.35*u));t=Vector((6.25,4.81,.24)).lerp(h('桃子'),u);fo=t;lens=40
        elif i==15:p=Vector((6.10,6.15,1.55));t=h('桃子');fo=t;lens=50
        elif i in [18,25]:p,t,fo,lens,ap=close('严诺一',1.8,-.35,.02,60,0)
        elif i in [50,51]:
            p,t,fo,lens,ap=close('严诺一',1.30,-.75,.04,50 if i==50 else 65,.09 if i==50 else 0)
        elif i==58:
            front=fw('桃子');right=Vector((front.y,-front.x,0));t=roots['桃子'].location+front*.26+right*.10;t.z=.023;p=t+right*.65+front*.10+Vector((0,0,.20));fo=t;lens=50;ap=5.6
        else:
            p=Vector((7.75,5.55,1.20));t=h('男生C').lerp(phone.matrix_world.translation,.40);fo=h('男生C').lerp(phone.matrix_world.translation,ease((f-st(74))/(en(74)-st(74))));lens=50;ap=5.6
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();focus.location=fo;cam.data.lens=lens;cam.data.dof.aperture_fstop=ap;key(cam,f);key(focus,f,('location',))
    linear(cam);linear(focus);row['lens']=cam.data.lens;row['fstop']=cam.data.dof.aperture_fstop
# Make the evidence phone legible as a phone against the neutral room.
m=phone.data.materials[0].copy();m.name='男C手机_深色背壳';m.diffuse_color=(.045,.055,.08,1)
for node in m.node_tree.nodes:
    if node.type=='BSDF_PRINCIPLED':node.inputs['Base Color'].default_value=m.diffuse_color
phone.data.materials[0]=m

# Keep only the scripted bodily hits. Near misses use quarter-frame swept samples.
events=json.loads((P/'球茎事件.json').read_text(encoding='utf-8'));parts=[bpy.data.objects['严诺一_头'],bpy.data.objects['严诺一_躯干']];repair=[]
for ev in events:
    if ev['kind']!='miss':continue
    b=bpy.data.objects[ev['name']];a=ev['start'];end=ev['arrival'];start=Vector(ev['origin']);old=Vector(ev['target']);cache=[]
    for q in range(33):
        f=a+q*.25;s.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        cache.append([(part.matrix_world.inverted().copy(),min(part.matrix_world.to_3x3().col[k].length for k in range(3))) for part in parts])
    choices=[old]+[old+Vector((dx,0,dz)) for dz in [.15,.30,.45] for dx in [0,.18,-.18,.35,-.35]]
    chosen=None
    for target in choices:
        after=target+(target-start).normalized()*.75;okay=True
        for q,pose in enumerate(cache):
            dt=q*.25;pos=start.lerp(target,min(1,dt/5)) if dt<=5 else target.lerp(after,(dt-5)/3)
            for inv,axis in pose:
                if (inv@pos).length<1+.072/axis+.03:okay=False;break
            if not okay:break
        if okay:chosen=target;break
    if chosen is None:raise RuntimeError('No safe near-miss '+b.name)
    after=chosen+(chosen-start).normalized()*.75
    for f,pos in [(a,start),(end,chosen),(end+3,after),(end+4,after),(N,after)]:b.location=pos;key(b,f,('location',))
    linear(b);ev['target']=list(chosen);repair.append(dict(ball=b.name,changed=(chosen-old).length>.001,old=list(old),target=list(chosen),quarter_frame_samples=33))
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'球茎事件.json').write_text(json.dumps(events,ensure_ascii=False,indent=2),encoding='utf-8');(P/'攻击避闪修正.json').write_text(json.dumps(repair,ensure_ascii=False,indent=2),encoding='utf-8')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s['制作状态']='完整摄影与动作修正v03，待最终空间声音核验与连续粗剪'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v03.blend'),relative_remap=False)
dst=P/'关键终查_v03';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
checks={13:[st(13),st(13)+18,st(13)+30,mid(13),en(13)],15:[st(15),mid(15),en(15)],16:[st(16),mid(16),en(16)],17:[st(17),mid(17),en(17)],18:[mid(18)],25:[mid(25)],50:[mid(50)],51:[st(51),mid(51),en(51)],53:[st(53),mid(53),en(53)],58:[mid(58),en(58)],74:[st(74)+8,mid(74),en(74)]}
for i,fs in checks.items():
    for f in fs:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(i,f)));bpy.ops.render.render(write_still=True)
print('V03_READY')
