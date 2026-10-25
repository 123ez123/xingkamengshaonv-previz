import bpy,os,json,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath)
assert s.frame_end==1016
def curves(a):return [fc for l in a.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves]
def copyaction(o):
    a=o.animation_data.action;a.use_fake_user=True;o.animation_data.action=a.copy()
def linear(o):
    for fc in curves(o.animation_data.action):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
s.frame_set(109);arrival=[r.location.copy() for r in roots]
offsetx=[0,-1,1.1,-.5];offsety=[-.8,1.0,-1.4,.6]
poses=[]
for f in range(1,110):
    t=(f-1)/24;w=1-smooth((f-60)/49)
    poses.append([Vector((b.x-10*(4.5-t)+dx*w,b.y+dy*w,b.z)) for b,dx,dy in zip(arrival,offsetx,offsety)])
for i,r in enumerate(roots):
    copyaction(r)
    for f,row in enumerate(poses,1):
        r.location=row[i]
        step=poses[min(108,f)][i]-poses[max(0,f-2)][i]
        r.rotation_euler.z=math.atan2(step.y,step.x) if step.x else 0
        if f==109:r.rotation_euler.z=0
        r.keyframe_insert('location',frame=f);r.keyframe_insert('rotation_euler',index=2,frame=f)
    linear(r)
for i in range(4):
    distances=[0]
    for a,b in zip(poses,poses[1:]):distances.append(distances[-1]+(b[i]-a[i]).length)
    for side in ['前','后']:
        wheel=bpy.data.objects[f'CTRL_摩托{i+1:02d}_{side}轮滚动'];s.frame_set(109);endangle=wheel.rotation_euler.y;copyaction(wheel)
        for f,d in enumerate(distances,1):
            wheel.rotation_euler.y=endangle+(d-distances[-1])/.355;wheel.keyframe_insert('rotation_euler',index=1,frame=f)
        linear(wheel)
road=bpy.data.objects['入口路基']
for v in road.data.vertices:
    p=road.matrix_world@v.co
    if p.x<-49:p.x=-74;v.co=road.matrix_world.inverted()@p
road.data.update()
god=bpy.data.objects['CAM_01_上帝旋转_窄板与深渊'];copyaction(god);god.data.lens=20
for f in range(1,110):
    u=smooth((f-1)/108);a=math.radians(-125+70*u);r=37-7*u;target=Vector((-39*(1-u),0,-2.5))
    god.location=target+Vector((r*math.cos(a)-2.8*(1-u),r*math.sin(a)-9.7*(1-u),35-9*u+.5*(1-u)))
    god.rotation_quaternion=(target-god.location).to_track_quat('-Z','Y');god.keyframe_insert('location',frame=f);god.keyframe_insert('rotation_quaternion',frame=f)
linear(god)
low=bpy.data.objects['CAM_03_1号主观_上板失衡'];copyaction(low);low.data.lens=14
for f in range(138,186):
    s.frame_set(f);bpy.context.view_layer.update();m=roots[0].matrix_world
    low.location=m@Vector((1.23,-.25,.72));target=m@Vector((9,0,.42))
    low.rotation_quaternion=(target-low.location).to_track_quat('-Z','Y');low.keyframe_insert('location',frame=f);low.keyframe_insert('rotation_quaternion',frame=f)
linear(low);low['视角']='1号前端低位主观_14mm强透视';low['机位高度']='离接触面约0.72米'
p=os.path.join(out,'摄影机清单_24镜.json');shots=json.load(open(p,encoding='utf-8'));shots[0]['lens']=20;shots[2]['lens']=14;shots[2]['viewpoint']=low['视角']
text=json.dumps(shots,ensure_ascii=False,indent=2);open(p,'w',encoding='utf-8').write(text);t=bpy.data.texts['摄影机清单_24镜.json'];t.clear();t.write(text)
report={'opening_nominal_mps':10,'previous_nominal_mps':5,'speed_multiplier':2,'stagger_longitudinal':offsetx,'stagger_lateral':offsety,'merge_to_original_by_frame':109,'low_wide_camera':{'shot':3,'frames':[138,185],'lens_mm':14,'height_above_contact':.72},'opening_projections':[],'overlap_frames':[]}
for f in range(1,110):
    s.frame_set(f);bpy.context.view_layer.update()
    if f in [1,54,108]:report['opening_projections'].append({'frame':f,'cars':[list(world_to_camera_view(s,god,r.matrix_world.translation)) for r in roots]})
    for i in range(4):
        for j in range(i+1,4):
            d=roots[j].location-roots[i].location
            if abs(d.x)<2.4 and abs(d.y)<.8:report['overlap_frames'].append([f,i+1,j+1])
assert not report['overlap_frames'],report['overlap_frames'][:5]
json.dump(report,open(os.path.join(out,'开场10米每秒_交错与低广角检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
s.frame_set(165);s.camera=low;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps(report,ensure_ascii=False))
