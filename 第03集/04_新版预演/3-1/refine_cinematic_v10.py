import bpy,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_电影化关系运镜与对白_v10.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v09.blend'))
s=bpy.context.scene;rows=json.loads((P/'电影化_v09_镜头清单.json').read_text(encoding='utf-8'))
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
def scalar(f,pts):return way(f,[(f,(x,0,0)) for f,x in pts]).x
def h(n):return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
def patch(num,fn):
    r=rows[num-1];cam=bpy.data.objects[r['camera']];focus=cam.data.dof.focus_object
    for f in range(r['start'],r['end']+1):
        s.frame_set(f);p,t,fo=fn(f);cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');focus.location=fo
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);focus.keyframe_insert(data_path='location',frame=f)
    for o in [cam,focus]:
        for fc in curves(o):
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def dodge(f):
    p=way(f,[(944,(7.3,4.1,1.6)),(952,(7.25,4.0,1.63)),(970,(7.1,3.6,1.65)),(984,(7.1,3.5,1.7)),(1032,(7.2,3.0,1.75))])
    c=h('男生C')-Vector((0,0,.20));ab=group(['男生A','男生B'])-Vector((0,0,.28));u=scalar(f,[(944,0),(952,0),(970,1),(984,1),(1032,1)]);t=c.lerp(ab,u)
    if f>984:t=t.lerp(group(['男生A','男生B','男生C'])-Vector((0,0,.3)),ease((f-984)/48))
    return p,t,t
def whisper(f):
    p=way(f,[(1201,(6.7,3.4,1.6)),(1286,(6.85,3.55,1.6)),(1321,(7.15,4.6,1.65)),(1344,(7.15,4.6,1.65))])
    ab=h('男生A').lerp(h('男生B'),.70)-Vector((0,0,.08));u=scalar(f,[(1201,0),(1281,0),(1319,1),(1344,1)])
    return p,ab.lerp(h('男生C'),u),h('男生B').lerp(h('男生C'),u)
patch(10,dodge);patch(13,whisper)
fox=bpy.data.objects['粉桃_整体移动']
for f,scale in [(1,1),(463,1),(464,0),(1488,0)]:
    fox.scale=(scale,scale,scale);fox.keyframe_insert(data_path='scale',frame=f)
for fc in curves(fox):
    if fc.data_path=='scale':
        for k in fc.keyframe_points:k.interpolation='CONSTANT'
s['当前交付']='v10电影化关系运镜与对白；14镜/62秒；三男生错落躲闪、关系拉焦与连续发现'
bpy.data.texts['v08_电影化修改说明'].write('\nv10：躲闪镜头后退，完整读倾身、位移与错位；低语镜头侧移避开A遮住B；粉桃离开后隐藏，不在走廊外原地悬停。\n')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v10_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
folder=P/'电影化审核_v10';folder.mkdir(exist_ok=True)
for f in [945,952,965,976,1010,1201,1260,1321]:
    r=next(x for x in rows if x['start']<=f<=x['end']);s.frame_set(f);s.camera=bpy.data.objects[r['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(r['number'],f)));bpy.ops.render.render(write_still=True)
print('CINEMATIC_V10_READY')
