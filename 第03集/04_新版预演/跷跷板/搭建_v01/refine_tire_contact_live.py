import bpy,json,os
from mathutils import Vector
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);r=bpy.data.objects['CTRL_摩托01_整体移动'];c=bpy.data.objects['CAM_18_轮胎抓地_最后发力']
for o in bpy.data.collections['09_轮胎抓地预演'].objects:
    if o.name.startswith('CTRL_'):o.location.z=.347
    elif o.name.endswith('轮_橡胶'):
        for v in o.data.vertices:v.co.x*=.355/.34;v.co.y*=.355/.34
        o.data.update()
c.data.lens=45
for f in range(716,739):
    s.frame_set(f);bpy.context.view_layer.update();m=r.matrix_world
    c.location=m@Vector((-1.05,-1.65,.36));target=m@Vector((-.78,0,.18))
    c.rotation_quaternion=(target-c.location).to_track_quat('-Z','Y');c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
for l in c.animation_data.action.layers:
    for st in l.strips:
        for bag in st.channelbags:
            for fc in bag.fcurves:
                for k in fc.keyframe_points:k.interpolation='LINEAR'
p=os.path.join(out,'摄影机清单_23镜.json');shots=json.load(open(p,encoding='utf-8'));shots[17]['lens']=45
text=json.dumps(shots,ensure_ascii=False,indent=2);open(p,'w',encoding='utf-8').write(text);t=bpy.data.texts['摄影机清单_23镜.json'];t.clear();t.write(text)
s.frame_set(1);s.camera=bpy.data.objects['CAM_01_上帝旋转_窄板与深渊'];bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('SAVED_OPENING_AND_CONTACT')
