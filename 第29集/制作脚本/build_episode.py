import bpy, math, json, sys, random, wave, struct, hashlib, shutil, csv
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from episode_data import EP,S,ACTORS,FPS,finalize
random.seed(29)
finalize()
OUT=EP/'04_新版预演'; ASSET=EP/'02_资产'; REVIEW=EP/'06_输出/审核材料'
for p in [OUT,ASSET/'正式图',REVIEW]:p.mkdir(parents=True,exist_ok=True)
N=S[-1]['end']; byid={r['id']:r for r in S}
def fr(i,fraction=0):
    r=byid[i];return r['start']+round((r['frames']-1)*fraction)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.name='第29集_连续预演'
scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.fps=FPS;scene.render.fps_base=1;scene.frame_start=1;scene.frame_end=N
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('夜外环境');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.055,.075,.12,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.36
scene.view_settings.view_transform='AgX'
if hasattr(scene,'eevee'): scene.eevee.taa_render_samples=16
scene.render.use_file_extension=True
colls={}
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);colls[name]=c;return c
C=collection('01_操场_估算白模')
def put(o,col=None):
    col=col or C
    for x in list(o.users_collection):x.objects.unlink(o)
    col.objects.link(o);return o
M={}
def material(name,color,emission=0):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.diffuse_color=(*color[:3],1);m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color[:3],1);bs.inputs['Roughness'].default_value=.78
    if emission:bs.inputs['Emission Color'].default_value=(*color[:3],1);bs.inputs['Emission Strength'].default_value=emission
    M[name]=m;return m
grey=material('场景浅灰',(.32,.36,.41));lightgrey=material('边界灰',(.58,.62,.67));dark=material('深灰',(.035,.045,.065));white=material('脸向浅灰',(.79,.80,.81));black=material('眼睛及设备',(.009,.013,.023))
gold=material('净化金色',(.99,.67,.16),3);pink=material('星光粉红',(1,.23,.57),4);blue=material('星光粉蓝',(.22,.65,1),4);purple=material('星光粉紫',(.68,.30,1),4)
cloudmat=material('黑灵力暗紫代理',(.065,.025,.11));eye=material('苍冥夜竖瞳',(.85,.17,.6),3)
def base(o,name,mat,parent,loc,scale):
    o.name=name;put(o);o.location=loc;o.scale=scale
    if parent:o.parent=parent
    if mat:o.data.materials.append(mat);o.color=mat.diffuse_color
    return o
def empty(name,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None);C.objects.link(o);o.location=loc;o.parent=parent;o.empty_display_size=.18;return o
def cube(name,loc,scale,mat=grey,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1);return base(bpy.context.object,name,mat,parent,loc,scale)
def ball(name,loc,scale,mat=grey,parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=1);o=base(bpy.context.object,name,mat,parent,loc,scale)
    for p in o.data.polygons:p.use_smooth=True
    return o
def cone(name,loc,r1,r2,depth,mat,parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=r1,radius2=r2,depth=depth);return base(bpy.context.object,name,mat,parent,loc,(1,1,1))
def line(name,points,radius,mat,parent=None):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=radius;cu.bevel_resolution=0
    sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
    for v,p in zip(sp.points,points):v.co=(*p,1)
    o=bpy.data.objects.new(name,cu);C.objects.link(o);o.parent=parent;cu.materials.append(mat);o.color=mat.diffuse_color;return o
def k(o,prop,value,f):
    setattr(o,prop,value);o.keyframe_insert(data_path=prop,frame=f)
def loc(o,p,f):k(o,'location',p,f)
def scale(o,p,f):k(o,'scale',p,f)
def rot(o,p,f):k(o,'rotation_euler',p,f)
def pulse(o,a,b,size=(1,1,1)):
    scale(o,(.0001,)*3,max(1,a-1));scale(o,size,a);scale(o,size,b);scale(o,(.0001,)*3,b+1)
font=bpy.data.fonts.load('C:/Windows/Fonts/msyh.ttc');font.pack()
def text(name,body,loc,size,mat=white,parent=None):
    cu=bpy.data.curves.new(name,'FONT');cu.body=body;cu.font=font;cu.size=size;cu.extrude=0
    o=bpy.data.objects.new(name,cu);C.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,0);o.parent=parent;cu.materials.append(mat);o.color=mat.diffuse_color;return o
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,typ,loc_,energy,color,target=None,size=10):
    data=bpy.data.lights.new(name,typ);data.energy=energy;data.color=color
    if typ=='AREA':data.shape='DISK';data.size=size
    if typ=='SPOT':data.spot_size=math.radians(55);data.spot_blend=.35;data.shadow_soft_size=.5
    o=bpy.data.objects.new(name,data);C.objects.link(o);o.location=loc_
    if target:aim(o,target)
    return o

# Field is an estimated staging space, not a surveyed location.
cube('操场地面',(0,3,-.10),(52,38,.2),grey)
for y in [-10,-7,13,16]:cube('跑道边线',(0,y,.012),(46,.06,.012),lightgrey)
for x in [-22,22]:cube('跑道外沿',(x,3,.015),(.06,30,.015),lightgrey)
for x in [-19,19]:
    cube('体育场投光灯立柱',(x,-7,6),(.22,.22,12),grey)
    cube('投光灯灯架',(x,-7,12),(2,.5,1),lightgrey)
    for dx in [-.65,0,.65]:cube('投光灯灯面',(x+dx,-7.3,12),(.45,.1,.65),white)
for x in [-15,15]:
    for row in range(4):cube('低清看台',(x,8+row*1.2,row*.32+.2),(7,1.1,.4+row*.65),grey)
cube('远处教学楼',(0,20,4),(23,4,8),grey)
cube('天台边沿',(0,17.8,8.05),(23,.25,.35),lightgrey)
for x in range(-10,11,3):
    for z in [2,4.3,6.6]:cube('教学楼窗框',(x,17.97,z),(1.6,.05,1.0),dark)
for x,y in [(-12,8),(12,8)]:
    cube('球门横梁',(x,y,2.6),(5,.10,.10),lightgrey)
    for dx in [-2.5,2.5]:cube('球门立柱',(x+dx,y,1.3),(.1,.1,2.6),lightgrey)
