import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_摄影机与临时对白_v03.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v02.blend'))
s=bpy.context.scene
rows=json.loads((P/'新版摄影机_v02_镜头清单.json').read_text(encoding='utf-8'))
def curves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
fox=bpy.data.objects['粉桃_整体移动']
for fc in curves(fox):
    if fc.data_path=='location' and fc.array_index<2:
        for k in fc.keyframe_points:
            if round(k.co.x) in [143,196,409,427,433]:k.co.y=(4.18,3.7)[fc.array_index]
    if fc.data_path=='rotation_euler' and fc.array_index==2:
        for k in fc.keyframe_points:
            f=round(k.co.x)
            if f in [143,196,409,427,433]:
                t=(4.45,3.5) if f<=409 else (1.26,6.9);k.co.y=-math.atan2(t[0]-4.18,t[1]-3.7)
    fc.update()
def h(n):return (fox.matrix_world@Vector((0,.025,.14))) if n=='粉桃' else bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def patch(num,fn,lens=None):
    r=rows[num-1];cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
    if lens:cam.data.lens=lens;r['lens']=lens
    for f in range(r['start'],r['end']+1):
        s.frame_set(f);p,t=fn(f);cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');fo.location=t
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
def pet_and_peach(f):
    hd=bpy.data.objects['桃子_头部朝向'];forward=hd.matrix_world.to_quaternion()@Vector((0,1,0));right=Vector((forward.y,-forward.x,0));p=h('桃子')
    return p+forward*1.35+right*.4+Vector((0,0,.05)),(p+h('粉桃'))/2-Vector((0,0,.055))
patch(5,pet_and_peach,50)
patch(13,lambda f:(h('粉桃')+Vector((.35,.8,.03)),h('粉桃')),70)
patch(25,lambda f:(h('男生C')+Vector((-.3,-1.25,.06)),h('男生C')-Vector((0,0,.04))),50)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.data.texts['分镜与临时对白说明'].write('\nv03：粉桃更贴近桃子自身左肩侧，阻止镜头同时读到桃子与粉桃；修正25镜被男B挡住的问题。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'新版摄影机_v03_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('REFINED_V03')
