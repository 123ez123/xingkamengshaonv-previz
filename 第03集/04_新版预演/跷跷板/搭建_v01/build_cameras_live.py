import bpy,math,json,os,hashlib
from mathutils import Vector, Matrix
s=bpy.context.scene; OUT=os.path.dirname(bpy.data.filepath)
assert s.frame_end==709 and not any(o.type=='CAMERA' for o in s.objects),'Inspect existing cameras before editing'
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
bikes=[bpy.data.objects[f'摩托{i:02d}_长方体_车头朝+X'] for i in range(1,5)]
board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']; tilt=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']
def fingerprint():
    data=[]
    for f in range(1,710):
        s.frame_set(f); bpy.context.view_layer.update()
        data.append([f,round(tilt['倾角_度'],7),*[round(v,7) for o in [*roots,*bikes] for v in (*o.location,*o.rotation_euler)]])
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()
baseline=fingerprint()
def collection(name):
    c=bpy.data.collections.new(name); s.collection.children.link(c); return c
ridercol=collection('07_驾驶员代理与反应'); camcol=collection('08_摄影机_18镜')
dark=bpy.data.materials.new('驾驶员_深色面罩'); dark.diffuse_color=(.055,.07,.09,1)
white=bpy.data.materials.new('驾驶员_浅灰上身'); white.diffuse_color=(.76,.79,.82,1)
def empty(name,col,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); col.objects.link(o); o.empty_display_size=.12
    if parent: o.parent=parent
    o.location=loc; return o
def sphere(name,parent,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1)
    o=bpy.context.object; o.name=name
    for c in list(o.users_collection): c.objects.unlink(o)
    ridercol.objects.link(o); o.parent=parent; o.location=loc; o.scale=scale
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o
torso=[]; heads=[]
for i,bike in enumerate(bikes,1):
    anchor=empty(f'RIDER_{i:02d}_坐姿上身',ridercol,bike,(-.25,0,.50)); torso.append(anchor)
    sphere(f'驾驶员{i:02d}_上身',anchor,(0,0,.30),(.205,.18,.325),white)
    sphere(f'驾驶员{i:02d}_短颈',anchor,(0,0,.63),(.065,.065,.095),white)
    head=empty(f'RIDER_{i:02d}_头部朝向',ridercol,anchor,(0,0,.66)); heads.append(head)
    sphere(f'驾驶员{i:02d}_头盔球',head,(0,0,.12),(.185,.18,.185),bike.active_material)
    sphere(f'驾驶员{i:02d}_面罩朝向',head,(.155,0,.135),(.062,.142,.071),dark)
    anchor['代理说明']='坐姿上身+短颈+头盔球；正式人体/面部由后续资产替换，当前用姿态与朝向读反应'