leftlight=light('左投光灯','SPOT',(-12,-8,11),3500,(.62,.76,1),(0,-.1,0))
rightlight=light('右投光灯','SPOT',(12,-8,11),3000,(1,.66,.72),(0,-1,0))
light('夜空大面补光','AREA',(0,-6,13),2300,(.63,.72,1),(0,3,0),size=22)
light('后侧轮廓光','AREA',(0,10,10),1800,(.57,.64,1),(0,0,1),size=18)
for lamp,start in [(leftlight,fr(27)),(rightlight,fr(28))]:
    lamp.data.energy=600;lamp.data.keyframe_insert('energy',frame=1)
    lamp.data.energy=0;lamp.data.keyframe_insert('energy',frame=fr(26))
    lamp.data.energy=0;lamp.data.keyframe_insert('energy',frame=start-1)
    lamp.data.energy=7500;lamp.data.keyframe_insert('energy',frame=start+6)

C=collection('02_角色_身份色代理')
R={};H={};B={};LIMBS={}
def humanoid(name,h,col,position,full=True,face=True):
    ma=material('身份_'+name,col);root=empty(name+'_整体移动',position);root['身高米']=h;root['正式造型']='白模代理，非正式资产'
    body=empty(name+'_重心',parent=root);B[name]=body
    torso=cone(name+'_躯干',(0,0,h*.57),h*.115,h*.14,h*.37,ma,body)
    ball(name+'_骨盆',(0,0,h*.32),(h*.13,h*.095,h*.12),ma,body)
    neck=cone(name+'_颈',(0,0,h*.765),h*.055,h*.055,h*.11,ma,body)
    head=empty(name+'_头部朝向',(0,0,h*.83),body);H[name]=head
    ball(name+'_头',(0,0,0),(h*.105,h*.092,h*.17),ma,head)
    if face:
        ball(name+'_脸向',(0,-h*.082,0),(h*.083,h*.024,h*.112),white,head)
        for side in [-1,1]:ball(name+'_眼'+str(side),(side*h*.030,-h*.106,h*.012),(h*.011,h*.008,h*.013),black,head)
        cone(name+'_鼻向',(0,-h*.109,-h*.018),h*.016,0,h*.045,ma,head).rotation_euler=(math.pi/2,0,0)
    limbs={}
    if full:
        for side in [-1,1]:
            shoulder=empty(name+'_肩'+str(side),(side*h*.14,0,h*.71),body)
            cone(name+'_上臂'+str(side),(0,0,-h*.09),h*.038,h*.045,h*.18,ma,shoulder)
            elbow=empty(name+'_肘'+str(side),(0,0,-h*.18),shoulder)
            cone(name+'_前臂'+str(side),(0,0,-h*.085),h*.028,h*.035,h*.17,ma,elbow)
            ball(name+'_手部体块'+str(side),(0,0,-h*.18),(h*.035,h*.029,h*.042),ma,elbow)
            hip=empty(name+'_髋'+str(side),(side*h*.065,0,h*.32),body)
            cone(name+'_腿'+str(side),(0,0,-h*.14),h*.046,h*.059,h*.28,ma,hip)
            cube(name+'_脚'+str(side),(0,-h*.035,-h*.30),(h*.09,h*.15,h*.04),ma,hip)
            limbs[side]=(shoulder,elbow,hip)
    LIMBS[name]=limbs;R[name]=root;return root

def pet(name,position,col):
    ma=material('身份_'+name,col);r=empty(name+'_整体移动',position);r['身高米']=.20;r['世界观']='肩部宠物精灵'
    body=empty(name+'_重心',parent=r);B[name]=body
    ball(name+'_身体',(0,0,.065),(.060,.041,.065),ma,body)
    head=empty(name+'_头部朝向',(0,-.017,.13),body);H[name]=head
    ball(name+'_头',(0,0,0),(.056,.046,.043),ma,head)
    for side in [-1,1]:
        ear=cone(name+'_耳'+str(side),(side*.034,.002,.044),.019,.002,.058,ma,head)
        ball(name+'_眼'+str(side),(side*.020,-.042,.006),(.007,.005,.009),black,head)
    ball(name+'_鼻',(0,-.048,-.006),(.007,.006,.005),black,head)
    tail=ball(name+'_尾',(0,.062,.068),(.034,.085,.035),ma,body);tail.rotation_euler.x=.35
    for side in [-1,1]:ball(name+'_前爪'+str(side),(side*.042,-.025,.019),(.015,.019,.016),ma,body)
    R[name]=r;LIMBS[name]={};return r

for name,data in ACTORS.items():
    if data['kind']=='pet':pet(name,data['pos'],data['color'])
    else:humanoid(name,data['h'],data['color'],data['pos'])
    R[name]['脚底离地基准米']=data['float']
    if data['kind']=='fairy':
        # Distinct silhouettes are identity aids only; no invented official species design.
        line(name+'_悬浮识别环',[(.26*math.cos(t),.18*math.sin(t),.035) for t in [j*math.tau/20 for j in range(21)]],.012,material('身份_'+name,data['color']),R[name])

# Sword, bow and Chinese spear: blocking silhouettes only.
sword=empty('君子兰_剑柄',(0,0,-.28),LIMBS['君子兰精灵'][1][1])
cube('君子兰_护手',(0,0,.02),(.22,.05,.04),lightgrey,sword)
cone('君子兰_剑刃',(0,0,.40),.035,.005,.75,lightgrey,sword)
bow=empty('冰箭_弓',(0,0,-.27),LIMBS['冰箭精灵'][-1][1])
line('冰箭_弓弧',[(.05,-.18*math.sin(t),.48*math.cos(t)) for t in [i*math.pi/16 for i in range(17)]],.022,blue,bow)
line('冰箭_弓弦',[(.05,0,.48),(.05,.12,0),(.05,0,-.48)],.006,white,bow)
spear=empty('幽冥_中式黑缨枪',(0,0,-.24),LIMBS['幽冥精灵'][1][1]);spear.rotation_euler.x=math.pi/2
cone('中式长枪_枪杆',(0,0,.22),.018,.018,1.65,dark,spear)
cone('中式长枪_叶形枪尖',(0,0,1.13),.065,0,.29,lightgrey,spear)
for j in range(7):line('中式黑缨_穗'+str(j),[(0,0,.97),(.09*math.cos(j),.08*math.sin(j),.78)],.008,black,spear)
for who in ['君子兰精灵','冰箭精灵','幽冥精灵']:
    for side in [-1,1]:LIMBS[who][side][0].rotation_euler.x=.45;LIMBS[who][side][1].rotation_euler.x=.65

