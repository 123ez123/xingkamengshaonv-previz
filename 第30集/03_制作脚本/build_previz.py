import bpy, math, json, random
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
OUT=R/'04_新版预演/E30_30-1_30-2_v001.blend'
random.seed(30)
bpy.ops.wm.read_factory_settings(use_empty=True)
M={}
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);M[name]=m;return m
for n,c in {'场景':(.62,.65,.68),'路':(.43,.46,.49),'亮灰':(.82,.84,.86),'脸向':(.045,.055,.07),'桃子':(.95,.28,.45),'欧阳雪':(.22,.61,1),'严诺一':(.55,.25,.87),'森木宇':(.19,.49,.28),'精灵A':(.68,.86,.49),'精灵B':(.38,.71,.97),'精灵C_缺图':(.88,.65,.3),'炮仗花_缺图':(.85,.38,.13),'君子兰':(.84,.85,.98),'冰箭_缺图':(.12,.88,.87),'冰麒麟':(.46,.58,.89),'幽冥':(.36,.12,.24),'玄舞':(.69,.59,.24),'苍冥夜':(.075,.075,.11),'黑雾':(.15,.13,.19),'金光':(1,.8,.2),'盾':(.38,.82,.87),'白光':(1,.96,.73)}.items():mat(n,c)
SC=None;COL=None;shots=[];rigs={};scene_meta={}
def col(name):
 c=bpy.data.collections.new(name);SC.collection.children.link(c);return c
def move_to(o,c):
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o)
def obj(name,kind,loc,scale,material,parent=None,collection=None):
 if kind=='ball':bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=loc)
 elif kind=='cone':bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=1,radius2=.65,depth=2,location=loc)
 else:bpy.ops.mesh.primitive_cube_add(size=2,location=loc)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(M[material]);move_to(o,collection or COL)
 if parent:o.parent=parent;o.location=loc
 if kind=='ball':
  for p in o.data.polygons:p.use_smooth=True
 return o
def empty(name,loc=(0,0,0),parent=None):
 o=bpy.data.objects.new(name,None);COL.objects.link(o);o.location=loc;o.parent=parent;o.empty_display_size=.15;return o
def key(o,t,loc=None,rot=None,scale=None):
 f=round(t*24)+1
 for attr,v in [('location',loc),('rotation_euler',rot),('scale',scale)]:
  if v is not None:setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=f)
def appear(o,a,b,base=None):
 s=base or tuple(o.scale)
 key(o,0,scale=(.00001,)*3);key(o,max(0,a-.04),scale=(.00001,)*3);key(o,a,scale=s);key(o,b,scale=s);key(o,b+.04,scale=(.00001,)*3)
def rod(name,a,b,r,material,parent=None):
 a,b=Vector(a),Vector(b);o=obj(name,'ball',(a+b)*.5,(r,r,(b-a).length/2+r*.25),material,parent)
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return o
def line(name,pts,r,material,parent=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1
 sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,cu);COL.objects.link(o);o.data.materials.append(M[material]);o.parent=parent;return o
def setup(name,duration):
 global SC,COL
 SC=bpy.data.scenes.new(name);bpy.context.window.scene=SC
 SC.render.engine='BLENDER_WORKBENCH';SC.render.resolution_x=960;SC.render.resolution_y=540;SC.render.resolution_percentage=100;SC.render.fps=24
 SC.frame_start=1;SC.frame_end=duration*24;SC.world=bpy.data.worlds.new(name+'_World');SC.world.color=(.12,.12,.12)
 sh=SC.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.4;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';sh.show_specular_highlight=False
 SC.view_settings.view_transform='Standard';SC.render.image_settings.file_format='PNG';SC.render.film_transparent=False
 COL=col('01_空间');scene_meta[name]={'duration':duration};return SC
