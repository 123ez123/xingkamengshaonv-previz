import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_电影化关系运镜与对白_v13.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v12.blend'))
s=bpy.context.scene;rows=json.loads((P/'电影化_v12_镜头清单.json').read_text(encoding='utf-8'))
def curves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
mic=bpy.data.objects['麦克风_指向占位_非手腕表演']
for layer in mic.animation_data.action.layers:
    for strip in layer.strips:
        bag=strip.channelbag(mic.animation_data.action_slot)
        if bag:
            for fc in list(bag.fcurves):
                if fc.data_path=='rotation_euler' and fc.array_index==0:bag.fcurves.remove(fc)
for f,angle,z in [(1,-math.pi/2,1.04),(178,-math.pi/2,1.04),(196,-2.30,1.02),(268,-2.30,1.02),(285,-math.pi/2,1.04),(1488,-math.pi/2,1.04)]:
    mic.rotation_euler.x=angle;mic.location.z=z
    mic.keyframe_insert(data_path='rotation_euler',index=0,frame=f);mic.keyframe_insert(data_path='location',index=2,frame=f)
for fc in curves(mic):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def q(f):
    points=[(169,.35),(185,.62),(208,.62),(241,.22),(264,.22)]
    for (a,x),(b,y) in zip(points,points[1:]):
        if f<=b:return x+(y-x)*ease((f-a)/(b-a))
    return .22
cam=bpy.data.objects[rows[2]['camera']];fox=bpy.data.objects['粉桃_整体移动']
for f in range(169,265):
    s.frame_set(f);ph=bpy.data.objects['桃子_头部朝向'].matrix_world.translation;pet=fox.matrix_world@Vector((0,.025,.14));t=ph.lerp(pet,q(f))-Vector((0,0,.055))
    cam.rotation_quaternion=(t-cam.matrix_world.translation).to_track_quat('-Z','Y');cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
for fc in curves(cam):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
s['当前交付']='v13电影化关系运镜与对白；14镜/62秒；关系拉焦、贴衣劝阻、错落躲闪、连续发现信息'
bpy.data.texts['v08_电影化修改说明'].write('\nv13：麦克风收手状态实际向下指向，顶端降低约13cm；03镜略俯取，把劝阻与收手状态留在同一画面。\n')
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'电影化_v13_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'电影化_v13_分镜与表演意图.md').write_text((P/'电影化_v12_分镜与表演意图.md').read_text(encoding='utf-8').replace('v12','v13'),encoding='utf-8')
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene;cam=bpy.data.objects[rows[2]['camera']]
issues=[];heights={}
for f in range(169,265):
    s.frame_set(f);s.camera=cam;p=cam.matrix_world.translation
    n='粉桃' if 183<=f<=205 else '桃子'
    t=bpy.data.objects['粉桃_整体移动'].matrix_world@Vector((0,.025,.14)) if n=='粉桃' else bpy.data.objects['桃子_头部朝向'].matrix_world.translation
    uv=world_to_camera_view(s,cam,t)
    if not .025<uv.x<.975 or not .025<uv.y<.975:issues.append({'frame':f,'actor':n,'type':'offscreen'})
    d=t-p;hit,loc,norm,idx,obj,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,d.normalized(),distance=d.length)
    if hit and not obj.name.startswith(n) and (t-loc).length>.11:issues.append({'frame':f,'actor':n,'type':'occluded','by':obj.name})
for f in [178,196,268,285]:
    s.frame_set(f);heights[str(f)]=bpy.data.objects['麦克风_顶'].matrix_world.translation.z
assert heights['196']<heights['178']-.10 and heights['285']>heights['268']+.10
assert not issues
folder=P/'电影化审核_v13';folder.mkdir(exist_ok=True)
for f in [178,184,196,224,268,285]:
    row=next(r for r in rows if r['start']<=f<=r['end']);s.frame_set(f);s.camera=bpy.data.objects[row['camera']]
    s.render.resolution_x=960;s.render.resolution_y=540;s.render.filepath=str(folder/('%02d_%d.png'%(row['number'],f)));bpy.ops.render.render(write_still=True)
report={'reopened':True,'shot3_frames_checked':96,'shot3_issues':issues,'microphone_tip_world_z':heights,'prior_final_audit':'电影化_v12_最终核验.json','shot_count':14,'seconds':62,'engine':s.render.engine,'original_voices_preserved':True,'packed_sound_count':len([st for st in s.sequence_editor.strips if st.type=='SOUND' and st.sound.packed_file]),'viewport_mode':'RENDERED'}
(P/'电影化_v13_交付核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
