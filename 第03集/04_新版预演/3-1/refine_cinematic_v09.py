import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_电影化关系运镜与对白_v09.blend'
if OUT.exists():raise RuntimeError('Preserve saved version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v08.blend'))
s=bpy.context.scene
for m in bpy.data.materials:
    if m.name.startswith('新版'):
        m.use_nodes=True
        for node in m.node_tree.nodes:
            if node.type=='BSDF_PRINCIPLED':
                node.inputs['Base Color'].default_value=m.diffuse_color
                node.inputs['Roughness'].default_value=.7
                node.inputs['Metallic'].default_value=0
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def way(f,points):
    if f<=points[0][0]:return Vector(points[0][1])
    for (a,p),(b,q) in zip(points,points[1:]):
        if f<=b:return Vector(p).lerp(Vector(q),ease((f-a)/(b-a)))
    return Vector(points[-1][1])
def scalar(f,pts):return way(f,[(x,(v,0,0)) for x,v in pts]).x
peach=bpy.data.objects['桃子_整体移动'];fox=bpy.data.objects['粉桃_整体移动'];ph=bpy.data.objects['桃子_头部朝向']
for fc in curves(ph):
    if fc.data_path=='rotation_euler' and fc.array_index==0:
        for k in fc.keyframe_points:
            if round(k.co.x) in [183,205]:k.co.y=-.75
        fc.update()
for f in range(145,434):
    s.frame_set(f)
    local=way(f,[(145,(-.27,.045,1.17)),(173,(-.235,.025,1.065)),(188,(-.235,.025,1.065)),(197,(-.28,.04,1.075)),(207,(-.235,.025,1.065)),(238,(-.28,.06,1.11)),(409,(-.28,.06,1.11)),(433,(-.28,.06,1.11))])
    pos=peach.matrix_world@local
    target=peach.matrix_world@Vector((0,0,1.2)) if f<413 else Vector((1.26,7.1,1.5))
    fox.location=pos;fox.rotation_euler.z=-math.atan2(target.x-pos.x,target.y-pos.y)
    fox.keyframe_insert(data_path='location',frame=f);fox.keyframe_insert(data_path='rotation_euler',frame=f)
def h(n):return fox.matrix_world@Vector((0,.025,.14)) if n=='粉桃' else bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
rows=json.loads((P/'电影化_v08_镜头清单.json').read_text(encoding='utf-8'))
def patch(i,fn):
    r=rows[i-1];cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
    for f in range(r['start'],r['end']+1):
        s.frame_set(f);pos,t,focus=fn(f);cam.location=pos;cam.rotation_quaternion=(t-pos).to_track_quat('-Z','Y');fo.location=focus
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
def persuade(f):
    p=way(f,[(169,(5.2,4.7,1.50)),(205,(5.18,4.65,1.45)),(264,(5.15,4.60,1.48))])
    q=scalar(f,[(169,.35),(185,.62),(208,.62),(241,.22),(264,.22)])
    t=h('桃子').lerp(h('粉桃'),q)-Vector((0,0,.025));w=scalar(f,[(169,0),(183,1),(205,1),(229,0),(264,0)])
    return p,t,h('桃子').lerp(h('粉桃'),w)
def rescue(f):
    p=way(f,[(409,(5.35,4.2,1.6)),(433,(4.5,4.8,1.75)),(451,(2.4,5.4,1.75)),(463,(1.95,5.6,1.65))]);return p,h('粉桃'),h('粉桃')
patch(3,persuade);patch(6,rescue)
for o in [fox,ph]+[bpy.data.objects[rows[i-1]['camera']] for i in [3,6]]:
    for fc in curves(o):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
s['当前交付']='v09电影化关系运镜与对白；14镜/62秒；彩色身份+真实景深'
bpy.data.texts['v08_电影化修改说明'].write('\nv09：按节点类型设置身份色，修正中文节点名称导致渲染全白；粉桃头部更贴近衣服边缘，两次微退/再贴近指示劝阻。桃子低头回应后收手。\n')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v09_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
folder=P/'电影化审核_v09';folder.mkdir(exist_ok=True)
for f in [24,63,112,184,224,286,334,487,590,720,813,884,945,965,1010,1090,1260,1321,1353,1382,1442,1476]:
    r=next(x for x in rows if x['start']<=f<=x['end']);s.frame_set(f);s.camera=bpy.data.objects[r['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(r['number'],f)));bpy.ops.render.render(write_still=True)
print('CINEMATIC_V09_READY')