def rig(name,xy,h,material,angle=0,floatz=0,pet=False,missing=False):
 global COL
 root=empty(name+'_ROOT',(xy[0],xy[1],floatz));root.rotation_euler.z=angle;root['角色']=name;root['身高m']=h;root['脚离地m']=floatz;root['正式图状态']='缺正式图，中性代理' if missing else '已核对并本地复制'
 if pet:
  obj(name+'_体','ball',(0,0,h*.35),(h*.31,h*.4,h*.28),material,root)
  head=obj(name+'_头','ball',(0,-h*.12,h*.7),(h*.31,h*.26,h*.29),material,root)
  for side in [-1,1]:obj(name+'_耳','cone',(side*h*.2,-h*.08,h*.91),(h*.09,h*.07,h*.18),material,root)
  for side in [-1,1]:obj(name+'_眼','ball',(side*h*.12,-h*.36,h*.76),(h*.045,h*.035,h*.05),'脸向',root)
  obj(name+'_尾','ball',(h*.2,h*.38,h*.45),(h*.16,h*.32,h*.2),material,root)
  r={'root':root,'head':head,'h':h,'body':root,'arms':{}};rigs[(SC.name,name)]=r;return r
 # A single connected torso/head pivot; ground feet stay independent of recoil.
 body=empty(name+'_重心',(0,0,h*.25),root)
 obj(name+'_躯干','cone',(0,0,h*.30),(h*.15,h*.105,h*.25),material,body)
 head=empty(name+'_目光',(0,0,h*.61),body)
 obj(name+'_头','ball',(0,0,0),(h*.104,h*.095,h*.13),material,head)
 for side in [-1,1]:obj(name+'_眼','ball',(side*h*.039,-h*.087,h*.015),(h*.015,h*.017,h*.016),'脸向',head)
 obj(name+'_鼻向','cone',(0,-h*.109,-h*.009),(h*.025,h*.032,h*.026),'脸向',head)
 for side in [-1,1]:
  rod(name+'_腿',(side*h*.065,0,h*.05),(side*h*.065,0,h*.39),h*.048,material,root)
  obj(name+'_脚','box',(side*h*.065,-h*.025,h*.032),(h*.05,h*.09,h*.032),material,root)
 arms={}
 for side in [-1,1]:
  pivot=empty(name+('_左臂' if side<0 else '_右臂'),(side*h*.16,0,h*.44),body)
  rod(name+'_粗臂',(0,0,0),(side*h*.025,-h*.02,-h*.29),h*.035,material,pivot);arms[side]=pivot
 r={'root':root,'body':body,'head':head,'arms':arms,'h':h};rigs[(SC.name,name)]=r
 return r
def face(r,t,angle,pitch=0):key(r['head'],t,rot=(pitch,0,angle))
def lean(r,t,pitch=0,roll=0):key(r['body'],t,rot=(pitch,roll,0))
def arm(r,t,side,pitch=0,roll=0):key(r['arms'][side],t,rot=(pitch,roll,0))
def move(r,seq):
 for t,p,a in seq:key(r['root'],t,loc=p,rot=(0,0,a))
def headpos(r,t):
 SC.frame_set(round(t*24)+1);bpy.context.view_layer.update();return r['head'].matrix_world.translation.copy()
def camera(code,a,b,pos,target,lens,pov,content,motive,endpos=None,endtarget=None,dof=False):
 data=bpy.data.cameras.new('CAM_'+code);o=bpy.data.objects.new('CAM_'+code+'_'+content[:16],data);COL.objects.link(o);data.lens=lens;data.sensor_width=36;data.passepartout_alpha=1;data.clip_end=300
 for t,p,q in [(a,pos,target),(b-.042,endpos or pos,endtarget or target)]:
  o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();key(o,t,loc=p,rot=o.rotation_euler)
 data.dof.use_dof=dof;data.dof.focus_distance=(Vector(target)-Vector(pos)).length;data.dof.aperture_fstop=4 if dof else 8
 m=SC.timeline_markers.new(code+' '+content,frame=round(a*24)+1);m.camera=o
 o['视角']=pov;o['动机']=motive;o['表演节点']=content
 shots.append({'场':SC.name,'镜号':code,'起帧':round(a*24)+1,'止帧':round(b*24),'秒':b-a,'焦段':lens,'视角':pov,'内容':content,'运镜动机':motive,'相机':o.name})
 if not SC.camera:SC.camera=o
 return o
def close(code,a,b,r,lens,pov,content,motive,side=1,distance=2.8,push=0):
 q=headpos(r,a+.1);SC.frame_set(round(a*24)+1);rot=r['root'].rotation_euler.z
 forward=Vector((math.sin(rot),-math.cos(rot),0));right=Vector((math.cos(rot),math.sin(rot),0))
 p=q+forward*distance+right*side*.55+Vector((0,0,.04));qe=headpos(r,b-.1)
 return camera(code,a,b,p,q,lens,pov,content,motive,p-forward*push+(qe-q),qe,True)
def ring(name,center,radius,material,parent=None):
 return line(name,[(center[0]+radius*math.cos(i*math.tau/48),center[1]+radius*math.sin(i*math.tau/48),center[2]) for i in range(49)],.018,material,parent)

# 30-1 continuous scene, then camera coverage.
setup('30-1_精灵世界',42)
obj('山谷基面','box',(0,2,-.3),(25,25,.3),'场景')
line('石路',[(-7,-12,.02),(-4,-5,.02),(0,1,.02),(2,7,.02),(5,14,.02)],.9,'路')
for x,y in [(-8,3),(-9,10),(8,6),(11,13),(-12,-6)]:
 obj('树干','cone',(x,y,2),(.35,.35,2),'路');obj('树冠','ball',(x,y,4.4),(2.2,2,1.8),'亮灰')