mic=empty('桃子_右手话筒',(0,0,-.29),LIMBS['桃子'][1][1])
cone('话筒柄',(0,0,.06),.022,.022,.18,dark,mic);ball('话筒头',(0,0,.18),(.047,)*3,lightgrey,mic)
micfx=ball('话筒净化金粉',(0,0,.18),(.075,)*3,gold,mic)
pulse(micfx,fr(57),N)
for name in ['AI精灵','热搜精灵']:
    hand=LIMBS[name][1][1]
    phone=cube(name+'_手机',(0,-.025,-.29),(.10,.021,.19),dark,hand)
    cube(name+'_手机屏',(0,-.038,-.29),(.086,.008,.16),material('手机浅屏',(.20,.47,.61),1),hand)
    rot(LIMBS[name][1][0],(.95,-.18,0),1);rot(LIMBS[name][1][1],(.9,0,0),1)
recorder=cube('信号_录音机',(0,-.10,-.25),(.32,.10,.19),dark,LIMBS['信号精灵'][1][1])
ant=cone('信号_拉长天线',(.12,-.10,.02),.008,.008,.55,lightgrey,LIMBS['信号精灵'][1][1]);scale(ant,(1,1,.2),1);scale(ant,(1,1,.2),fr(52));scale(ant,(1,1,1),fr(52,1))
LIMBS['信号精灵'][1][0].rotation_euler.x=1;LIMBS['信号精灵'][1][1].rotation_euler.x=.6

# Continuous actors, rather than posing an independent layout per shot.
for name,data in ACTORS.items():
    root=R[name];p=Vector(data['pos']);loc(root,p,1)
    if data['kind']!='pet':
        loc(root,p,fr(5));loc(root,p+Vector((.15 if p.x>=0 else -.15,-.48,0)),fr(6,1))
        rot(B[name],(0,0,0),fr(5));rot(B[name],(math.radians(-73),0,.12),fr(6,1));rot(B[name],(math.radians(-73),0,.12),fr(7,.4))
        rot(B[name],(-.35,0,.06),fr(8));rot(B[name],(0,0,0),fr(10,1));loc(root,p,fr(10,1))
        loc(root,p,fr(12));loc(root,p+Vector((.8 if p.x>=0 else -.8,-.45,0)),fr(13,.5));loc(root,p,fr(14,.7))
    if data['kind']=='fairy':
        for f in range(fr(14,1),N+1,24):
            v=Vector(data['pos']);v.z+=.018*math.sin(f*.045+len(name));loc(root,v,f)
    if data['kind']=='pet':
        leader={'粉桃':'桃子','冰果':'欧阳雪','紫珞':'严诺一'}[name]
        # Root path follows the associated lead while keeping face space clear.
        for f in range(1,fr(78),12):
            scene.frame_set(f);a=R[leader].location.copy();a+=Vector((-.31,.045,1.40+.018*math.sin(f*.06)));loc(root,a,f)
    if data['kind']=='girl':
        r=R[name];p=Vector(data['pos']);phase={'桃子':0,'欧阳雪':.8,'严诺一':-.8}[name]
        for f in range(fr(31),N+1,6):
            t=(f-fr(31))/FPS;beat=t*math.tau*2
            pos=p+Vector((.20*math.sin(beat*.25+phase),.10*math.sin(beat*.125+phase),.025*(1-math.cos(beat))))
            loc(r,pos,f);rot(B[name],(.035*math.sin(beat*.5),.055*math.sin(beat*.5+phase),.07*math.sin(beat*.25)),f)
            for side in [-1,1]:
                sh,el,hip=LIMBS[name][side]
                rot(sh,(.45+.35*math.sin(beat*.25+phase+side*.5),side*(.20+.20*math.sin(beat*.125)),0),f)
                rot(el,(.55+.20*math.sin(beat*.5+phase),0,0),f)
                rot(hip,(.12*math.sin(beat*.5+side),0,0),f)
        # Glance toward the threatened defenders while keeping the dance running.
        rot(H[name],(0,0,0),fr(66));rot(H[name],(0,0,2.4),fr(67,1));rot(H[name],(0,0,2.4),fr(68,1));rot(H[name],(0,0,0),fr(69,1))
        rot(H[name],(0,0,0),fr(74));rot(H[name],(0,0,2.35),fr(75));rot(H[name],(0,0,.2),fr(76))

# Digital command acknowledgments and the promised somersault.
for who,shot in [('AI精灵',33),('热搜精灵',40),('信号精灵',36)]:
    rot(H[who],(0,0,0),fr(shot));rot(H[who],(.15,0,.18),fr(shot,.35));rot(H[who],(0,0,0),fr(shot,1))
rot(B['信号精灵'],(0,0,0),fr(36));rot(B['信号精灵'],(math.tau,0,0),fr(36,.18));rot(B['信号精灵'],(math.tau,0,0),fr(36,1))
for who in ['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']:
    r=R[who];p=Vector(ACTORS[who]['pos'])
    # Attack and defense face away from the leads toward the antagonist.
    rot(r,(0,0,0),1);rot(r,(0,0,math.pi),fr(21));rot(r,(0,0,math.pi),N)
    for f in range(fr(67),N+1,12):
        d=.09*math.sin((f-fr(67))*.09);loc(r,p+Vector((0,-.08*(1+math.sin(f*.08)),.02*math.sin(f*.05))),f)
        rot(B[who],(.08+d,.03*math.sin(f*.11),0),f)
    for side in [-1,1]:
        sh,el,hip=LIMBS[who][side];rot(sh,(.5,side*.12,0),fr(24));rot(sh,(1.2,side*.20,0),fr(24,.55));rot(sh,(.55,side*.12,0),fr(25))
        rot(sh,(.7,side*.22,0),fr(67));rot(el,(.7,0,0),fr(67))
    for j in range(2):
        wound=cube(who+'_伤痕占位'+str(j),(.06*(j*2-1),-.13,1.30-j*.25),(.10,.012,.02),material('伤痕灰红',(.35,.15,.18)),r)
        pulse(wound,fr(74),N)

