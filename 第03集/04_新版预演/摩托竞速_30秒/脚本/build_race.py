import bpy, math, os, json
from mathutils import Vector, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '审核')
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras):
    pass
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=720; scene.render.fps=24
scene.render.resolution_x=1280; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.unit_settings.system='METRIC'
scene.render.engine='BLENDER_WORKBENCH'
shade=scene.display.shading
shade.light='STUDIO'; shade.studiolight_rotate_z=0.45
shade.color_type='MATERIAL'; shade.show_shadows=True; shade.show_cavity=True
shade.cavity_type='BOTH'; shade.curvature_ridge_factor=1.4; shade.curvature_valley_factor=1.1
shade.show_specular_highlight=True; shade.background_type='WORLD'; shade.show_object_outline=False
scene.world.color=(.32,.35,.40)
scene.view_settings.view_transform='Standard'
scene.display.render_aa='8'

def mat(name,c):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); return m
red=mat('01_红车_主角',(.72,.025,.035)); blue=mat('02_蓝车_对手',(.025,.21,.70))
rubber=mat('轮胎_炭黑',(.035,.042,.052)); metal=mat('金属_浅灰',(.56,.61,.66))
dark=mat('关节与座垫',(.08,.10,.14)); white=mat('赛道标识_白',(.88,.89,.87))
gray=mat('场景_混凝土',(.48,.51,.55)); roadmat=mat('赛道_浅石墨',(.24,.27,.30))
visor=mat('面罩_深蓝黑',(.015,.045,.075)); orange=mat('安全警示_橙',(.95,.30,.035))
collections={}
for n in ['01_赛道与终点','02_红色赛车及车手','03_蓝色赛车及车手','04_摄影机']:
    c=bpy.data.collections.new(n); scene.collection.children.link(c); collections[n]=c
current=collections['01_赛道与终点']
def register(obj,name,material=None,parent=None):
    obj.name=name
    for c in list(obj.users_collection): c.objects.unlink(obj)
    current.objects.link(obj)
    if material: obj.data.materials.append(material)
    if parent: obj.parent=parent
    return obj
def cube(name,loc,scale,material,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=register(bpy.context.object,name,material,parent)
    o.scale=scale
    if bevel:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        mod=o.modifiers.new('代理圆角','BEVEL');mod.width=bevel;mod.segments=2
        o.modifiers.new('加权法线','WEIGHTED_NORMAL')
    return o
def sphere(name,loc,scale,material,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc)
    o=register(bpy.context.object,name,material,parent);o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    return o
def cylinder(name,loc,r,depth,material,parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=depth,location=loc)
    o=register(bpy.context.object,name,material,parent)
    for p in o.data.polygons:p.use_smooth=True
    return o
def rod(name,a,b,r,material,parent=None):
    a=Vector(a); b=Vector(b); o=cylinder(name,(a+b)/2,r,(b-a).length,material,parent)
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def empty(name,parent=None):
    o=bpy.data.objects.new(name,None);current.objects.link(o);o.parent=parent;return o
def hull(name,rings,material,parent):
    verts=[]
    for y,z,w,h in rings:verts.extend([(-w,y,z-h),(w,y,z-h),(w,y,z+h),(-w,y,z+h)])
    faces=[(3,2,1,0)]
    for i in range(len(rings)-1):
        for k in range(4):faces.append((4*i+k,4*i+(k+1)%4,4*(i+1)+(k+1)%4,4*(i+1)+k))
    faces.append(tuple(range(4*(len(rings)-1),4*len(rings))))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);current.objects.link(o);o.parent=parent;o.data.materials.append(material)
    bevel=o.modifiers.new('车壳圆角','BEVEL');bevel.width=.055;bevel.segments=2
    o.modifiers.new('法线','WEIGHTED_NORMAL');return o

cube('连续赛道_2100米',(0,930,-.16),(12,2180,.30),roadmat)
cube('场景底板',(0,930,-.38),(800,2400,.20),gray)
for x in [-5.4,5.4]:cube('边线',(x,930,.008),(.14,2180,.015),white)
for y in range(-150,2050,12):
    cube('中心速度参照',(0,y,.012),(.12,4,.016),white)
for side in [-1,1]:
    cube('连续安全墙',(side*6.05,930,.45),(.45,2180,.9),gray,bevel=.07)
    for y in range(-150,2050,10):
        cube('护栏交替块',(side*5.81,y,.46),(.035,3.0,.65),white)
    for y in range(-120,2050,35):
        cube('护栏立柱',(side*6.06,y,1.05),(.13,.16,1.25),metal)
        cube('速度警示片',(side*5.78,y,1.34),(.07,.7,.28),orange)
    for y in range(-80,2050,90):
        rod('场边灯杆',(side*11,y,0),(side*11,y,10),.1,metal)
        cube('灯头',(side*10.7,y,10),(.9,.5,.18),white)