for x,y in [(-7,9),(9,10)]:
 obj('石屋','box',(x,y,1.3),(2,2,1.3),'场景');roof=obj('屋顶','cone',(x,y,3),(3,3,1),'路');roof.rotation_euler.z=math.pi/4
for i in range(6):obj('路边石块','ball',(-4+i*.5,4+i*.5,.25),(.5,.4,.3),'亮灰')
COL=col('02_连续调度')
A=rig('精灵A',(-1.7,1),1.55,'精灵A',floatz=.3)
B=rig('精灵B',(1.3,1.9),1.55,'精灵B',floatz=.3)
C=rig('精灵C',(3.1,3.8),1.55,'精灵C_缺图',floatz=.3,missing=True)
mentor=rig('森木宇',(-4.2,3.4),1.8,'森木宇')
move(A,[(0,(-2.3,.4,.3),-.5),(2.5,(-1.7,1,.3),-.5),(3.8,(-1.7,1,.3),0),(5,(-1.7,1,.3),-.25),(14,(-1.7,1,.3),-.25),(16,(-1.7,1,.3),-.7),(26,(-1.7,1,.3),-.7),(29,(-1.7,1,.3),0)])
move(B,[(0,(1.8,2.5,.3),1.2),(3.6,(1.3,1.9,.3),1.2),(5,(1.3,1.9,.3),.35),(14,(1.3,1.9,.3),.35),(15,(1.3,1.9,.3),.75),(29,(1.3,1.9,.3),.75),(31,(1.3,1.9,.3),0)])
move(C,[(0,(3.1,3.8,.3),-1),(5,(3.1,3.8,.3),.15)])
for r in [A,B,C]:
 face(r,0,0);face(r,4,0);face(r,5,0,-.08);face(r,7,0,.1);face(r,30,0,0);face(r,32,0,.12)
 lean(r,0,0);lean(r,3,.08);lean(r,5,0);lean(r,31,-.04)
for r in [A,B,C]:
 for side in [-1,1]:arm(r,31,side,0);arm(r,32,side,-.5,side*.35)
arm(mentor,36,1,0);arm(mentor,37,1,-2.3);arm(mentor,40,1,-2.3)
COL=col('03_祝福路径')
for r,ma in [(A,'精灵A'),(B,'精灵B'),(C,'精灵C_缺图')]:
 p=r['root'].location;beam=rod('自身色祝福汇聚',(p.x,p.y,1.4),(0,3,5.8),.08,ma);appear(beam,32,36)
beam=rod('巨光柱冲天',(0,3,0),(0,3,14),.45,'白光');appear(beam,34.5,40)
guide=line('森木宇绿光引向右方',[(-4.2,3.4,1.5),(0,3,7),(5,3,11),(12,3,7),(17,3,0)],.12,'森木宇');appear(guide,38,42)
COL=col('04_摄影')
camera('01_01',0,4,(3,-7,2.4),(-1,1,1.3),35,'精灵A','日常被歌声打断','随A活动，听见时停机',(2.3,-6,2.1),(-1.7,1,1.4))
close('01_02',4,7,A,85,'精灵A','侧耳转向歌声','注意被声音牵引',distance=2.8,push=.2)
close('01_03',7,14,A,65,'精灵A','原来有人类星卡师为守护我们，努力跟黑暗力量战斗。','从感受到理解，轻推',distance=3,push=.25)
close('01_04',14,20,B,75,'精灵B','人类竟然会为了保护精灵世界而愿意牺牲自己？','反问后的停顿',distance=3)
close('01_05',20,26,C,75,'精灵C','居然有人类在危险关头时选择守护我们的世界。','惊讶变为认同',distance=3)
close('01_06',26,30,A,65,'精灵A','我们也出一份力吧！','决定后抬头',distance=3,push=.15)
close('01_07',30,32,B,75,'精灵B','好啊！','接住同伴的决定',distance=3)
camera('01_08',32,36,(7,-8,4),(0,2,2),28,'精灵群体','闭眼，自己的颜色交汇为光柱','先认出贡献者再抬头',(7,-8,5.5),(0,3,5))
camera('01_09',36,42,(-2,-.4,2.05),(-4.2,3.4,1.55),50,'森木宇','竟然能得到精灵们的祝福。绿光引向右方','先读微笑再随抬手摇向右',(-1,-1,3.5),(8,3,8))

