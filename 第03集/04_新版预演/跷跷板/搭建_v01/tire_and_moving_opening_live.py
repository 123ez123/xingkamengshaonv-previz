import bpy,math,json,os
from mathutils import Vector
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath)
assert s.frame_end==980 and len([o for o in s.objects if o.type=='CAMERA'])==22
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
def linear(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
# Continue the existing incoming speed through the opening, extending only the outer road end.
s.frame_set(109);initial=[o.location.copy() for o in roots]
for f in range(1,110):
    t=(f-1)/24
    for i,o in enumerate(roots):
        o.location=initial[i]+Vector((-2.5*(4.5-t),0,0));o.keyframe_insert('location',frame=f)
for o in roots:linear(o)
# Find the existing left bank from its world bounds; keep its inner lip unchanged.
bank=[]
for o in s.objects:
    if o.type=='MESH' and not o.parent:
        pts=[o.matrix_world@Vector(v) for v in o.bound_box]
        mn=min(p.x for p in pts);mx=max(p.x for p in pts)
        if abs(mx+10.2)<.02 and mn<-25:bank.append(o)
assert len(bank)==1,[o.name for o in bank]
road=bank[0]
for v in road.data.vertices:
    world=road.matrix_world@v.co
    if world.x<-27:world.x=-40;v.co=road.matrix_world.inverted()@world
road.data.update()
god=bpy.data.objects['CAM_01_上帝旋转_窄板与深渊']
for f in range(1,110):
    u=(f-1)/108;u=u*u*(3-2*u);a=math.radians(-125+70*u)
    target=Vector((-7*(1-u),0,-2.5));god.location=target+Vector((30*math.cos(a),30*math.sin(a),29-3*u))
    god.rotation_quaternion=(target-god.location).to_track_quat('-Z','Y');god.keyframe_insert('location',frame=f);god.keyframe_insert('rotation_quaternion',frame=f)
linear(god)
col=bpy.data.collections.new('09_轮胎抓地预演');s.collection.children.link(col)
def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
rubber=mat('预演轮胎_炭黑',(.035,.04,.045));hub=mat('预演轮毂_灰',(.28,.31,.34));mark=mat('预演胎纹_灰黑',(.095,.105,.115))
def put(o,parent,loc,material):
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o);o.parent=parent;o.location=loc;o.data.materials.append(material);return o
def cyl(name,parent,loc,radius,depth,material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=radius,depth=depth)
    o=bpy.context.object;o.name=name;put(o,parent,loc,material);o.rotation_euler.x=math.pi/2
    bevel=o.modifiers.new('胎肩圆角','BEVEL');bevel.width=.025 if radius>.2 else .012;bevel.segments=2
    o.modifiers.new('法线','WEIGHTED_NORMAL');return o
spins=[]
for i,root in enumerate(roots,1):
    body=bpy.data.objects[f'摩托{i:02d}_长方体_车头朝+X']
    # Raise only the lower mesh vertices; top, rider parent transforms and body motion stay intact.
    for v in body.data.vertices:
        if v.co.z<0:v.co.z=-.17
    body.data.update()
    for side,x in [('后',-.78),('前',.78)]:
        e=bpy.data.objects.new(f'CTRL_摩托{i:02d}_{side}轮滚动',None);col.objects.link(e);e.parent=root;e.location=(x,0,.355);e.empty_display_size=.1
        cyl(f'摩托{i:02d}_{side}轮_橡胶',e,(0,0,0),.34,.26,rubber)
        cyl(f'摩托{i:02d}_{side}轮_轮毂',e,(0,0,0),.17,.272,hub)
        for n in range(16):
            a=n*math.tau/16
            bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=f'摩托{i:02d}_{side}轮_胎纹{n:02d}'
            put(o,e,(.344*math.sin(a),0,.344*math.cos(a)),mark);o.scale=(.065,.27,.022);o.rotation_euler.y=a
        # One sidewall marker makes spin and slip readable in blockout.
        bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=f'摩托{i:02d}_{side}轮_转动指示'
        put(o,e,(0,-.139,.245),hub);o.scale=(.042,.012,.105)
        spins.append((i,e))
previous=None;distance=[0]*4;rows=[]
for f in range(1,s.frame_end+1):
    s.frame_set(f);bpy.context.view_layer.update();poses=[r.matrix_world.copy() for r in roots]
    if previous:
        for i,(a,b) in enumerate(zip(previous,poses)):distance[i]+=(b.translation-a.translation).dot(b.to_3x3()@Vector((1,0,0)))
    # Extra wheelspin rises briefly then the slip speed eases to zero at frame 733.
    u=max(0,min(1,(f-716)/17));slip=8*(1-(1-u)**3)
    rows.append((f,[d/.355 for d in distance],slip));previous=poses
for f,angles,slip in rows:
    for i,e in spins:
        e.rotation_euler.y=angles[i-1]+(slip if i==1 and '后轮' in e.name else 0);e.keyframe_insert('rotation_euler',frame=f)
for i,e in spins:linear(e)
camera_col=god.users_collection[0];camera_col.name='08_摄影机_23镜_轮胎抓地'
d=bpy.data.cameras.new('轮胎抓地_光学');d.lens=55;d.sensor_width=36;d.clip_start=.025;d.clip_end=200;d.passepartout_alpha=1
c=bpy.data.objects.new('新增_轮胎抓地',d);camera_col.objects.link(c);c.rotation_mode='QUATERNION'
for f in range(716,739):
    s.frame_set(f);bpy.context.view_layer.update();m=roots[0].matrix_world
    c.location=m@Vector((-.99,-1.50,.39));target=m@Vector((-.78,0,.28))
    c.rotation_quaternion=(target-c.location).to_track_quat('-Z','Y');c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
linear(c);c['视角']='1号后轮_由空转到咬住板面';c['内容']='轮胎抓地_最后发力'
shots=json.load(open(os.path.join(out,'摄影机清单_22镜.json'),encoding='utf-8'))
shots[16]['end']=715;shots[16]['time_end']=715/24
shots[17]['start']=739;shots[17]['time_start']=738/24
shots.insert(17,dict(camera=c.name,start=716,end=738,lens=55,viewpoint=c['视角'],content=c['内容']))
for i,sh in enumerate(shots):
    cam=c if i==17 else bpy.data.objects[sh['camera']]
    cam.name=f'CAM_{i+1:02d}_{sh["content"]}';sh.update(shot=i+1,camera=cam.name,time_start=(sh['start']-1)/24,time_end=sh['end']/24)
    cam['帧段']=f'{sh["start"]}—{sh["end"]}'
for marker in list(s.timeline_markers):
    if marker.camera:s.timeline_markers.remove(marker)
for sh in shots:
    m=s.timeline_markers.new(f'{sh["shot"]:02d}｜{sh["content"]}',frame=sh['start']);m.camera=bpy.data.objects[sh['camera']]
text=json.dumps(shots,ensure_ascii=False,indent=2);open(os.path.join(out,'摄影机清单_23镜.json'),'w',encoding='utf-8').write(text)
t=bpy.data.texts.new('摄影机清单_23镜.json');t.write(text)
s.frame_set(716);s.camera=c
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print(json.dumps(dict(camera=c.name,frames=[716,738],total=s.frame_end,road=road.name,opening_speed=2.5),ensure_ascii=False))
