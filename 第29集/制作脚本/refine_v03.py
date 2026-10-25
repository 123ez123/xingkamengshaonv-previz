import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v02.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def frame(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
fixes=[]
for who in ['粉桃','冰果','紫珞']:
    for side in [-1,1]:
        eye=bpy.data.objects[who+'_眼'+str(side)]
        for fc in list(curves(eye)):
            if fc.data_path=='scale':
                size=(.007,.005,.009)[fc.array_index]
                for p in fc.keyframe_points:p.co.y*=size;p.handle_left.y*=size;p.handle_right.y*=size
        eye.scale=(.007,.005,.009)
        fixes.append('pet_eye_real_scale:'+eye.name)

# Joint local front is -Y; the arm flexion sign must follow it.
for o in bpy.data.objects:
    if '_肩' not in o.name and '_肘' not in o.name:continue
    fcs=curves(o);has=False
    for fc in fcs:
        if fc.data_path=='rotation_euler' and fc.array_index==0:
            has=True
            for p in fc.keyframe_points:p.co.y*=-1;p.handle_left.y*=-1;p.handle_right.y*=-1
    if not has:o.rotation_euler.x*=-1
fixes.append('all_arm_flexion_follows_local_front')
for side in [-1,1]:
    for suffix,angle in [('_肩',-1.1),('_肘',-1.7)]:
        o=bpy.data.objects['路人01'+suffix+str(side)]
        for fc in curves(o):
            if fc.data_path=='rotation_euler' and fc.array_index==0:
                for p in fc.keyframe_points:
                    if p.co.x>=frame(47):p.co.y=angle;p.handle_left.y=angle;p.handle_right.y=angle

bpy.data.objects['苍冥夜_竖瞳眼底'].location.y=-1.60
bpy.data.objects['苍冥夜_瞳孔'].location.y=-1.72
fixes.append('villain_eye_outside_cloud_front_surface')

r=R[54];cam=bpy.data.objects[r['camera']];cam.data.lens=45;r['lens']=45
for f in [r['start'],r['end']]:
    cam.location=(145,-7.4,2);target=Vector((145,0,2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
fixes.append('ranking_page_entire_title_visible')

for r in rows:
    if r['style'] not in ['recorder','typing','microphone']:continue
    if r['style']=='microphone':targetobj=bpy.data.objects['话筒头']
    elif r['style']=='recorder':targetobj=bpy.data.objects['信号_录音机']
    else:targetobj=bpy.data.objects['热搜精灵_手机']
    cam=bpy.data.objects[r['camera']];cam.data.lens=55;r['lens']=55
    for f,part in [(r['start'],0),(r['end'],1)]:
        s.frame_set(f);bpy.context.view_layer.update();target=targetobj.matrix_world.translation.copy()
        cam.location=target+Vector((.30,-1.35,.20));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
        cam.data.dof.focus_object.location=target;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
    fixes.append('prop_actual_world_focus:'+str(r['id']))

for o in bpy.data.objects:
    for fc in curves(o):
        for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']];s['当前版本']='v03_实际截图修正_待二次审核'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v03.blend'))
(OUT/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v03画面修正记录.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2),encoding='utf-8')
print('V03_SAVED',flush=True)