def base(t):return 54*t+.13*t*t
def boost(t):return .45*max(0,t-23)**2
finish=base(27.65)+boost(27.65)+1.27
for i in range(24):
    for j in range(4):cube('终点棋盘格',(-5.75+i*.5,finish-.75+j*.5,.026),(.5,.5,.028),white if (i+j)%2 else rubber)
for x in [-6.8,6.8]:cube('终点门架',(x,finish,3.8),(.45,.5,7.6),metal)
cube('终点横梁',(0,finish,7.6),(14,.6,1),rubber)
def text_obj(name,body,loc,size,material):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.align_x='CENTER';cu.size=size;cu.extrude=.006
    ob=bpy.data.objects.new(name,cu);current.objects.link(ob);ob.location=loc;ob.rotation_euler=(math.pi/2,0,0);ob.data.materials.append(material);return ob
text_obj('终点可读标识','FINISH',(0,finish-.32,7.29),.68,white)
for distance in [500,300,200,100]:
    for side in [-1,1]:
        cube('距离牌',(side*6.7,finish-distance,2),(1.15,.2,.85),rubber)
        text_obj('距离牌文字',str(distance),(side*6.7,finish-distance-.12,1.72),.55,white)

def make_bike(label,material,col):
    global current
    current=collections[col]; root=empty(label+'_位移控制'); lean=empty(label+'_车身倾斜',root)
    wheels=[]
    for y in [-.85,.91]:
        wheel=empty(label+'_轮轴',lean);wheel.location=(0,y,.35)
        tire=cylinder(label+'_轮胎',(0,0,0),.35,.23,rubber,wheel);tire.rotation_euler[1]=math.pi/2
        hub=cylinder(label+'_轮圈',(0,0,0),.24,.24,metal,wheel);hub.rotation_euler[1]=math.pi/2
        for ang in range(0,180,60):
            a=math.radians(ang);rod(label+'_轮辐',(.128,-.23*math.sin(a),-.23*math.cos(a)),(.128,.23*math.sin(a),.23*math.cos(a)),.025,dark,wheel)
        wheels.append(wheel)
    hull(label+'_整流罩',[(-.43,.69,.30,.19),(.27,.78,.40,.32),(.80,.96,.32,.25),(1.15,1.05,.12,.11)],material,lean)
    hull(label+'_尾壳',[(-1.28,1.0,.13,.08),(-.91,1.0,.23,.11),(-.48,.91,.25,.07)],material,lean)
    sphere(label+'_油箱',(0,.07,1.04),(.29,.44,.24),material,lean)
    cube(label+'_坐垫',(0,-.55,1.02),(.40,.50,.09),dark,lean,bevel=.04)
    screen=sphere(label+'_风挡',(0,.72,1.27),(.29,.30,.07),metal,lean);screen.rotation_euler[0]=-.5
    for side in [-1,1]:
        rod(label+'_前叉',(side*.16,.55,1.06),(side*.16,.91,.35),.045,metal,lean)
        rod(label+'_后摇臂',(side*.18,-.14,.55),(side*.18,-.85,.35),.055,dark,lean)
        rod(label+'_脚踏',(side*.24,-.40,.55),(side*.43,-.40,.55),.035,metal,lean)
        rod(label+'_车把',(side*.12,.57,1.15),(side*.43,.57,1.13),.035,dark,lean)
    lamp=sphere(label+'_前灯',(0,1.075,1.05),(.16,.08,.06),white,lean)
    # 连续姿态代理；手和脚固定在车把/脚踏，肘膝由身体压低重解。
    torso=sphere(label+'_车手躯干',(0,0,0),(.24,.23,.39),material,lean)
    pelvis=sphere(label+'_髋部',(0,-.51,1.17),(.24,.22,.19),dark,lean)
    headroot=empty(label+'_头盔朝向',lean)
    sphere(label+'_头盔',(0,0,0),(.235,.255,.26),material,headroot)
    sphere(label+'_面罩',(0,.213,.015),(.202,.075,.125),visor,headroot)
    sphere(label+'_下巴',(0,.16,-.14),(.15,.15,.09),material,headroot)
    neck=rod(label+'_颈部',(0,0,0),(0,0,.2),.1,dark,lean)
    limbs=[]
    for side in [-1,1]:
        parts=[rod(label+n,(0,0,0),(0,0,.3),r,m,lean) for n,r,m in [('上臂',.085,material),('前臂',.075,material),('大腿',.12,material),('小腿',.095,dark)]]
        sphere(label+'_手套',(side*.41,.57,1.13),(.085,.11,.075),dark,lean)
        foot=sphere(label+'_赛车靴',(side*.35,-.29,.58),(.10,.23,.10),dark,lean)
        limbs.append((side,parts))
    return dict(root=root,lean=lean,wheels=wheels,torso=torso,head=headroot,neck=neck,limbs=limbs)
