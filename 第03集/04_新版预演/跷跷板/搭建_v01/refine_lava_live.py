import bpy,os,json
from mathutils import Vector
s=bpy.context.scene;h=bpy.data.objects['RIDER_01_头部朝向'];r=bpy.data.objects['CTRL_摩托01_整体移动'];c=bpy.data.objects['CAM_13_1号主观_俯看岩浆']
c.data.lens=24
for f in range(507,584):
    s.frame_set(f);bpy.context.view_layer.update()
    p=h.matrix_world@Vector((.22,-.50,.17));b=r.matrix_world.translation
    target=Vector((b.x+1,-4,-12));c.location=p;c.rotation_quaternion=(target-p).to_track_quat('-Z','Y')
    c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
for l in c.animation_data.action.layers:
    for st in l.strips:
        for bag in st.channelbags:
            for fc in bag.fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
out=os.path.dirname(bpy.data.filepath);p=os.path.join(out,'摄影机清单_22镜.json');shots=json.load(open(p,encoding='utf-8'));shots[12]['lens']=24
json.dump(shots,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
t=bpy.data.texts['摄影机清单_22镜.json'];t.clear();t.write(json.dumps(shots,ensure_ascii=False,indent=2))
s.frame_set(1);s.camera=bpy.data.objects['CAM_01_上帝旋转_窄板与深渊'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('LAVA_POV_CLEAR_OF_BIKE')
