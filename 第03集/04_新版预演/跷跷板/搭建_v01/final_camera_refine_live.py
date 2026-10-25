import bpy,json,os,math
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
shots=json.load(open(os.path.join(out,'摄影机清单_18镜.json'),encoding='utf-8'))
for idx in (9,17):
    sh=shots[idx]; c=bpy.data.objects[sh['camera']]; c.rotation_mode='QUATERNION'
    if idx==17: c.data.lens=24; sh['lens']=24
    for f in range(sh['start'],sh['end']+1):
        s.frame_set(f); bpy.context.view_layer.update(); t=(f-1)/24
        if idx==9:
            head=bpy.data.objects['RIDER_01_头部朝向'].matrix_world
            root=bpy.data.objects['CTRL_摩托01_整体移动'].matrix_world
            p=head@Vector((.30,0,.17)); target=p+root.to_3x3()@Vector((7,0,0))-Vector((0,0,1.2))
            glance=math.sin(math.pi*(t-14.45)/.8)**2 if 14.45<t<15.25 else 0
            target=target.lerp(p+Vector((1.5,-2.5,-5)),glance)
        else:
            u=(f-sh['start'])/max(1,sh['end']-sh['start']); u=u*u*(3-2*u)
            p=Vector((34,-6,12)).lerp(Vector((36,-7,15)),u)
            target=Vector((10,0,1)).lerp(Vector((7,0,0)),u)
        c.location=p; c.rotation_quaternion=(target-p).to_track_quat('-Z','Y')
        c.keyframe_insert(data_path='location',frame=f,group='摄影机运动'); c.keyframe_insert(data_path='rotation_quaternion',frame=f,group='视线与构图')
    for layer in c.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
json.dump(shots,open(os.path.join(out,'摄影机清单_18镜.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
text=bpy.data.texts['摄影机清单_18镜.json']; text.clear(); text.write(json.dumps(shots,ensure_ascii=False,indent=2))
s.frame_set(1); s.camera=bpy.data.objects[shots[0]['camera']]; bpy.context.view_layer.update()
s['摄影状态']='18镜已搭并完成代表帧修正：3个1号主观、2个对岸高俯、驾驶员反应、整镜飞跃落地、全员回望与空板平衡；进行粗剪与技术终检'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print('FINAL_CAMERA_REFINEMENTS_SAVED')
