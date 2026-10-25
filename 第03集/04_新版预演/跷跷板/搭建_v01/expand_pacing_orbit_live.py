import bpy, math, json, os
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
assert s.frame_end==709, 'Only apply once to approved 709-frame animation'
fps=s.render.fps
# New time / old time. Preserve the speed of the final acceleration and flight.
mapping=[(4.5,0),(5.7,1.2),(7.7,3.2),(9.1,4.6),(11.8,7.3),(14.3,9.8),(15.6,10.8),(17.8,12),(20,13.2),(21.1,14.3),(21.6,14.8),(23.6,15.2),(24.1,15.7),(25.95,17.55),(28.45,19.45),(30.15,20.5),(31.3,21.65),(32.11,22.46),(32.8166666667,23.1666666667),(35.6,25.3),(40.8,29.5)]
def newtime(old):
    if old<=0:return 4.5+old
    for (na,oa),(nb,ob) in zip(mapping,mapping[1:]):
        if old<=ob:return na+(old-oa)*(nb-na)/(ob-oa)
    return 40.8+(old-29.5)
def nf(oldframe):return 1+24*newtime((oldframe-1)/24)
def curves(action):
    return [fc for layer in action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
oldcams=sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name)
assert len(oldcams)==18
oldmarkers=[(m.name,m.frame,m.camera) for m in s.timeline_markers]
# Copy the current live actions, retaining all current asset/user modifications.
count=0
for o in s.objects:
    if not o.animation_data or not o.animation_data.action:continue
    old=o.animation_data.action; old.use_fake_user=True
    act=old.copy(); act.name=old.name+'_舒展节奏'; o.animation_data.action=act
    for fc in curves(act):
        for k in fc.keyframe_points:
            for v in (k.co,k.handle_left,k.handle_right):v.x=nf(v.x)
        fc.update()
    count+=1
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
    else:m.frame=round(nf(m.frame))
s.frame_end=round(40.8*24)+1
for cam in oldcams:cam.name='RETIME_'+cam.name
col=oldcams[0].users_collection[0]; col.name='08_摄影机_22镜_舒展节奏'
def make(name,lens):
    d=bpy.data.cameras.new(name+'_光学'); d.lens=lens; d.sensor_width=36; d.sensor_fit='HORIZONTAL'; d.clip_start=.035; d.clip_end=300; d.passepartout_alpha=1
    c=bpy.data.objects.new(name,d); col.objects.link(c); c.rotation_mode='QUATERNION'; return c
god=make('新增_高空旋转',24)
downreaction=make('新增_看向深渊',65)
lava=make('新增_深渊主观',20)
returnreaction=make('新增_收回目光',65)
cams=[god]+oldcams[:10]+[downreaction,lava,returnreaction]+oldcams[10:]
assert len(cams)==22
times=[0,4.5,5.7,7.7,9.1,11.8,14.3,15.6,17.8,20,21.1,21.6,22.3,23.6,24.1,25.95,28.45,30.15,31.3,32.11,32.8166666667,35.6,40.8]
names=['上帝旋转_窄板与深渊','逼近板端小缝','1号主观_上板失衡','1号反应_打滑','1号肩后_同伴接续','贴板侧面_紧凑通过','对岸高俯_1号留守','4号反应_回望犹豫','1号反应_让你先走','4号肩后_决定冲出','1号主观_尾端下沉','1号反应_低头看深渊','1号主观_俯看岩浆','1号反应_收回目光','贴身侧面_首次失败','对岸高俯_再次后溜','1号特写_最后决心','1号主观_油门爆发','低位侧面_冲过支点','出口低位_完整飞跃','落地反应_松一口气','众人肩后_空板回正']
shots=[]
for i,cam in enumerate(cams):
    start=round(times[i]*24)+1; end=round(times[i+1]*24) if i<21 else s.frame_end
    cam.name=f'CAM_{i+1:02d}_{names[i]}'
    cam['帧段']=f'{start}—{end}'; cam['内容']=names[i]
    if cam==god:cam['视角']='建立危险空间_上帝俯视'
    elif cam in [downreaction,lava,returnreaction]:cam['视角']='1号POV' if cam==lava else '1号'
    m=s.timeline_markers.new(f'{i+1:02d}｜{names[i]}',frame=start);m.camera=cam
    shots.append(dict(shot=i+1,camera=cam.name,start=start,end=end,time_start=(start-1)/24,time_end=end/24,lens=cam.data.lens,viewpoint=cam.get('视角','1号'),content=names[i]))