def smooth(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    for (ta,a),(tb,b) in zip(keys,keys[1:]):
        if ta<=t<=tb:
            u=(t-ta)/(tb-ta); u=u*u*(3-2*u); return a+(b-a)*u
    return keys[-1][1]
def pulse(t,ta,tb):
    if t<ta or t>tb: return 0
    return math.sin(math.pi*(t-ta)/(tb-ta))**2
cache=[]
for f in range(1,710):
    s.frame_set(f); bpy.context.view_layer.update(); t=(f-1)/24; a=math.radians(tilt['倾角_度'])
    for i,(body,head) in enumerate(zip(torso,heads)):
        lean=.13; yaw=0; hyaw=0; hp=-.5*a-.06
        if i==0:
            lean=smooth([(0,.12),(2.7,.18),(3.7,.27),(4.5,.18),(11.9,.18),(13.1,.17),(14.5,.28),(18.3,.26),(19.45,.20),(20.3,.32),(20.5,.39),(22.45,.43),(23.05,.30),(23.4,.18),(24.6,.10),(25.5,.08),(29.5,.08)],t)
            hp+=.20*pulse(t,12.12,12.76)+.18*pulse(t,19.45,20.15)-.08*pulse(t,20.15,20.5)
            hyaw=smooth([(0,0),(23.3,.0),(24.3,.25),(25.3,.25),(26.5,-1.1),(27.4,-1.4),(29.5,-1.4)],t)
            yaw=smooth([(0,0),(25.3,0),(27.0,-1.0),(29.5,-1.0)],t)
            if 2<t<22.46: hp+=.012*math.sin(t*math.tau*1.5)
        elif i==3:
            yaw=smooth([(0,0),(10.3,0),(11.05,-1.20),(12.0,-1.20),(12.8,-.85),(13.65,0),(24.5,0),(26,-1.20),(29.5,-1.20)],t)
            hyaw=smooth([(0,0),(10.4,0),(11.1,-1.35),(12.15,-1.35),(12.8,-1.0),(13.65,0),(24.5,0),(26.0,-1.35),(29.5,-1.35)],t)
            lean=smooth([(0,.13),(10.6,.10),(12.5,.08),(13.3,.20),(13.95,.38),(14.8,.22),(16,.1),(29.5,.08)],t)
            hp+=.08*pulse(t,12.6,13.15)
        else:
            yaw=smooth([(0,0),(23.3,0),(24.6,-1.0),(29.5,-1.0)],t)
            hyaw=smooth([(0,0),(23.4,0),(24.7,-1.1),(29.5,-1.1)],t)
        body.rotation_euler=(0,lean,yaw); head.rotation_euler=(0,hp,hyaw)
        body.keyframe_insert(data_path='rotation_euler',frame=f,group='驾驶员身体反应')
        head.keyframe_insert(data_path='rotation_euler',frame=f,group='回望_示意_决心')
    bpy.context.view_layer.update()
    cache.append({'roots':[o.matrix_world.copy() for o in roots], 'bikes':[o.matrix_world.copy() for o in bikes], 'heads':[o.matrix_world.copy() for o in heads], 'board':board.matrix_world.copy(), 'angle':a})
def frame_time(t): return round(t*24)+1
boundaries=[0,1.2,3.2,4.6,7.3,9.8,10.8,12,13.2,14.3,15.7,17.55,19.45,20.5,21.65,22.46,23.1,25.3,29.5]
names=['逼近板端小缝','1号主观_上板失衡','1号反应_打滑','1号肩后_同伴接续','贴板侧面_紧凑通过','对岸高俯_1号留守','4号反应_回望犹豫','1号反应_让你先走','4号肩后_决定冲出','1号主观_尾端下沉','贴身侧面_首次失败','对岸高俯_再次后溜','1号特写_最后决心','1号主观_油门爆发','低位侧面_冲过支点','出口低位_完整飞跃','落地反应_松一口气','众人肩后_空板回正']
lenses=[24,20,50,35,28,24,65,65,35,20,35,35,85,20,24,24,50,35]
viewpoints=['1号','1号POV','1号','1号肩后','车队','对岸观察1号','4号','1号','4号肩后','1号POV','1号','对岸观察1号','1号','1号POV','1号','1号','1号','同伴与1号']
shots=[]; cameras=[]
for i in range(18):
    start=frame_time(boundaries[i]); end=frame_time(boundaries[i+1])-1 if i<17 else 709
    d=bpy.data.cameras.new(f'CAM_{i+1:02d}_光学'); o=bpy.data.objects.new(f'CAM_{i+1:02d}_{names[i]}',d); camcol.objects.link(o)
    d.lens=lenses[i]; d.sensor_width=36; d.sensor_fit='HORIZONTAL'; d.clip_start=.035; d.clip_end=300; d.passepartout_alpha=1
    d.display_size=.3
    o['视角']=viewpoints[i]; o['内容']=names[i]; o['帧段']=f'{start}—{end}'
    shots.append({'shot':i+1,'camera':o.name,'start':start,'end':end,'time_start':(start-1)/24,'time_end':end/24,'lens':lenses[i],'viewpoint':viewpoints[i],'content':names[i]}); cameras.append(o)
def v(x,y,z): return Vector((x,y,z))
def impact(t,event,amplitude):
    dt=t-event
    return amplitude*math.exp(-dt/0.13)*math.sin(dt*45) if 0<dt<.5 else 0
def cam_pose(idx,f):
    row=cache[f-1]; t=(f-1)/24
    root=row['roots'][0]; b=root.translation; h=row['heads'][0]@v(0,0,.12)
    h4=row['heads'][3]@v(0,0,.12); b4=row['roots'][3].translation
    u=max(0,min(1,(f-shots[idx]['start'])/max(1,shots[idx]['end']-shots[idx]['start'])))
    if idx==0: pos=b+v(1.8,-1.9,.60); target=b+v(.4,0,.55)
    elif idx in (1,9,13):
        head=row['heads'][0]; pos=head@v(.30,0,.17)
        q=root.inverted()@b # keep the POV referenced to the actual current vehicle
        forward=root.to_3x3()@v(1,0,0)
        target=pos+forward*7-v(0,0,1.20)
        if idx==1:
            glance=pulse(t,2.05,2.95); target+=v(-1,-1.1,-2.2)*glance
        elif idx==9:
            glance=pulse(t,14.45,15.25); target+=v(-2,-1.1,-2.3)*glance
        else: target+=v(1,0,.35)
        shake=impact(t,14.05,.025)+impact(t,20.55,.013)
        pos+=v(0,.004*math.sin(t*38),shake)
    elif idx==2:
        anchor=b+v(-.1,0,1.75); pos=anchor+v(1.55,-1.65,.22); target=anchor-v(0,0,.14)
    elif idx==3:
        pos=h+v(-1.4,-1.15,.25)
        target=b+root.to_3x3()@v(6.3,.35,1.0)
    elif idx==4:
        pos=v(3,-6.5,3.3); target=v(3+6*u,0,2.3)
    elif idx==5:
        pos=v(12,-8,16); target=v(-3,0,-.6)
    elif idx==6:
        anchor=b4+v(-.20,0,1.8); pos=anchor+v(-1.45,-1.65,.18); target=anchor-v(0,0,.07)
    elif idx==7:
        anchor=b+v(-.10,0,1.80); pos=anchor+v(1.6-.14*u,-1.65+.12*u,.18); target=anchor-v(0,0,.07)
    elif idx==8:
        pos=h4+v(-1.5,-.95,.25); target=v(13.0,0,3.0)
    elif idx==10:
        pos=b+v(.5,-4.3,1.25); target=b+v(.15,0,1.0)
    elif idx==11:
        pos=v(11,-5.5,13.5); target=b+v(.25,0,.40)
    elif idx==12:
        anchor=b+v(-.1,0,1.76); pos=anchor+v(1.5,-1.25,.18); target=anchor+v(.02,0,.04)
    elif idx==14:
        pos=v(1,-4.2,1.3); target=v(1+.60*(b.x-1),b.y,b.z+1.05)
    elif idx==15:
        pos=v(10.7,-5.7,2.5); target=v(8.1,0,3.1)
    elif idx==16:
        anchor=b+v(-.10,0,1.8); pos=anchor+v(2.1+.35*u,-2.6-.3*u,.28); target=anchor-v(0,0,.12)
        pos.z+=impact(t,23.08,.055)
    else:
        uu=u*u*(3-2*u)
        pos=v(21,-2.5,5.4).lerp(v(25,-6,8),uu); target=v(4,0,.7).lerp(v(0,0,-.1),uu)
    return pos,(target-pos).to_track_quat('-Z','Y')
for i,cam in enumerate(cameras):
    for f in range(shots[i]['start'],shots[i]['end']+1):
        pos,rot=cam_pose(i,f); cam.location=pos; cam.rotation_quaternion=rot; cam.rotation_mode='QUATERNION'
        cam.keyframe_insert(data_path='location',frame=f,group='摄影机运动')
        cam.keyframe_insert(data_path='rotation_quaternion',frame=f,group='视线与构图')
    marker=s.timeline_markers.new(f'{i+1:02d}_{names[i]}',frame=shots[i]['start']); marker.camera=cam
    for layer in cam.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'
s.render.resolution_x=1280; s.render.resolution_y=720; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.fps=24
for col in s.collection.children:
    if col.name.startswith('04_尺寸'): col.hide_render=True
s.camera=cameras[0]; s.frame_set(1); bpy.context.view_layer.update()
after=fingerprint(); assert baseline==after,'Approved vehicle/board animation changed unexpectedly'
s.frame_set(1); s.camera=cameras[0]
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'; area.spaces.active.overlay.show_overlays=False
text=bpy.data.texts.get('摄影机清单_18镜.json') or bpy.data.texts.new('摄影机清单_18镜.json'); text.clear(); text.write(json.dumps(shots,ensure_ascii=False,indent=2))
with open(os.path.join(OUT,'摄影机清单_18镜.json'),'w',encoding='utf-8') as f: json.dump(shots,f,ensure_ascii=False,indent=2)
with open(os.path.join(OUT,'摄影前后动画指纹.json'),'w',encoding='utf-8') as f: json.dump({'before':baseline,'after':after,'unchanged':baseline==after},f,indent=2)
s['摄影状态']='18镜初版已搭，四名头盔/上身代理；原车辆与跷跷板动画指纹一致；待代表帧与粗剪检查'
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'cameras':len(cameras),'riders':4,'frames':709,'approved_animation_unchanged':baseline==after},ensure_ascii=True))