# 30-2 fixed geography in meters: enemy north, girls south, exit southwest.
setup('30-2_操场夜',165)
obj('操场','box',(0,0,-.25),(28,36,.25),'场景')
obj('跑道','box',(0,0,-.03),(20,29,.03),'路');obj('内场','box',(0,0,.015),(16,25,.015),'场景')
for x in [-16,16]:line('场线',[(x,-25,.05),(x,25,.05)],.025,'亮灰')
for y in [-25,0,25]:line('场线',[(-16,y,.05),(16,y,.05)],.025,'亮灰')
ring('中圈',(0,0,.05),4,'亮灰')
for x,w,h in [(-19,7,8),(-5,7,9),(9,7,7),(20,4,8)]:
 obj('教学楼','box',(x,31,h*.5),(w,3,h*.5),'场景')
 for xx in range(int(x-w+1),int(x+w),2):
  for z in [2,4,6]:obj('窗洞','box',(xx,27.96,z),(.45,.06,.65),'路')
obj('钟塔','box',(-8,30,8),(2,3,8),'亮灰');obj('钟塔尖顶','cone',(-8,30,18),(3,3,3),'路')
clock=ring('钟盘',(-8,26.95,12.2),1.1,'脸向');clock.rotation_euler.x=math.pi/2;clock.location=(0,14.8,-14.75)
for x in [-22,22]:
 for y in [-20,0,20]:rod('灯柱',(x,y,0),(x,y,7),.08,'路');obj('灯头','ball',(x,y,7),(.25,.25,.15),'亮灰')
for x in [-9,-5]:obj('出口门柱','box',(x,-24,1.6),(.25,.4,1.6),'亮灰')
COL=col('02_连续调度')
girls=[rig('桃子',(-1.25,-4.8),1.6,'桃子',math.pi),rig('欧阳雪',(0,-5.3),1.6,'欧阳雪',math.pi),rig('严诺一',(1.25,-4.8),1.6,'严诺一',math.pi)]
guards=[]
for name,xy,ma in [('炮仗花精灵',(-2.8,1),'炮仗花_缺图'),('君子兰精灵',(-1.6,1.4),'君子兰'),('冰箭精灵',(-.6,1.8),'冰箭_缺图'),('冰麒麟',(.6,1.8),'冰麒麟'),('幽冥精灵',(-4,3.8),'幽冥'),('玄舞精灵',(4,3.8),'玄舞')]:guards.append(rig(name,xy,1.55,ma,math.pi if xy[1]<2 else (math.pi*.7 if xy[0]<0 else -math.pi*.7),missing='缺图' in ma))
enemy=rig('苍冥夜',(0,8),1.55,'苍冥夜',floatz=1.4)
mentor=rig('森木宇',(7,-8),1.8,'森木宇',-.7)
for o in [mentor['root']]:appear(o,44,165,(1,1,1))
pets=[]
for i,(name,ma) in enumerate([('粉桃','桃子'),('冰果','欧阳雪'),('紫珞','严诺一')]):
 p=rig(name,(girls[i]['root'].location.x+.29,girls[i]['root'].location.y),.2,ma,math.pi,floatz=1.4,pet=True);pets.append(p)
# Continuous enemy trajectories, no resets at cuts. First failed bypass feeds second assault.
move(enemy,[(0,(0,8,1.4),0),(5.6,(0,8,1.4),0),(6.7,(0,7.6,1.4),0),(7.25,(0,2.8,1.3),0),(7.37,(0,2.8,1.3),0),(8.2,(0,3.6,1.8),0),(10.5,(0,4.2,1.8),0),(12,(0,4.2,1.8),0),(13,(3,3,1.8),0),(14.2,(3.5,.2,1.8),0),(15.5,(0,4.3,1.4),0),(16.6,(0,4.3,1.4),0),(17.1,(0,2.5,1.3),0),(17.22,(0,2.5,1.3),0),(18.5,(0,3.4,1.7),0),(21,(0,4.2,1.8),0),(26.5,(0,4.2,1.8),0),(28,(0,7.2,1.8),0),(52,(0,7.2,1.8),0),(57.5,(0,7.2,1.8),0),(58,(0,3.8,1.8),0),(65,(0,4.2,1.8),0),(74,(0,4.2,1.8),0),(77,(0,4.2,1.8),0)])
key(enemy['root'],0,scale=(1,1,1));key(enemy['root'],55,scale=(1,1,1));key(enemy['root'],57.5,scale=(1.6,1.6,1.6));key(enemy['root'],74,scale=(1.6,)*3);key(enemy['root'],77.5,scale=(.0001,)*3)
for idx,r in enumerate(guards):
 home=tuple(r['root'].location);a=r['root'].rotation_euler.z
 move(r,[(0,home,a),(7,home,a),(7.35,(home[0],home[1]-.2,home[2]),a),(8.5,home,a),(17,home,a),(17.3,(home[0]+(.08 if idx%2 else -.08),home[1]-.38,home[2]),a),(20,(home[0],home[1]-.18,home[2]),a),(26,home,a),(78,home,a)])
 for t,v in [(0,-.05),(6.8,-.08),(7.3,.19),(7.42,.19),(8.5,-.05),(16.7,-.1),(17.25,.3),(17.4,.3),(19,.14),(26,-.05),(56,-.1),(58,.12),(59,-.1),(66,-.08),(78,0)]:lean(r,t,v)
 for side in [-1,1]:
  for t,pitch in [(0,-.25),(6.7,-1.3),(9,-.7),(16.5,-1.4),(20,-1),(28,-.3),(57,-.5),(58.2,-1.7),(60,-.4),(62,-1.9),(64,-.4),(66,-1.4),(70,-.5),(78,0)]:arm(r,t,side,pitch,side*.1)
