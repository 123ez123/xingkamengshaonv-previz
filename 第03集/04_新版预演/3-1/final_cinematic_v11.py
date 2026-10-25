import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_电影化关系运镜与对白_v11.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v10.blend'))
s=bpy.context.scene;rows=json.loads((P/'电影化_v10_镜头清单.json').read_text(encoding='utf-8'))
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def way(f,ps):
    if f<=ps[0][0]:return Vector(ps[0][1])
    for (a,p),(b,q) in zip(ps,ps[1:]):
        if f<=b:return Vector(p).lerp(Vector(q),ease((f-a)/(b-a)))
    return Vector(ps[-1][1])
def scalar(f,ps):return way(f,[(f,(v,0,0)) for f,v in ps]).x
def h(n):return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
cam=bpy.data.objects[rows[9]['camera']];fo=cam.data.dof.focus_object
for f in range(944,1033):
    s.frame_set(f);p=way(f,[(944,(7.3,4.1,1.6)),(952,(7.25,4.0,1.63)),(970,(7.1,3.6,1.65)),(984,(7.1,3.5,1.7)),(1010,(7.2,3.0,1.75)),(1032,(7.2,3.0,1.75))])
    c=h('男生C')-Vector((0,0,.20));ab=group(['男生A','男生B'])-Vector((0,0,.28));u=scalar(f,[(944,0),(952,0),(970,1),(984,1),(1032,1)]);t=c.lerp(ab,u)
    if f>984:t=t.lerp(group(['男生A','男生B','男生C'])-Vector((0,0,.3)),ease((f-984)/24))
    cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');fo.location=t
    cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
# During the broad pan, interpolate optical distance rather than a world-space point through the camera.
master=bpy.data.objects[rows[6]['camera']];focus=master.data.dof.focus_object
for f in range(488,545):
    s.frame_set(f);p=master.matrix_world.translation;direction=master.matrix_world.to_quaternion()@Vector((0,0,-1));u=ease((f-495)/34)
    distance=(h('男生C')-p).length*(1-u)+(h('桃子')-p).length*u
    focus.location=p+direction*distance;focus.keyframe_insert(data_path='location',frame=f)
for o in [cam,fo,focus]:
    for fc in curves(o):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
s['当前交付']='v11电影化关系运镜与对白；14镜/62秒；真实关系拉焦、贴衣劝阻、错落倾身躲闪'
bpy.data.texts['v08_电影化修改说明'].write('\nv11：攻击余波的回退更早揭示男C；关系长镜移机时按光学距离过渡焦点，避免焦点从摄影机附近穿过造成全画面失焦。\n')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v11_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene
issues=[]
for f in range(944,1033):
    s.frame_set(f);cam=bpy.data.objects[rows[9]['camera']];s.camera=cam;p=cam.matrix_world.translation
    ns=['男生C'] if f<=952 else ['男生A','男生B'] if 970<=f<=984 else ['男生A','男生B','男生C'] if f>=1000 else []
    for n in ns:
        t=h(n);uv=world_to_camera_view(s,cam,t);d=t-p
        if not .025<uv.x<.975 or not .025<uv.y<.975:issues.append({'frame':f,'actor':n,'type':'offscreen','uv':list(uv)})
        hit,loc,norm,idx,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,d.normalized(),distance=d.length)
        if hit and not o.name.startswith(n) and (t-loc).length>.035:issues.append({'frame':f,'actor':n,'type':'occluded','by':o.name})
# Check proxy projectile versus the men's actual posed ellipsoids.
ball_contacts=[]
for f in range(937,1000):
    s.frame_set(f)
    for ball in [o for o in bpy.data.objects if o.name.startswith('球茎_') and o.type=='MESH']:
        if max(ball.scale)<.01:continue
        center=ball.matrix_world.translation
        radius=max(ball.scale)
        for n in ['男生A','男生B','男生C']:
            for part in ['_头','_身体','_整体下部']:
                o=bpy.data.objects[n+part];v=o.matrix_world.inverted()@center
                scales=o.matrix_world.to_scale();q=sum((v[i]/(1+radius/max(abs(scales[i]),.001)))**2 for i in range(3))
                if q<1:ball_contacts.append({'frame':f,'ball':ball.name,'actor_part':o.name,'expanded_ellipsoid_metric':q})
report={'reopened':True,'v10_full_audit':'电影化_v10_审核.json','revised_shot10_frames':89,'shot10_issues':issues,'projectile_conservative_contact_samples':ball_contacts,'focus_pan_note':'488—544帧按物距过渡，已移除摄影机附近虚焦跳变','sounds':len([x for x in s.sequence_editor.strips if x.type=='SOUND'])}
(P/'电影化_v11_复查.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
folder=P/'电影化审核_v11';folder.mkdir(exist_ok=True)
for f in [510,529,965,1000,1007,1032]:
    r=next(x for x in rows if x['start']<=f<=x['end']);s.frame_set(f);s.camera=bpy.data.objects[r['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(r['number'],f)));bpy.ops.render.render(write_still=True)
print(json.dumps(report,ensure_ascii=False))
