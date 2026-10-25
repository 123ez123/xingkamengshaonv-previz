import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v03.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def frame(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
fixes=[]
cloud=bpy.data.objects['苍冥夜_云团根']
for fc in curves(cloud):
    if fc.data_path=='location' and fc.array_index==1:
        for key in fc.keyframe_points:
            if key.co.x>=frame(66,1):key.co.y=6.7;key.handle_left.y=6.7;key.handle_right.y=6.7
fixes.append('cloud_stops_at_guard_line_does_not_swallow_defender_faces')

# The short reply goes toward Clivia; keep the camera on the free flank of the cloud.
head=bpy.data.objects['冰箭精灵_头部朝向']
for f,yaw in [(1,0),(frame(69,1)-6,0),(frame(70),1.0),(frame(70,1),1.0),(frame(71,.5),0)]:
    head.rotation_euler.z=yaw;head.keyframe_insert('rotation_euler',frame=f)
r=R[70];cam=bpy.data.objects[r['camera']]
for f in [r['start'],r['end']]:
    s.frame_set(f);bpy.context.view_layer.update();target=head.matrix_world.translation.copy();cam.location=target+Vector((-1.8,.9,.12));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.focus_object.location=target;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
fixes.append('ice_arrow_reply_eye_line_to_clivia_and_clear_flank_camera')

r=R[47];cam=bpy.data.objects[r['camera']];cam.data.lens=60;r['lens']=60
for f in [r['start'],r['end']]:
    s.frame_set(f);bpy.context.view_layer.update();target=bpy.data.objects['路人01_头部朝向'].matrix_world.translation.copy();cam.location=target+Vector((-1.30,1.90,.08));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.focus_object.location=target;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
fixes.append('crying_citizen_front_side_coverage_instead_of_back')

center=Vector((-.05,-1.65,1.50))
for idx,who in enumerate(['粉桃','冰果','紫珞']):
    o=bpy.data.objects[who+'_整体移动'];a=idx*math.tau/3;dest=center+Vector((.068*math.cos(a),.068*math.sin(a),0))
    for f in [frame(81),s.frame_end]:o.location=dest;o.keyframe_insert('location',frame=f)
for i in [78,79]:
    r=R[i];cam=bpy.data.objects[r['camera']]
    for f in [r['start'],r['end']]:
        s.frame_set(f);bpy.context.view_layer.update();head=bpy.data.objects['粉桃_头部朝向'];target=head.matrix_world.translation.copy();front=head.matrix_world.to_quaternion()@Vector((0,-1,0));right=head.matrix_world.to_quaternion()@Vector((1,0,0));cam.location=target+front*.58+right*.17+Vector((0,0,.09));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.focus_object.location=target;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
fixes.append('pets_forehead_contact_radius_0.068m_and_front_idea_coverage')

# A character-driven explanation shot that keeps the listener in the frame edge.
r=R[14];cam=bpy.data.objects[r['camera']];cam.data.lens=50;r['lens']=50
for f in [r['start'],r['end']]:
    s.frame_set(f);bpy.context.view_layer.update();p=bpy.data.objects['欧阳雪_头部朝向'].matrix_world.translation.copy();target=p+Vector((.38,0,-.10));cam.location=target+Vector((1.2,-3.7,.18));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.focus_object.location=p;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
fixes.append('explanation_moves_from_remote_group_to_xue_and_listener_relation')
for o in bpy.data.objects:
    for fc in curves(o):
        for key in fc.keyframe_points:key.interpolation='LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']];s['当前版本']='v04_二次画面修正_自检中'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v04.blend'))
(OUT/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v04画面修正记录.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2),encoding='utf-8')
print('V04_SAVED',flush=True)