R=make_bike('RED',red,'02_红色赛车及车手'); B=make_bike('BLUE',blue,'03_蓝色赛车及车手')

def smooth(a,b,x):
    u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def knots(t,values):
    if t<=values[0][0]:return values[0][1]
    for (a,v),(b,w) in zip(values,values[1:]):
        if t<=b:return v+(w-v)*smooth(a,b,t)
    return values[-1][1]
def positions(t):
    xr=knots(t,[(0,-1.25),(7,-1.45),(11,-3.1),(14,-4.8),(16,-4.65),(19,-3.1),(23,-2.2),(26,-1.6),(30,-1.4)])
    xb=knots(t,[(0,1.2),(7,1.05),(11,-1.6),(14,-3.4),(16,-3.25),(19,-1.55),(23,-.7),(30,.8)])
    gap=knots(t,[(0,.12),(4,-.2),(8,.25),(12,.85),(17,1.4),(23,1.1),(30,.8)])
    return Vector((xr,base(t)+boost(t),0)),Vector((xb,base(t)+gap,0))
def key(o,paths,f):
    for p in paths:o.keyframe_insert(data_path=p,frame=f)
def place_rod(o,a,b,f):
    a=Vector(a); b=Vector(b);o.location=(a+b)/2;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    o.scale.z=(b-a).length/.3;key(o,['location','rotation_euler','scale'],f)
def animate_bike(b,t,f,isred):
    rp,bp=positions(t);p=rp if isred else bp;b['root'].location=p
    p0=positions(max(0,t-.02))[0 if isred else 1];p1=positions(t+.02)[0 if isred else 1]
    b['root'].rotation_euler.z=-math.atan2(p1.x-p0.x,p1.y-p0.y)
    key(b['root'],['location','rotation_euler'],f)
    danger=smooth(11,13,t)*(1-smooth(16,18,t))
    roll=(.034*math.sin(t*1.1)+danger*.08*math.sin((t-12)*5.4))*(1 if isred else .55)
    b['lean'].rotation_euler.y=roll;key(b['lean'],['rotation_euler'],f)
    tuck=.12+.32*smooth(2,11,t)+.20*smooth(16,23,t)+.22*smooth(23,24.7,t)
    if not isred:tuck=.16+.36*smooth(4,18,t)
    hips=Vector((0,-.51,1.18)); shoulders=Vector((0,.03+.34*tuck,1.67-.42*tuck))
    b['torso'].location=(hips+shoulders)/2;b['torso'].rotation_euler=(shoulders-hips).to_track_quat('Z','Y').to_euler()
    b['torso'].scale=(.23,.19,(shoulders-hips).length*.64);key(b['torso'],['location','rotation_euler','scale'],f)
    h=shoulders+Vector((0,.12,.22));b['head'].location=h
    glance=smooth(9,10,t)*(1-smooth(11,12,t))
    b['head'].rotation_euler.z=-.30*glance if isred else .1*glance
    key(b['head'],['location','rotation_euler'],f)
    # neck has a 0.2m original length
    a=shoulders;bend=h+Vector((0,-.03,-.15));b['neck'].location=(a+bend)/2
    b['neck'].rotation_euler=(bend-a).to_track_quat('Z','Y').to_euler();b['neck'].scale.z=(bend-a).length/.2
    key(b['neck'],['location','rotation_euler','scale'],f)
    for s,parts in b['limbs']:
        shoulder=shoulders+Vector((s*.205,0,-.025));elbow=Vector((s*(.36-.05*tuck),.20,1.30-.12*tuck));hand=Vector((s*.41,.57,1.13))
        hip=hips+Vector((s*.19,0,0));knee=Vector((s*.34,.02,.78));ankle=Vector((s*.35,-.40,.59))
        for ob,a,c in zip(parts,[shoulder,elbow,hip,knee],[elbow,hand,knee,ankle]):place_rod(ob,a,c,f)
    for w in b['wheels']:w.rotation_euler.x=-p.y/.35;key(w,['rotation_euler'],f)