# Minimal orange blocking plane makes the lethal drop readable; no lava simulation.
floor=bpy.data.objects['下层地面']
mat=bpy.data.materials.get('预演_岩浆危险区橙色') or bpy.data.materials.new('预演_岩浆危险区橙色')
mat.diffuse_color=(1,.115,.008,1);mat.use_nodes=True
bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
bs.inputs['Base Color'].default_value=(1,.07,.003,1)
bs.inputs['Emission Color'].default_value=(1,.035,.001,1);bs.inputs['Emission Strength'].default_value=2
floor.data.materials.clear();floor.data.materials.append(mat);floor['用途']='岩浆危险区预演色块；非正式岩浆资产'
body=bpy.data.objects['RIDER_01_坐姿上身'];head=bpy.data.objects['RIDER_01_头部朝向']
def smooth(u):u=max(0,min(1,u));return u*u*(3-2*u)
# Bake continuous body lean/head turn across the added subjective danger beat.
poses=[]
for f in range(round(21.05*24)+1,round(24.25*24)+2):
    s.frame_set(f);t=(f-1)/24
    w=smooth((t-21.1)/.9)*(1-smooth((t-23.55)/.65))
    poses.append((f,body.rotation_euler.copy(),head.rotation_euler.copy(),w))
for f,br,hr,w in poses:
    body.rotation_euler=br;body.rotation_euler.x+=.14*w
    head.rotation_euler=hr;head.rotation_euler.y+=.68*w;head.rotation_euler.z-=.48*w
    body.keyframe_insert('rotation_euler',frame=f);head.keyframe_insert('rotation_euler',frame=f)
def keycam(c,f,pos,target):
    c.location=pos;c.rotation_quaternion=(target-pos).to_track_quat('-Z','Y')
    c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
for f in range(1,s.frame_end+1):
    t=(f-1)/24
    if t<=4.5:
        u=smooth(t/4.5);a=math.radians(-135+90*u)
        p=Vector((20.5*math.cos(a),20.5*math.sin(a),22-2*u))
        keycam(god,f,p,Vector((0,0,-2.5)))
    if 21.1<=t<=24.25:
        s.frame_set(f);bpy.context.view_layer.update();h=head.matrix_world@Vector((0,0,.12));b=bpy.data.objects['CTRL_摩托01_整体移动'].matrix_world.translation
        keycam(downreaction,f,h+Vector((1.48,-1.48,.30)),h+Vector((0,0,-.025)))
        eye=head.matrix_world@Vector((.30,0,.17))
        keycam(lava,f,eye,Vector((b.x+1.3,-5.4,-12)))
        keycam(returnreaction,f,h+Vector((1.40,-1.50,.20)),h)
for c in [god,downreaction,lava,returnreaction]:
    for fc in curves(c.animation_data.action):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
for o in [body,head]:
    for fc in curves(o.animation_data.action):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
path=os.path.join(out,'摄影机清单_22镜.json')
json.dump(shots,open(path,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
txt=bpy.data.texts.get('摄影机清单_22镜.json') or bpy.data.texts.new('摄影机清单_22镜.json');txt.clear();txt.write(json.dumps(shots,ensure_ascii=False,indent=2))
json.dump(dict(mapping_new_old=mapping,retimed_objects=count,duration=(s.frame_end-1)/24,old_actions_preserved=True,flight_speed_preserved=True),open(os.path.join(out,'舒展节奏_修改记录.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
s.camera=god;s.frame_set(1)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps(dict(cameras=len(cams),frame_end=s.frame_end,duration=(s.frame_end-1)/24,retimed_objects=count,saved=bpy.data.filepath),ensure_ascii=False))