for i,r in enumerate(girls):
 home=tuple(r['root'].location)
 move(r,[(0,home,math.pi),(14,home,math.pi),(15,(home[0],home[1]-.22,0),math.pi),(22,(home[0],home[1]-.22,0),math.pi),(23,(home[0]+(.1 if i!=0 else -.1),home[1]-.55,0),math.pi),(27,home,math.pi),(33,home,math.pi),(35,home,math.pi+(i-1)*-.35),(43,home,math.pi),(46,home,2.2),(52,home,math.pi),(70,home,math.pi),(78,home,math.pi),(82,home,math.pi),(86,(3.1+i*.85,-7-i*.3,0),1.0),(103,(3.1+i*.85,-7-i*.3,0),1.0),(108,(3.1+i*.85,-7-i*.3,0),1.0),(156,(3.1+i*.85,-7-i*.3,0),1.0),(158,(3.1+i*.85,-7-i*.3,0),0),(160,(3.7+i*.7,-7.3,0),0),(165,(3.7+i*.7,-7.3,0),0)])
 for t,v in [(0,0),(14,0),(15,.12),(21,.12),(23,.2),(27,-.08),(33,0),(82,0),(86,.08),(102,.08),(108,.02),(144,0),(159,-.05),(163,.04)]:lean(r,t,v)
 for t,p in [(0,0),(22,-.1),(23,-.18),(27,-.3),(32,0),(85,.12),(87,.2),(102,.2),(107,.1),(143,0),(160,.1)]:face(r,t,0,p)
 for side in [-1,1]:
  for t,pitch in [(0,0),(22,0),(23,-.8),(27,-1),(33,-.35),(69,0),(70,-1.8 if i==0 else -.4),(74,-1.8 if i==0 else -.4),(78,0),(84,0),(85,-.8),(86,-1.25),(103,-1.25),(144,-.1),(159,-.6),(161,-1.2),(165,-1.2)]:arm(r,t,side,pitch,side*.15)
 # colour identity persists during blessing; halo denotes upgrade without inventing clothes.
 for side in [-1,1]:
  halo=ring(r['root'].name+'_升级光环',(0,0,1.2),.4,'金光',r['root']);appear(halo,29,78)
 # removable chain has independent palm presentation, kept below face.
 chain=ring(r['root'].name+'_星手链',(0,-.42,1.03),.075,['桃子','欧阳雪','严诺一'][i],r['root'])
 appear(chain,27,31)
 chain2=ring(r['root'].name+'_呈上手链',(0,-.44,1.04),.075,['桃子','欧阳雪','严诺一'][i],r['root']);appear(chain2,86 if i==0 else 104,144)
for i,p in enumerate(pets):
 g=girls[i]
 # Follow shoulder in world space, with discrete startled recoil, then jump into embrace.
 for t in [0,14,15,22,23,27,33,35,43,46,52,70,78,82,86,103,108,156,158,160]:
  SC.frame_set(round(t*24)+1);bpy.context.view_layer.update();q=g['root'].location.copy();q+=Vector((.3,0,1.4));key(p['root'],t,loc=q,rot=(0,0,g['root'].rotation_euler.z))
 SC.frame_set(3841);q=g['root'].location.copy();key(p['root'],160.25,loc=q+Vector((.4,-.3,1.6)));key(p['root'],160.7,loc=q+Vector((.1,-.3,1.02)));key(p['root'],161,loc=q+Vector((.1,-.3,1.02)));key(p['root'],165,loc=q+Vector((.1,-.3,1.02)))
# Mentor sees confession; leaves through established exit, turns on final quip.
move(mentor,[(44,(7,-8,0),-1.15),(52,(7,-8,0),-1.15),(82,(7,-8,0),-1.15),(87,(6.2,-7,0),-1.15),(144,(6.2,-7,0),-1.15),(145,(6.2,-7,0),-.65),(150,(-2,-17,0),-.65),(153,(-5,-21,0),-.65),(154,(-5,-21,0),2.1),(156,(-5,-21,0),2.1),(160,(-7,-24.5,0),-.6),(165,(-9,-27,0),-.6)])
for t,p in [(44,0),(87,.07),(108,0),(130,0),(143,-.03),(153,0),(154,-.04)]:face(mentor,t,0,p)
COL=col('03_技能_时间清楚')
# Darkness is a hollow set of streaks rather than opaque body-obscuring volume.
for i in range(5):
 pts=[(.48*math.cos(j*.3+i),.48*math.sin(j*.3+i),j*.07) for j in range(26)]
 o=line('缠身黑雾',pts,.05,'黑雾',enemy['root'])