current=collections['04_摄影机']
bpy.ops.object.camera_add();cam=register(bpy.context.object,'CAM_01_红车危机_持续蓄力_一镜到底')
scene.camera=cam;cam.data.sensor_width=36;cam.data.clip_start=.08;cam.data.clip_end=3500
cam.data.passepartout_alpha=1;cam.rotation_mode='QUATERNION'
cam.data.dof.use_dof=False
# 从追赶关系，进入受压车手前侧，再随突围连续回到后侧看终点；不穿过车手。
ck=[(0,(-3.8,-6.0,1.15),(.6,0,1.0),30),
    (5,(-3.1,-3.9,1.1),(.65,.2,1.05),31),
    (9,(-2.5,-.5,1.6),(.45,.25,1.25),29),
    (12,(-1.35,1.65,1.78),(.30,.18,1.40),24),
    (16,(-1.0,1.8,1.65),(.23,.22,1.35),24),
    (20,(-1.38,2.05,1.55),(.20,.22,1.32),28),
    (23,(-1.25,1.7,1.45),(.12,.23,1.30),30),
    (25,(-3.2,-.6,1.35),(.35,.1,1.1),26),
    (26,(-7,-3,3.0),(.5,-1.5,.95),25),
    (27,(-10,-5,4.8),(.6,-3.5,.95),24),
    (28.3,(-13,-8,5.8),(.8,-6,.9),23),
    (30,(-17,-13,6.5),(1,-10,.8),22)]
previous=None
for f in range(1,721):
    t=(f-1)/24;animate_bike(R,t,f,True);animate_bike(B,t,f,False)
    rp,bp=positions(t)
    def cv(idx,k):return knots(t,[(q[0],q[idx][k]) for q in ck])
    offset=Vector([cv(1,k) for k in range(3)]);target=rp+Vector([cv(2,k) for k in range(3)])
    cam.location=rp+offset
    tension=smooth(8,20,t)*(1-smooth(24,28,t))
    cam.location.x+=.012*tension*math.sin(t*28);cam.location.z+=.009*tension*math.sin(t*37)
    q=(target-cam.location).to_track_quat('-Z','Y')
    bank=math.radians(1.7)*smooth(10,14,t)*(1-smooth(17,20,t))
    q=q @ Quaternion((0,0,1),bank)
    if previous and previous.dot(q)<0:q.negate()
    cam.rotation_quaternion=q;previous=q.copy();key(cam,['location','rotation_quaternion'],f)
    cam.data.lens=knots(t,[(q[0],q[3]) for q in ck]);cam.data.keyframe_insert('lens',frame=f)

for action in bpy.data.actions:
    for slot in action.slots:
        for layer in action.layers:
            for strip in layer.strips:
                bag=strip.channelbag(slot)
                if bag:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
for t,n in [(0,'01_并驾齐驱'),(8,'02_对手压迫'),(12,'03_护栏危机'),(18,'04_收肩蓄力'),(23,'05_最后冲刺'),(27.65,'06_红车先冲线'),(29,'07_领先释放')]:
    marker=scene.timeline_markers.new(n,frame=round(t*24)+1)
    if t==0:marker.camera=cam
scene['项目说明']='独立摩托竞速练习；30秒/24fps/720帧；一镜到底；红色主角先冲线。'
scene['审核方法']='时间轴普通标记以【修改】开头，勿改唯一相机绑定标记。'
scene['资产状态']='程序生成赛车与驾驶员代理，无正式外观素材；无外部链接或贴图依赖。'
scene['运动说明']='米制直道；基础速度194至222km/h，红车末段加速；运动为导演预演关键帧，并非车辆动力学模拟。'
readme=bpy.data.texts.new('阅读我_30秒镜头设计')
readme.write('30秒 / 24fps / 720帧 / 16:9\n一台相机，无切镜。\n红车主角、蓝车对手，朝世界+Y行驶。\n0–8s势均力敌；8–18s向左侧护栏压迫并短暂摆动修正；18–23s压低车手、镜头贴近；23s开始冲刺；约27.65s红车先冲线。\n代理车手手套固定车把，脚固定脚踏，身体持续下压。\n所有对象/动画本地存储，无外部依赖。\n按空格播放；数字小键盘0切相机。修改意见用普通【修改】标记。\n')
scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.clip_end=3500
            area.spaces.active.region_3d.view_camera_zoom=10
bpy.ops.object.select_all(action='DESELECT');cam.select_set(True);bpy.context.view_layer.objects.active=cam
path=os.path.join(ROOT,'摩托竞速_30秒_一镜到底_v03.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
scene.render.resolution_percentage=60
frames=[1,121,217,289,337,385,457,529,577,601,625,649,665,673,697,720]
for f in frames:
    scene.frame_set(f);scene.render.filepath=os.path.join(OUT,f'frame_{f:04d}.png');bpy.ops.render.render(write_still=True)
report={'blend':path,'fps':24,'frames':720,'camera_count':len([o for o in scene.objects if o.type=='CAMERA']),'finish_y':finish,'red_front_finish_seconds':27.65,'external_libraries':len(bpy.data.libraries),'review_frames':frames}
with open(os.path.join(OUT,'build_report.json'),'w',encoding='utf-8') as h:json.dump(report,h,ensure_ascii=False,indent=2)
print('RACE_BUILD_COMPLETE',path)
