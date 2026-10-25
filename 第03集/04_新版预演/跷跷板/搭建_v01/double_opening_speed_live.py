import bpy,os,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath)
assert s.frame_end==1016
def curves(a):return [fc for l in a.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves]
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
changed=[]
# Keep the arrival position and all subsequent action/cut frames unchanged.
for r in roots:
    a=r.animation_data.action;a.use_fake_user=True;r.animation_data.action=a.copy();changed.append(r)
    fc=next(fc for fc in curves(r.animation_data.action) if fc.data_path=='location' and fc.array_index==0)
    for k in fc.keyframe_points:
        if k.co.x<=109:
            delta=-2.5*(109-k.co.x)/24
            k.co.y+=delta;k.handle_left.y+=delta;k.handle_right.y+=delta
    fc.update()
for o in bpy.data.collections['09_轮胎抓地预演'].objects:
    if not o.name.startswith('CTRL_'):continue
    a=o.animation_data.action;a.use_fake_user=True;o.animation_data.action=a.copy()
    for fc in curves(o.animation_data.action):
        if fc.data_path=='rotation_euler' and fc.array_index==1:
            for k in fc.keyframe_points:
                if k.co.x<=109:
                    delta=-2.5*(109-k.co.x)/24/.355
                    k.co.y+=delta;k.handle_left.y+=delta;k.handle_right.y+=delta
            fc.update()
road=bpy.data.objects['入口路基']
for v in road.data.vertices:
    p=road.matrix_world@v.co
    if p.x<-39:p.x=-50;v.co=road.matrix_world.inverted()@p
road.data.update()
cam=bpy.data.objects['CAM_01_上帝旋转_窄板与深渊'];a=cam.animation_data.action;a.use_fake_user=True;cam.animation_data.action=a.copy()
for f in range(1,110):
    u=(f-1)/108;u=u*u*(3-2*u);a=math.radians(-125+70*u);radius=37-7*u;target=Vector((-13*(1-u),0,-2.5))
    cam.location=target+Vector((radius*math.cos(a),radius*math.sin(a),35-9*u));cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y')
    cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
for fc in curves(cam.animation_data.action):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
positions=[];projections=[]
for f in range(1,110):
    s.frame_set(f);bpy.context.view_layer.update();positions.append([r.location.x for r in roots])
    if f in [1,54,108]:
        projections.append({'frame':f,'cars':[list(world_to_camera_view(s,cam,r.matrix_world.translation)) for r in roots]})
speeds=[(b-a)*24 for p,q in zip(positions,positions[1:]) for a,b in zip(p,q)]
assert max(abs(v-5) for v in speeds)<.0002
assert abs(positions[-1][0]+14)<1e-5
report={'opening_speed_mps':5,'previous_mps':2.5,'speed_multiplier':2,'speed_range':[min(speeds),max(speeds)],'arrival_frame':109,'shot_end':108,'timeline_end':s.frame_end,'projection_samples':projections}
json.dump(report,open(os.path.join(out,'开场二倍车速_检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
s.frame_set(1);s.camera=cam;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps(report,ensure_ascii=False))