# Visible shield outline leaves all main faces unobstructed.
for r in guards:
 x,y,z=r['root'].location;shield=line('防御光盾_'+r['root'].name,[(x-.5,y+.55,.35),(x-.5,y+.55,1.7),(x+.5,y+.55,1.7),(x+.5,y+.55,.35),(x-.5,y+.55,.35)],.045,'盾')
 appear(shield,6.8,10)
 shield2=shield.copy();shield2.data=shield.data.copy();COL.objects.link(shield2);shield2.animation_data_clear();appear(shield2,16.5,20)
 for o,start in [(shield,7.25),(shield2,17.1)]:
  for dt,dy in [(0,0),(.08,-.18),(.16,.09),(.24,-.08),(.4,0)]:key(o,start+dt,loc=(0,dy,0))
for side in [-1,1]:
 tether=line('侧翼困锁',[ (side*4,3.8,1.1),(side*2.4,5,2.5),(0,4.2,2.5)],.06,'盾');appear(tether,10,12.5)
 # First bypass is a real movement around the screen-right flank, returning into assault two.
 mist=obj('首次散雾绕困','ball',(0,4.2,2.3),(.6,.6,.9),'黑雾');appear(mist,12,16)
 for t,p in [(12,(0,4.2,2.3)),(12.7,(4.8,2.8,2)),(13.3,(4.8,-.8,1.9)),(14,(2.8,-2,1.9)),(15,(0,3.7,2.2))]:key(mist,t,loc=p)
 mist2=obj('双柱_'+str(side),'ball',(0,4.2,2.4),(.35,.35,1.15),'黑雾');mist2.rotation_euler.x=math.pi/2;appear(mist2,20.4,27)
 for t,p in [(20.4,(0,4.2,2.4)),(20.7,(side*4.8,2.7,1.8)),(21.2,(side*4.8,-.8,1.6)),(22.2,(side*2.1,-3.3,1.35)),(23.8,(side*.75,-4.1,1.3)),(24,(side*.75,-4.1,1.3)),(26,(side*4,1.8,2.1)),(27,(side*4,7,2.4))]:key(mist2,t,loc=p)
 # Restrained skill curves indicate intended hit destinations.
 for j,(r,begin) in enumerate(zip(guards,[64,62,60,58,66,66])):
  if (j%2==0)!=(side==1):continue
  p=r['root'].location.copy();attack=line(r['root'].name+'_祝福技能',[(p.x,p.y,1.1),(p.x*.6,3,2.1),(0,4.2,2.6)],.085,'金光');appear(attack,begin,begin+2)
beam=rod('从天而来的祝福',(0,-5,15),(0,-5,4),.36,'白光');appear(beam,24,29)
for i,r in enumerate(girls):
 p=(-1.25+i*1.25,-4.8-(.5 if i==1 else 0),1.1);o=rod('分为三股祝福',(0,-5,5),p,.1,'金光');appear(o,25.5,32)
for j in range(7):
 burst=obj('炮仗花火_'+str(j),'ball',(-2.8+j*.4,2+j*.2,1+j*.2),(.12,.12,.12),'金光');appear(burst,64+j*.12,66+j*.12)
wave=ring('净化光波',(0,0,0),1,'金光');wave.rotation_euler.x=math.pi/2
for t,p,s in [(73,(-1.25,-4,1.4),.1),(74,(0,1,2),2),(75,(0,4.2,2.7),3.5),(77,(0,4.2,2.7),4.5)]:key(wave,t,loc=p,scale=(s,)*3)
appear(wave,73,77,(.1,)*3)
# Peach wand, simple rod proxy, attached only during purification and kept off the face.
wand=rod('桃子星卡棒_代理',(-.32,-.3,.9),(-.32,-.4,1.35),.035,'桃子',girls[0]['root']);appear(wand,69,78)
# Split swords and spear are blocking proxies; no substitute appearance for missing characters.
for side in [-1,1]:
 sword=rod('君子兰_双剑'+str(side),(side*.28,-.3,.8),(side*.4,-.45,1.5),.025,'亮灰',guards[1]['root']);appear(sword,60,65)