# Pet huddle maintains actual 20cm size: cameras do the magnification.
petcent=Vector((-.05,-1.65,1.50))
for idx,name in enumerate(['粉桃','冰果','紫珞']):
    r=R[name];a=idx*math.tau/3
    scene.frame_set(fr(78)-1);p=r.location.copy();loc(r,p,fr(78)-1)
    for f in range(fr(78),fr(80),6):loc(r,p+Vector((.07*math.sin(f*.18),.07*math.cos(f*.18),.045*math.sin(f*.12))),f)
    dest=petcent+Vector((.106*math.cos(a),.106*math.sin(a),0))
    loc(r,p,fr(80));loc(r,dest,fr(81));loc(r,dest,N)
    # Facing vector local -Y looks inward, foreheads meet without overlapping bodies.
    theta=math.atan2(petcent.x-dest.x,-(petcent.y-dest.y))
    rot(r,(0,0,theta),fr(81));rot(r,(0,0,theta),N)
    for f in range(fr(82),N+1,6):rot(H[name],(.04*math.sin(f*.12),0,0),f)
    for o in [o for o in bpy.data.objects if o.name.startswith(name+'_眼')]:
        scale(o,(1,1,1),fr(82)-1);scale(o,(1,1,.14),fr(82,.25))

C=collection('03_黑灵力与净化_可读代理')
cloud=empty('苍冥夜_云团根',(0,11,6.0));cloud['正式资产']='缺失；暗紫球团及竖瞳仅示意'
for j in range(15):
    a=j*2.4;ball('苍冥夜_云瓣%02d'%j,(math.cos(a)*1.4,math.sin(a)*.65,.8*math.sin(j*1.4)),(.9+.2*random.random(),.65,.70),cloudmat,cloud)
ball('苍冥夜_竖瞳眼底',(0,-1.02,.15),(.95,.10,.44),eye,cloud)
ball('苍冥夜_瞳孔',(0,-1.13,.15),(.075,.025,.34),black,cloud)
scale(cloud,(1,1,1),1);scale(cloud,(.28,)*3,fr(3,1));scale(cloud,(1.30,)*3,fr(4,1));scale(cloud,(1.30,)*3,fr(10,1));scale(cloud,(1.65,)*3,fr(11,1));scale(cloud,(1.65,)*3,fr(24));scale(cloud,(.0001,)*3,fr(25,1));scale(cloud,(.0001,)*3,fr(60));scale(cloud,(.8,)*3,fr(64));scale(cloud,(1.2,)*3,fr(65,1))
loc(cloud,(0,11,6),1);loc(cloud,(0,11,6),fr(63));loc(cloud,(0,18,9.5),fr(64));loc(cloud,(0,18,9.5),fr(65,1));loc(cloud,(0,4.8,2.6),fr(66,1));loc(cloud,(0,4.8,2.6),N)
for f in range(fr(67),N+1,12):
    n=.12*math.sin(f*.10);scale(cloud,(1.0+n,.85+n,.90+n),f)
for j in range(14):
    a=math.tau*j/14
    start=Vector((math.cos(a)*19,11+math.sin(a)*12,4+2*random.random()))
    mist=ball('回收黑雾_%02d'%j,start,(.20,.20,.75),cloudmat)
    loc(mist,start,1);loc(mist,(0,11,6),fr(3,.5));pulse(mist,1,fr(3,.5),(.25,.25,.85))
for shot in [5,12]:
    for j,who in enumerate(['桃子','欧阳雪','严诺一','君子兰精灵','冰箭精灵','幽冥精灵']):
        p=Vector(ACTORS[who]['pos'])+Vector((0,0,1.05));orb=ball('攻击球_%02d_%d'%(shot,j),(0,11,6),(.18,)*3,cloudmat)
        a=fr(shot);b=fr(6,.5) if shot==5 else fr(13,.35)
        loc(orb,(j*.2-.5,10.5,5.6),a);loc(orb,p,b);pulse(orb,a,b,(.18,)*3)
for shot in [24]:
    for j,who in enumerate(['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']):
        start=Vector(ACTORS[who]['pos'])+Vector((0,0,1));orb=ball('联合攻击_'+who,start,(.12,)*3,material('攻击_'+who,ACTORS[who]['color'],2))
        loc(orb,start,fr(24,.35));loc(orb,(0,11,6),fr(25,.2));pulse(orb,fr(24,.35),fr(25,.2),(.12,)*3)
