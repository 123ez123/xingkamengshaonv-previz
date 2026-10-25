import bpy,json,os
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
shots=json.load(open(os.path.join(out,'摄影机清单_18镜.json'),encoding='utf-8'))
def vec(x,y,z): return Vector((x,y,z))
# Correct initial quaternion keys: the mode switch in the first bake reset each
# camera's first quaternion to identity. Only the camera channels are edited.
for sh in shots:
    c=bpy.data.objects[sh['camera']]; c.rotation_mode='QUATERNION'
    s.frame_set(sh['start']+1); bpy.context.view_layer.update(); q=c.rotation_quaternion.copy()
    c.rotation_quaternion=q; c.keyframe_insert(data_path='rotation_quaternion',frame=sh['start'],group='视线与构图')
# Keep touchdown in the same shot as the airborne action.
shots[15]['end']=556; shots[15]['time_end']=556/24
shots[16]['start']=557; shots[16]['time_start']=556/24
for m in s.timeline_markers:
    if m.camera and m.camera.name==shots[16]['camera']: m.frame=557
for idx in (3,4,12,15,16):
    sh=shots[idx]; c=bpy.data.objects[sh['camera']]; c.rotation_mode='QUATERNION'
    if idx==3: c.data.lens=24; sh['lens']=24
    if idx==4: c.data.lens=24; sh['lens']=24
    for f in range(sh['start'],sh['end']+1):
        s.frame_set(f); bpy.context.view_layer.update()
        t=(f-1)/24; b=bpy.data.objects['CTRL_摩托01_整体移动'].matrix_world.translation
        h=bpy.data.objects['RIDER_01_头部朝向'].matrix_world@vec(0,0,.12)
        u=(f-sh['start'])/max(1,sh['end']-sh['start'])
        if idx==3: p=h+vec(-1.2,-.85,.15); target=h+vec(7,.9,1.2)
        elif idx==4: p=vec(4,-8,4.5); target=vec(4+5*u,0,3.6)
        elif idx==12: p=h+vec(1.65,-1.70,.15); target=h-vec(0,0,.025)
        elif idx==15: p=vec(10.7,-5.7,2.5); target=vec(8.1,0,3.1)
        else:
            anchor=b+vec(-.1,0,1.8); p=anchor+vec(2.1+.35*u,-2.6-.3*u,.28); target=anchor-vec(0,0,.12)
        c.location=p; c.rotation_quaternion=(target-p).to_track_quat('-Z','Y')
        c.keyframe_insert(data_path='location',frame=f,group='摄影机运动'); c.keyframe_insert(data_path='rotation_quaternion',frame=f,group='视线与构图')
    c['帧段']=f'{sh["start"]}—{sh["end"]}'
for sh in shots:
    c=bpy.data.objects[sh['camera']]
    for layer in c.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points: key.interpolation='LINEAR'
json.dump(shots,open(os.path.join(out,'摄影机清单_18镜.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
text=bpy.data.texts['摄影机清单_18镜.json']; text.clear(); text.write(json.dumps(shots,ensure_ascii=False,indent=2))
s.frame_set(1); bpy.context.view_layer.update(); s.camera=bpy.data.objects[shots[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print('REFINED_18_CAMERAS_AND_WHOLE_LANDING')