COL=col('04_摄影')
camera('02_01',0,4,(2.3,-7.8,1.7),(0,5,2),28,'桃子肩后','守护阵与中央苍冥夜','短建立威胁与后方三人',(2,-7.4,1.65),(0,5,2))
close('02_02',4,6,enemy,85,'守护者看威胁','黑雾凝聚，蓄势','凝视即将爆发的威胁',distance=3.2,push=.2)
camera('02_03',6,7.5,(2.4,-.5,1.25),(0,7.6,2.4),32,'盾后守护者','冲击逼近镜头','撞来的速度与重量',(2.4,-.7,1.2),(0,2.8,2.3))
camera('02_04',7.5,10,(2.8,-.6,1.7),(-1,1.3,1.1),40,'冰麒麟与同伴','盾震，重心压下又顶住','贴近受力侧，冲击后落稳')
camera('02_05',10,12,(6,-1,2),(0,4.2,2.3),35,'玄舞肩后','两翼困锁形成','从出力者读约束关系',(5.4,-.5,2),(0,4.2,2.3))
camera('02_06',12,14,(5.8,-2,2),(0,4.2,2.4),28,'玄舞','黑雾散开越过侧翼','随绕困方向发现缺口',(5.8,-2,2),(4.8,-.8,1.9))
close('02_07',14,16,girls[0],85,'桃子','发现缺口，缩退警觉','先眼神判断再下一轮攻击',distance=3,push=.18)
camera('02_08',16,17.5,(2.4,-.4,1.1),(0,4.3,2.4),35,'盾后守护者','再次压缩黑雾冲撞','第二次更近更急',(2.4,-.6,1.1),(0,2.5,2.3))
camera('02_09',17.5,20,(2.5,-.9,1.65),(0,1.5,1.1),40,'冰麒麟','勉强维持光盾，站姿被压退','身体重心和盾面同时受压')
camera('02_10',20,22,(5,-5,3.4),(0,3.8,2.2),28,'桃子处境','黑雾分为两柱绕过阵线','一次可读左右夹击',(5,-5,3),(0,-2,1.5))
close('02_11',22,24,girls[0],85,'桃子','退无可退，抬眼看天','停在脸上感受危机',distance=2.8,push=.16)
camera('02_12',24,27,(2.8,-7,1.8),(0,-5,10),24,'桃子仰视','天光赶在命中前分成三股','随目光抬头再落向三人',(2.8,-7,2),(0,-5,2))
camera('02_13',27,29,(.3,-3.3,1.3),(-1.25,-4.38,1.03),85,'桃子看手链','星手链爆发光芒','危机变为身体里的力量')
camera('02_14',29,33,(2.8,-.6,1.7),(0,-5,1.25),40,'三人共同体验','升级光环，三人互看','给变化和互认留时间',(2.7,-1,1.65),(0,-5,1.25))
close('02_15',33,37,girls[0],75,'桃子','我感觉全身充满力量。','惊讶后读喜悦',distance=2.9)
close('02_16',37,39,girls[2],85,'严诺一','我也是。','接上同伴眼神',distance=3)
close('02_17',39,42,girls[1],75,'欧阳雪','我们变得更强了。','从惊讶落到确认',distance=2.9)
camera('02_18',42,44,(2,-1.8,1.9),(0,-5,1.4),50,'三人','三肩宠回应','宠物在肩外，主脸留净空')
close('02_19',44,50,mentor,65,'三人看师父','那是精灵世界的精灵们为了感谢你们的守护，送给你们的祝福。','声音带来解释，落在可靠的师父',distance=3.6)
camera('02_20',50,52,(3.2,-1.7,1.6),(0,-5,1.4),50,'森木宇看三人','师父！','喜悦互认，留整句回应')
close('02_21',52,58,enemy,55,'桃子看最后威胁','我绝不要功亏一篑！你们都给我消失！膨胀最后一击','低位压迫，体量增长',distance=4.3)
close('02_22',58,60,guards[3],50,'冰麒麟','金色技能迎击','从顶住到主动回击',distance=3)
close('02_23',60,62,guards[2],50,'冰箭精灵','冰箭技能带金光','接力击中同一目标',distance=3)
close('02_24',62,64,guards[1],50,'君子兰','金色双剑挥向敌人','动作方向接上一镜',distance=3.3)
close('02_25',64,66,guards[0],40,'炮仗花','花火炸裂消耗黑雾','爆发后立即切出',distance=3)
camera('02_26',66,69,(6,-.5,2.1),(0,4.2,2.4),35,'玄舞与幽冥','两翼金光合困','让桃子的决定有前因')
close('02_27',69,74,girls[0],65,'桃子','应该消失的是你。花语净化力之精灵的祝福——','决定近景，星卡棒留在脸外',distance=2.8,push=.15)
camera('02_28',74,78,(2.4,-.5,1.6),(0,4.2,2.7),40,'桃子看结果','黑雾在净化波里化灰','让结果完整落下')
close('02_29',78,82,girls[0],85,'桃子','胜利后的呼吸，望向师父','从战斗转向责任',distance=2.8)
camera('02_30',82,87,(7,-11,1.6),(-1.25,-4.8,1.1),35,'桃子','走向师父，解下手链捧起','跟着承担责任的主动选择',(7,-11,1.6),(3.1,-7,1.1))
close('02_31',87,103,girls[0],75,'桃子','师父。我违反禁令，在人类面前当众变身，还被全网直播。上次您说过，再犯一次，星手链没收，不能再当星卡师。','忐忑地呈上；台词后等答复',distance=3,push=.18)
camera('02_32',103,107,(7,-10,1.55),(4.2,-7.3,1.1),50,'桃子看同伴','欧阳雪与严诺一也取下手链递上','动作先于解释，给桃子反应')
close('02_33',107,112,mentor,75,'三人看师父','你们三个都愿意一起承担责任？','审视后等待',distance=3.2)
close('02_34',112,119,girls[1],75,'欧阳雪','不是一起承担责任——是我们本来就是一起的。','先否定措辞，再肯定关系',distance=3,push=.12)
close('02_35',119,130,girls[2],75,'严诺一','动用梦境卷轴是我们三个人共同决定，造成的后果也该一起弥补。','稳稳接住责任',distance=3)
close('02_36',130,144,mentor,65,'三人等待裁决','你们的星手链不会被没收，你们已经用行动证明，星卡师的使命正是守护精灵世界与人类世界之间的平衡。','从等待到被认可；镜头缓缓安定',distance=3.3,push=.15)
camera('02_37',144,150,(9,-12,2.1),(6.2,-7,1.5),35,'桃子目送','师父转身走向已建立的出口','跟随目送方向',(7,-14,2.1),(-2,-17,1.5))
close('02_38',150,156,mentor,65,'三人目送师父','那首歌还挺好听的，记得下载个文件给我。','先停步，再回头送出轻松一句',distance=4)
camera('02_39',156,159,(7,-11,1.65),(4.4,-7.3,1.35),50,'三人','三人对视，确认听见同一句','让释然长出来')
camera('02_40',159,165,(6.2,-11,1.6),(4.4,-7.3,1.2),50,'三人及各自萌宠','牵手笑，三宠扑进各自主人的怀抱','从对视落到接触，最后停住',(6,-10.6,1.55),(4.4,-7.3,1.15))