flash=ball('合击爆炸闪光',(0,11,6),(.001,)*3,material('爆炸白光',(1,.90,.73),8));scale(flash,(.001,)*3,fr(25));scale(flash,(7,)*3,fr(25,.35));scale(flash,(.0001,)*3,fr(25,1))
for j,who in enumerate(['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']):
    p=Vector(ACTORS[who]['pos'])
    line('守护能量边界_'+who,[tuple(p+Vector((-.65,.55,.2))),tuple(p+Vector((-.65,.55,1.5))),tuple(p+Vector((.65,.55,1.5))),tuple(p+Vector((.65,.55,.2)))],.025,material('守护_'+who,ACTORS[who]['color'],1))
    for cycle in range(3):
        a=fr(67)+cycle*max(24,(N-fr(67))//4)+j*3;b=a+9
        orb=ball('防线冲击_%d_%d'%(j,cycle),(0,6,2.3),(.12,)*3,eye)
        loc(orb,(0,6,2.3),a);loc(orb,p+Vector((0,.5,.9)),b);pulse(orb,a,b,(.12,)*3)
for idx,ma in enumerate([pink,blue,purple]):
    for j in range(16):
        start=petcent+Vector((.05*math.cos(j),.05*math.sin(j),.15))
        star=ball('萌宠三色星光_%d_%02d'%(idx,j),start,(.018,)*3,ma)
        a=fr(83)+j*3;b=N
        loc(star,start,a);loc(star,(start.x+math.sin(j+idx)*1.4,start.y+.5*math.cos(j),4+j*.14),b);pulse(star,a,b,(.018,)*3)

C=collection('04_步行街与路人_估算白模')
cube('步行街地面',(80,1,-.1),(32,32,.2),grey)
for x in [66,94]:
    for y in [-8,0,8]:
        cube('步行街商场',(x,y,5),(6,7,10),grey)
        cube('商场玻璃体块',(x+(-3.05 if x>80 else 3.05),y,3),(.05,5,4),dark)
cube('幕墙屏后商场',(80,9.6,6),(18,3,12),grey)
light('街区面光','AREA',(80,-6,11),2600,(.7,.8,1),(80,2,0),20)
light('幕墙反射光','AREA',(80,7,5),1100,(.7,.8,1),(80,0,1),8)
citizens=[]
for j,(x,y) in enumerate([(78,-1),(79.2,.3),(82,-.5),(84,2),(76,3),(80,3.6),(83,-3),(77,-4)]):
    name='路人%02d'%(j+1);citizens.append(name);humanoid(name,1.68,(.40+.025*j,.45,.46),(x,y,0))
    theta=(-.5 if j%2 else .8);rot(R[name],(0,0,theta),1)
    for side in [-1,1]:
        sh,el,hip=LIMBS[name][side]
        rot(sh,(1.5 if side==1 else .6,side*.20,0),fr(9));rot(el,(.6,0,0),fr(9))
        for f in range(fr(42),fr(44),12):rot(sh,(.9+.6*math.sin(f*.10+j),side*.3,0),f)
        rot(sh,(1.3,side*.3,0),fr(44));rot(sh,(.15,side*.10,0),fr(47))
    p=Vector(R[name].location);loc(R[name],p,fr(42));loc(R[name],p+Vector((.25*math.sin(j),.15*math.cos(j),0)),fr(43));loc(R[name],p,fr(44))
    rot(R[name],(0,0,theta),fr(43));rot(R[name],(0,0,math.pi),fr(44,1));rot(H[name],(0,0,0),fr(44,1))
    if j in [2,3,6]:
        hand=LIMBS[name][1][1];cube(name+'_观看手机',(0,-.02,-.29),(.10,.02,.18),dark,hand)
        rot(LIMBS[name][1][0],(.95,0,0),fr(44,1));rot(LIMBS[name][1][1],(.9,0,0),fr(44,1))
cry=R[citizens[0]];rot(B[citizens[0]],(.15,0,0),fr(47));loc(cry,(78,-1,-.65),fr(47,.5));loc(cry,(78,-1,-.65),N)
for side in [-1,1]:rot(LIMBS[citizens[0]][side][0],(2.2,side*.08,0),fr(47,.5));rot(LIMBS[citizens[0]][side][1],(1.5,0,0),fr(47,.5))
for j in range(5):
    p=(76+j*1.6,1+math.sin(j),1.2);sm=ball('街区黑雾_'+str(j),p,(.22,.22,.60),cloudmat)
    pulse(sm,fr(9),fr(10)-1,(.22,.22,.60))
    # Separate subjective effect collection timing: no magic visible in ordinary public POV.
    sm2=ball('主观剥离黑雾_'+str(j),p,(.22,.22,.60),cloudmat)
    loc(sm2,p,fr(46));loc(sm2,(p[0],p[1],p[2]+2),fr(46,1));pulse(sm2,fr(46),fr(46,1),(.22,.22,.60))
    beam=line('主观净化光_'+str(j),[(80,7,5),p],.025,gold);pulse(beam,fr(46),fr(46,1))
binroot=empty('被踢翻的垃圾桶',(84,1,0));cone('垃圾桶体',(0,0,.45),.28,.32,.9,grey,binroot)
rot(binroot,(0,0,0),fr(42));rot(binroot,(0,1.4,0),fr(42,.6));rot(binroot,(0,1.4,0),N)
bike=empty('被推倒的单车',(75,-2,0))
for x in [-.5,.5]:line('单车轮',[(x+.28*math.cos(t),0,.35+.28*math.sin(t)) for t in [j*math.tau/20 for j in range(21)]],.02,dark,bike)
line('单车框',[(-.5,0,.35),(0,0,.8),(.5,0,.35),(-.5,0,.35),(-.1,0,.35),(0,0,.8)],.025,lightgrey,bike)
rot(bike,(0,0,0),fr(42));rot(bike,(1.3,0,0),fr(42,.7));rot(bike,(1.3,0,0),N)

# Separate supermarket and footbridge inserts; no implied travel by the leads.
cube('超市地面',(105,0,-.1),(10,10,.2),grey);cube('超市货架',(105,2,1),(5,.8,2),lightgrey)
for j in range(7):cube('超市货品',(103+j*.6,1.5,1.5),(.35,.3,.5),grey)
humanoid('超市路人',1.68,(.45,.47,.39),(105,0,0));cube('举起待砸商品',(0,0,-.28),(.26,.18,.28),lightgrey,LIMBS['超市路人'][1][1])
rot(LIMBS['超市路人'][1][0],(2.6,0,0),1);rot(LIMBS['超市路人'][1][0],(2.6,0,0),fr(48,.8));rot(LIMBS['超市路人'][1][0],(2.45,0,0),fr(48,1))
light('超市顶光','AREA',(105,-1,5),900,(.8,.85,1),(105,0,1),5)
cube('天桥桥面',(119,0,2.9),(12,4,.2),grey)
for y in [-1.7,1.7]:line('天桥护栏',[(113,y,3),(113,y,4.2),(125,y,4.2),(125,y,3)],.05,lightgrey)
humanoid('天桥路人',1.68,(.48,.39,.40),(119,0,3))
for side in [-1,1]:rot(LIMBS['天桥路人'][side][0],(1.6,side*.5,0),1);rot(LIMBS['天桥路人'][side][0],(.15,side*.1,0),fr(49,1))
light('天桥夜光','AREA',(119,-4,9),900,(.65,.76,1),(119,0,3),8)

C=collection('05_公众直播_匿名虚拟舞台与声明')
screenroots=[]
def screen(name,pos,width=8):
    root=empty(name,pos);screenroots.append(root)
    cube(name+'_边框',(0,0,0),(width+.14,.12,width*.5625+.14),dark,root)
    cube(name+'_屏面',(0,-.071,0),(width,.015,width*.5625),material('公众直播底色',(.035,.09,.19),.8),root)
    for idx,who in enumerate(['欧阳雪','桃子','严诺一']):
        color=material('公众虚拟角色_'+who,ACTORS[who]['color'],.7);x=(idx-1)*width*.20
        avatar=empty(name+'_虚拟舞者_'+who,(x,-.09,-width*.02),root)
        # Featureless head and projected dress silhouette intentionally differ from real identity proxies.
        ball(name+'_匿名脸_'+who,(0,0,width*.09),(width*.034,.015,width*.041),color,avatar)
        cone(name+'_虚拟裙_'+who,(0,0,-width*.025),width*.07,width*.027,width*.16,color,avatar)
        for side in [-1,1]:line(name+'_虚拟手臂_'+who+str(side),[(side*width*.025,0,width*.05),(side*width*.09,0,width*.02)],width*.008,color,avatar)
        for f in range(fr(31),N+1,12):rot(avatar,(0,.06*math.sin(f*.08+idx),.08*math.sin(f*.04+idx)),f)
    bar=cube(name+'_声明底条',(0,-.12,-width*.235),(width,.018,width*.08),dark,root)
    text(name+'_作者声明','作者声明：本视频由AI生成',(-width*.46,-.14,-width*.254),width*.032,material('声明白字',(.85,.90,1),1),root)
    for j in range(14):
        a=j*2.4;ball(name+'_虚拟花瓣'+str(j),(width*.43*math.cos(a),-.10,width*.16*math.sin(a)),(width*.012,.01,width*.025),material('虚拟花瓣',(.9,.48,.7),1),root)
    return root
public=screen('步行街幕墙屏',(80,7.9,6),10)
phoneview=screen('手机直播特写_匿名画面',(140,0,2),1.6)
phonegold=line('手机金光_仅主观插入',[(139.5,-.2,1.8),(140,-1,2.3),(140.5,-.2,2.1)],.025,gold);pulse(phonegold,fr(60),fr(60,1))
ranking=empty('热搜页面插入',(145,0,2));cube('热搜页面底',(0,0,0),(4,.12,3),dark,ranking)
text('热搜榜标题','热搜榜',(-1.6,-.08,.90),.45,white,ranking)
text('热搜第一名','1  星岚唱跳社团',(-1.6,-.08,.15),.36,gold,ranking)

C=collection('06_城市传播概览_主观示意')
cube('城市概览基座',(165,0,-.1),(25,25,.2),dark)
citypts=[]
for j in range(24):
    x=156+(j%6)*3.5;y=-8+(j//6)*5;h=2+(j*7%6)
    cube('城市体块%02d'%j,(x,y,h/2),(2.2,2.1,h),grey)
    p=(x,y-1.08,h*.6);citypts.append(p);point=ball('城市净化光点%02d'%j,p,(.12,)*3,gold)
    pulse(point,fr(61)+j*2,N,(.12,)*3)
    if j<4:screen('城市公共屏%02d'%j,(x,y-1.12,h*.65),1.8)
for j in range(len(citypts)-1):
    beam=line('城市净化连线%02d'%j,[citypts[j],citypts[j+1]],.025,gold);pulse(beam,fr(62)+j*2,N)
for j in range(4):
    beam=line('城市净化网格横线%02d'%j,[(155,-8+j*5,1),(175,-8+j*5,1)],.04,gold);pulse(beam,fr(63)+j*6,N)
light('城市概览补光','AREA',(165,-10,20),3500,(.5,.7,1),(165,0,0),25)

C=collection('07_摄影机_绑定切镜标记')
def charhead(name,f):
    scene.frame_set(f);bpy.context.view_layer.update();return H[name].matrix_world.translation.copy()
def cam_spec(r):
    f=r['start'];st=r['style'];sub=r['subject'] or '桃子';target=charhead(sub,f) if sub in H else Vector((0,0,1.3))
    lens=50;move=Vector((0,0,0));follow=False
    if st in ['close','ground','call']:
        lens=65 if st!='call' else 45
        # Keep closeups clear of the shoulder pets; the eye-line belongs to a specific listener.
        y=-1.9 if lens==65 else -3.2;offset=Vector((.34,y,.12))
        if st=='ground':offset=Vector((.8,-1.7,-.45));lens=40
        if sub=='苍冥夜':target=Vector((0,4.8,2.9));offset=Vector((2,-6,1));lens=70
        pos=target+offset;move=Vector((-.10,.12,0));follow=True
    elif st in ['two','partners']:
        target=Vector((0,-.1,1.20));pos=Vector((4.7,-7,2.1));lens=43;move=Vector((-.4,.15,0))
    elif st=='command':
        partner={'桃子':'AI精灵','欧阳雪':'信号精灵','严诺一':'热搜精灵'}[sub]
        target=(charhead(sub,f)+charhead(partner,f))*.5
        pos=target+Vector((.3,-6,1));lens=40;move=Vector((-.35,.15,0))
    elif st=='digital_pov':target=Vector((.5,-2.0,1.3));pos=Vector((0,-.8,1.50));lens=24;move=Vector((0,-.2,0))
    elif st=='cloud_ots':target=Vector((0,9,5.4));pos=Vector((1,-3,1.55));lens=28;move=Vector((-.4,.5,.1))
    elif st in ['cloud_wide','cloud_close','villain','roof']:
        scene.frame_set(f);target=cloud.location.copy()+Vector((0,0,.15))
        lens=55 if st in ['cloud_close','villain'] else 28
        pos=target+Vector((2,-9,1)) if st!='roof' else Vector((7,9,10));move=Vector((-.3,.25,0))
    elif st=='attack_pov':target=Vector((0,9,5.2));pos=Vector((0,-1,1.45));lens=22;move=Vector((.15,-.25,-.15))
    elif st=='impact':target=Vector((0,-1,1));pos=Vector((3,-5,1.15));lens=30;move=Vector((-.4,-.1,-.35))
    elif st=='evade':target=Vector((0,-.8,1.05));pos=Vector((3.5,-5.6,1.6));lens=32;move=Vector((.5,.1,-.1))
    elif st=='black':target=Vector((0,0,-20));pos=Vector((0,0,-19));lens=40
    elif st=='lights_left':target=Vector((0,0,1.15));pos=Vector((-4,-8,2));lens=42;move=Vector((.4,.1,0))
    elif st=='light_tao':target=Vector((0,-1,1.1));pos=Vector((3,-6,1.6));lens=50;move=Vector((-.25,.15,0))
    elif st in ['dance_wide','dance_side','dance_medium']:
        if st=='dance_wide':target=Vector((0,-.4,1));pos=Vector((0,-10,2.6));lens=35;move=Vector((.7,.3,0))
        elif st=='dance_side':target=Vector((0,-.4,1.0));pos=Vector((-5.3,-6.5,1.6));lens=40;move=Vector((1,.2,0))
        else:target=Vector((0,-.8,1.2));pos=Vector((1.5,-5.4,1.65));lens=50;move=Vector((-.35,.25,0))
    elif st in ['defense_wide','defense_hit','defense_ots','defender_close','spear']:
        if st=='defense_wide':target=Vector((0,5.3,2));pos=Vector((6,-2,4));lens=28;move=Vector((-.4,.3,0))
        elif st=='defense_hit':target=Vector((0,4.2,1.8));pos=Vector((5.3,.5,2.5));lens=35;move=Vector((-.35,-.2,0))
        elif st=='defense_ots':target=Vector((0,4,1.5));pos=Vector((.7,-1.8,1.45));lens=28;move=Vector((.3,.1,0))
        else:
            who='幽冥精灵' if st=='spear' else '君子兰精灵';target=charhead(who,f)+Vector((0,0,-.25));pos=target+Vector((2.4,3,.20));lens=50;move=Vector((-.1,-.10,0))
    elif st=='cloud_dive':target=Vector((0,7,4));pos=Vector((-3,.6,1.7));lens=24;move=Vector((0,-.6,0))
    elif st=='street_source':target=Vector((80,2,2.5));pos=Vector((74,-8,3.1));lens=30;move=Vector((.5,.3,.3))
    elif st in ['street_riot','street_pair','street_turn','street_purify','street_cry']:
        if st=='street_cry':target=Vector((78,-1,1));pos=Vector((79,-3,1.1));lens=65;move=Vector((-.15,.10,-.05))
        elif st=='street_pair':target=Vector((78.6,0,1.30));pos=Vector((76,-3.6,1.55));lens=48;move=Vector((.1,.1,0))
        elif st=='street_turn':target=Vector((81,2,2.0));pos=Vector((77,-4,1.60));lens=32;move=Vector((.3,.4,.1))
        else:target=Vector((80,2,2));pos=Vector((73,-8,3));lens=28;move=Vector((.5,.4,0))
    elif st in ['phone_public','phone_gold']:target=Vector((140,0,2));pos=Vector((140,-2.4,2));lens=50;move=Vector((0,.1,0))
    elif st in ['screen_public','screen_transition']:target=Vector((80,7.9,6));pos=Vector((80,-5,5.8));lens=40;move=Vector((0,.2,.1))
    elif st=='market':target=Vector((105,0,1.5));pos=Vector((106.5,-3.5,1.7));lens=50;move=Vector((-.1,.1,0))
    elif st=='bridge':target=Vector((119,0,4.3));pos=Vector((121,-5,4.7));lens=50;move=Vector((-.15,.1,0))
    elif st=='ai_ots':target=Vector((0,-.6,1.25));pos=Vector((-5.3,-4,1.85));lens=32;move=Vector((.3,0,0))
    elif st in ['recorder','typing']:
        who='信号精灵' if st=='recorder' else '热搜精灵';target=charhead(who,f)+Vector((0,-.15,-.38));pos=target+Vector((.7,-1.5,.12));lens=60;move=Vector((-.07,.05,0))
    elif st=='ranking':target=Vector((145,0,2));pos=Vector((145,-5.1,2));lens=50
    elif st=='microphone':scene.frame_set(f);bpy.context.view_layer.update();target=mic.matrix_world.translation+Vector((0,0,.12));pos=target+Vector((.40,-1.1,.15));lens=70;move=Vector((-.06,.05,0))
    elif st=='city_screen':target=Vector(citypts[0]);pos=target+Vector((0,-4,.4));lens=45;move=Vector((.1,.1,0))
    elif st in ['city_points','city_lines','city_plane']:target=Vector((165,0,1.5));pos=Vector((165,-17,24));lens=28;move=Vector((0,.5,1))
    elif st.startswith('pets') or st=='pet_idea':
        if st in ['pets_worry','pet_idea']:
            target=charhead('粉桃',f);pos=target+Vector((.18,-.52,.08));lens=55;follow=True;sub='粉桃';move=Vector((-.02,.02,0))
        else:target=petcent+Vector((0,0,.12));pos=target+Vector((.42,-.75,.30));lens=65;move=Vector((-.05,.04,.02))
    elif st=='stars_sky':target=Vector((0,-1,4));pos=Vector((2,-5,2));lens=28;move=Vector((0,.15,2))
    else:raise RuntimeError(st)
    return pos,target,lens,move,follow,sub

for r in S:
    pos,target,lens,move,follow,sub=cam_spec(r)
    data=bpy.data.cameras.new('镜头%02d'%r['id']);data.lens=lens;data.sensor_width=36;data.clip_start=.015;data.clip_end=500
    data.passepartout_alpha=1;data.show_passepartout=True
    cam=bpy.data.objects.new('CAM_%02d_%s'%(r['id'],r['title']),data);C.objects.link(cam)
    data.dof.use_dof=True;data.dof.aperture_fstop=5.6 if lens<60 else 4
    focus=empty('FOCUS_%02d'%r['id'],target);data.dof.focus_object=focus
    for f,part in [(r['start'],0),(r['end'],1)]:
        current_target=charhead(sub,f) if follow and sub in H else target
        delta=current_target-target
        p=pos+delta+move*part;t=current_target
        loc(cam,p,f);aim(cam,t);cam.keyframe_insert('rotation_euler',frame=f);loc(focus,t,f)
    marker=scene.timeline_markers.new('%02d_%s'%(r['id'],r['title']),frame=r['start']);marker.camera=cam
    cam['角色视角']=r['view'];cam['运动动机']=r['motive'];cam['场次']=r['scene'];cam['帧段']=[r['start'],r['end']]
    r['camera']=cam.name;r['lens']=lens;r['fstop']=data.dof.aperture_fstop

# Survey cameras are kept separate from edit markers.
for name,pos,target,lens in [('MASTER_操场总览',(22,-26,19),(0,4,1),32),('MASTER_操场俯视',(0,2,38),(0,2,0),35),('MASTER_步行街',(99,-19,18),(80,2,2),32)]:
    data=bpy.data.cameras.new(name);data.lens=lens;cam=bpy.data.objects.new(name,data);C.objects.link(cam);cam.location=pos;aim(cam,target);data.passepartout_alpha=1

# Copy only selected known images into episode-local storage, then pack.
project=EP.parent
sources={
 '桃子':'桃子/桃子变身装.png','欧阳雪':'欧阳雪/欧阳雪动作.png','严诺一':'严诺一/严诺一变身装.png',
 '粉桃':'粉桃/吉卜星愿狐粉桃整合图.png','冰果':'冰果/吉卜星愿狐冰果_发光.png','紫珞':'紫珞/吉卜星愿狐紫珞_发光.png'}
assetlog=[]
for who,rel in sources.items():
    src=project/'第03集/02_资产/角色'/rel;dst=ASSET/'正式图'/src.name
    shutil.copy2(src,dst);image=bpy.data.images.load(str(dst));image.name='正式参考_'+who;image.pack();image.filepath=bpy.path.relpath(str(dst),start=str(OUT));image.use_fake_user=True
    assetlog.append(dict(actor=who,path=str(dst.relative_to(EP)),sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),status='已有同剧指定图；本集正式连续造型尚未独立审核'))

# Temporary generated rhythm and synthetic cues, not a song or final performance.
def tonefile(path,seconds,fn,sr=22050):
    samples=bytearray()
    for i in range(round(seconds*sr)):
        samples.extend(struct.pack('<h',max(-32767,min(32767,round(fn(i/sr)*32767)))))
    with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(samples)
sounddir=ASSET/'声音'
beatlen=(N-fr(31)+1)/FPS
tonefile(sounddir/'临时120BPM节拍_无歌词.wav',beatlen,lambda t:.12*math.sin(math.tau*75*t)*math.exp(-((t% .5)*23))+.035*math.sin(math.tau*540*t)*math.exp(-((t%.25)*65)))
tonefile(sounddir/'临时冲击.wav',.45,lambda t:.24*math.sin(math.tau*(75-50*t)*t)*math.exp(-t*10))
tonefile(sounddir/'临时能量掠过.wav',.40,lambda t:.12*math.sin(math.tau*(270+1700*t)*t)*math.sin(math.pi*t/.4))
tonefile(sounddir/'临时星光.wav',3,lambda t:.06*math.sin(math.tau*880*t)*math.exp(-t*1.3)+.04*math.sin(math.tau*1320*t)*math.exp(-t))
seq=scene.sequence_editor_create();soundlog=[]
def audio(name,path,start,channel,volume):
    strip=seq.strips.new_sound(name,str(path),channel,start);strip.volume=volume;strip.sound.pack();strip.sound.filepath=bpy.path.relpath(str(path),start=str(OUT));soundlog.append(dict(name=name,start=start,end=strip.frame_final_end,channel=channel,file=path.name,packed=True));return strip
for r in S:
    if r['text']:
        audio('临时对白_%02d_%s'%(r['id'],r['speaker']),sounddir/('D%02d.wav'%r['id']),r['start']+7,2,.9)
beat=audio('仅拍点_无正式歌曲',sounddir/'临时120BPM节拍_无歌词.wav',fr(31),1,.32)
for r in S:
    if r['text'] and r['start']>=fr(31):
        for f,vol in [(r['start']-1,.32),(r['start']+1,.13),(r['end']-2,.13),(r['end']+1,.32)]:beat.volume=vol;beat.keyframe_insert('volume',frame=f)
for i in [6,13,25,67,74]:audio('占位冲击_%02d'%i,sounddir/'临时冲击.wav',fr(i),3,.65)
for i in [5,12,24,66]:audio('占位飞行_%02d'%i,sounddir/'临时能量掠过.wav',fr(i),4,.6)
audio('结尾三色星光占位',sounddir/'临时星光.wav',fr(83),3,.75)

# Predictable interpolation for high-speed attacks; modest easing elsewhere.
for o in bpy.data.objects:
    if not o.animation_data or not o.animation_data.action:continue
    action=o.animation_data.action
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
    except Exception:pass

scene['当前版本']='v01_导演自审前工作版'
scene['审核边界']='白模摄影/空间/时机；无正式歌曲与精细表演；未Seedance实测'
scene['世界观确认']='人形精灵1.55m，脚底悬浮0.30m；冰麒麟为人形；三萌宠0.20m'
scene['剧本原文路径']='../01_剧本/第29集_用户原始剧本.md'
scene['总秒数']=N/FPS
scene['用户授权']='由助手决定拍法并自审到工程交付'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.clip_end=500
        area.spaces.active.shading.type='MATERIAL'
scene.frame_set(1);scene.camera=bpy.data.objects[S[0]['camera']]
scene.render.use_sequencer=False
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v01.blend'))
(OUT/'镜头表.json').write_text(json.dumps(S,ensure_ascii=False,indent=2),encoding='utf-8')
(ASSET/'正式素材迁移记录.json').write_text(json.dumps(assetlog,ensure_ascii=False,indent=2),encoding='utf-8')
(ASSET/'声音/声音时间表.json').write_text(json.dumps(soundlog,ensure_ascii=False,indent=2),encoding='utf-8')
print('BUILD_COMPLETE',N,N/FPS,len(S),len(soundlog),'OBJECTS',len(bpy.data.objects),flush=True)
