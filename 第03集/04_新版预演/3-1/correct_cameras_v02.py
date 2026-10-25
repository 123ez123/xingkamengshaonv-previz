import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_摄影机与临时对白_v02.blend'
if OUT.exists():raise RuntimeError('Preserve existing output')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v01.blend'))
s=bpy.context.scene
def curves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
fox=bpy.data.objects['粉桃_整体移动']
updates={143:(4.1,3.85,1.29),196:(4.15,3.9,1.29),409:(4.15,3.9,1.29),427:(4.15,3.9,1.29),433:(4.15,3.9,1.29)}
for fc in curves(fox):
    if fc.data_path=='location':
        for k in fc.keyframe_points:
            f=round(k.co.x)
            if f in updates:k.co.y=updates[f][fc.array_index]
    if fc.data_path=='rotation_euler' and fc.array_index==2:
        for k in fc.keyframe_points:
            f=round(k.co.x)
            if f in updates:
                p=updates[f];t=(4.45,3.5) if f<=409 else (1.26,6.9)
                k.co.y=-math.atan2(t[0]-p[0],t[1]-p[1])
    fc.update()
rows=json.loads((P/'新版摄影机_v01_镜头清单.json').read_text(encoding='utf-8'))
def head(n):
    if n=='粉桃':return fox.matrix_world@Vector((0,.025,.14))
    return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def group(ns):return sum((head(n) for n in ns),Vector())/len(ns)
def pose(pos,target):return Vector(pos),Vector(target)
def patch(num,fn,lens=None):
    row=rows[num-1];cam=bpy.data.objects[row['camera']];focus=cam.data.dof.focus_object
    if lens:cam.data.lens=lens;row['lens']=lens
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);p,t=fn(f);cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');focus.location=t
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);focus.keyframe_insert(data_path='location',frame=f)
patch(5,lambda f:pose(head('粉桃')+Vector((.70,.12,.05)),head('粉桃')),65)
patch(13,lambda f:pose(head('粉桃')+Vector((.35,.80,.03)),head('粉桃')),70)
# Portrait cameras stay on their established side while the performer turns.
for num,n in [(6,'桃子'),(8,'桃子'),(9,'桃子'),(12,'桃子')]:
    cam=bpy.data.objects[rows[num-1]['camera']];focus=cam.data.dof.focus_object
    # The pet path correction alone clears these face closeups; retain approved camera language.
    pass
s.frame_set(841);water=head('水仙花精灵');initial=bpy.data.objects[rows[19]['camera']].matrix_world.translation.copy()
patch(20,lambda f:pose(initial,head('水仙花精灵')))
patch(21,lambda f:pose(head('男生A')+Vector((.6,.08,.16)),head('桃子')),35)
def missile(f):
    a=Vector((3.75,3.85,1.45));b=Vector((6.45,6.75,1.25));d=(b-a).normalized();p=a.lerp(b,(f-937)/7)+d*.16
    return p,p+d*2
patch(22,missile)
patch(25,lambda f:pose(head('男生C')+Vector((-.95,-.95,.08)),head('男生C')-Vector((0,0,.04))),50)
patch(28,lambda f:pose(group(['男生A','男生B'])+Vector((.9,-1.7,.08)),group(['男生A','男生B'])-Vector((0,0,.05))),50)
patch(29,lambda f:pose(head('男生C')+Vector((.4,.75,.06)),head('男生C')),50)
def c_run(f):
    p=head('男生C');cam=p+Vector((.7,-.65,.08));cam.x=min(cam.x,8.02)
    return cam,p-Vector((0,0,.04))
patch(30,c_run)
patch(32,lambda f:pose((7.95,6.82,1.66),head('男生C')),50)
patch(34,lambda f:pose((7.61,6.95,1.8),head('桃子')),50)
# 34 shots in the actual table; fix the descriptive count.
s['当前阶段']='3-1剧情摄影机+临时原对白；34镜，62秒，24fps，16:9'
txt=bpy.data.texts['分镜与临时对白说明'];txt.from_string(txt.as_string().replace('33镜/62秒','34镜/62秒')+'\nv02审核修正：粉桃绕飞保持桃子自身左肩侧，避免遮脸；修改肩后机位、双人对白层次、冲门机位和弹丸视点。8条配音时间与内容不变。\n')
for strip in s.sequence_editor.strips:
    if strip.type=='SOUND' and strip.name.startswith('临时对白_04'):strip.volume=1.25
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'新版摄影机_v02_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('CORRECTED_V02')