# Data provenance, easy review, and packed source images.
for p in (R/'02_资产').rglob('*'):
 if p.suffix.lower() in ['.jpg','.jpeg','.png']:
  im=bpy.data.images.load(str(p),check_existing=True);im.pack();im.filepath='//../02_资产/'+p.relative_to(R/'02_资产').as_posix()
for scene in list(bpy.data.scenes):
 if scene.name not in scene_meta:bpy.data.scenes.remove(scene);continue
 scene['剧本依据']='本集01_剧本/E盘导演最终稿改1，仅30-1与30-2';scene['配音状态']='未生成；台词时长为估读，须带正式音源复核';scene['尺度']='1单位=1米；参考图估算场景；主角1.60m，人形精灵1.55m，萌宠0.20m，森木宇暂1.80m'
 for layer in scene.view_layers:
  for o in layer.objects:
   if o.type=='CAMERA':o.data.passepartout_alpha=1
 scene.frame_set(1)
text=bpy.data.texts.new('从这里开始_审核说明');text.write('第30集 30-1与30-2 v001\n场景下拉切换30-1_精灵世界 / 30-2_操场夜，数字键盘0进入相机。24fps，16:9。\n空间/连续调度/技能/摄影分集合。相机切镜绑定时间轴；意见请新建普通【修改】标记，不修改切镜标记。\n仅E盘改1剧本；原文与逐镜表在本集。缺图：精灵C、炮仗花、冰箭、三主角更华丽升级服装；未用贺岁花/冰鉴代替。\n无正式歌声、对白，台词暂按估读，不宣称声音节奏通过。\n场景估算尺度，人形精灵1.55m，30-1离地.30m，30-2原文站稳落地；萌宠.20m；森木宇暂1.8m。\n动作代理纯色；升级只以金环标记，不当正式服装。\n')
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜']
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL'
OUT.parent.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(R/'00_项目交接/镜头清单.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')
rows=['# 第30集 前两场镜头清单','\n本表为v001摄影假设，台词原文保留；内部审核后以交接状态为准。\n','|镜号|场景|帧段|秒|视角|mm|内容与表演|运动/停留动机|','|---|---|---|---|---|---|---|---|']
for s in shots:rows.append('|'+ '|'.join(str(s[k]) for k in ['镜号','场'])+'|'+str(s['起帧'])+'—'+str(s['止帧'])+'|'+ '|'.join(str(s[k]) for k in ['秒','视角','焦段','内容','运镜动机'])+'|')
(R/'00_项目交接/镜头清单.md').write_text('\n'.join(rows),encoding='utf-8')
print('SAVED',OUT,'shots',len(shots))
