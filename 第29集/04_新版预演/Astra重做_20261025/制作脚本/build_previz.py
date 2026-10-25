import bpy,math,json,sys,random,wave
from mathutils import Vector,Matrix
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from plan import *
ROOT=Path(__file__).resolve().parents[1]; EP=ROOT.parents[1]
ASSET=EP/'02_资产/Astra重做_20261025'; OUT=EP/'06_输出/Astra重做_20261025'
random.seed(29)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.name='第29集_Astra_连续场面'
S.render.engine='BLENDER_EEVEE'; S.render.resolution_x=1280;S.render.resolution_y=720;S.render.resolution_percentage=100
S.render.fps=24;S.frame_start=1;S.frame_end=DURATION*24
S.unit_settings.system='METRIC';S.unit_settings.scale_length=1
S.world=bpy.data.worlds.new('夜色_有层次');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.09,.115,.17,1)
S.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.32
S.view_settings.view_transform='AgX'
S.render.image_settings.file_format='PNG';S.render.film_transparent=False
S.render.image_settings.color_mode='RGB'
S.render.fps_base=1
def collection(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
ENV=collection('01_复用场景_本地Append');ACT=collection('02_连续角色调度');FX=collection('03_因果特效');CAM=collection('04_摄影覆盖');LIVE=collection('05_匿名舞台屏幕');LIGHT=collection('06_实际照明');REF=collection('07_正式参考_已打包')
def link(o,c):
 for x in list(o.users_collection):x.objects.unlink(o)
 c.objects.link(o);return o
def mat(n,c,emit=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.72
 if emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
GRAY=mat('白模_暖灰',(.49,.52,.56));DARK=mat('眼与道具_深灰',(.018,.025,.045));WHITE=mat('识别高光',(.9,.92,.98))
GOLD=mat('净化_金色',(1,.55,.11),3);BLACK=mat('暗灵力_紫黑',(.045,.013,.075));PURPLE=mat('竖瞳_紫光',(.55,.08,1),4)
def empty(n,p=(0,0,0),parent=None,col=ACT):
 o=bpy.data.objects.new(n,None);col.objects.link(o);o.location=p;o.parent=parent;return o
def sphere(n,loc,scale,ma,parent=None,col=ACT):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8);o=bpy.context.object;o.name=n;link(o,col);o.parent=parent;o.location=loc;o.scale=scale
 o.data.materials.append(ma)
 for f in o.data.polygons:f.use_smooth=True
 return o
def box(n,loc,scale,ma=GRAY,parent=None,col=ENV):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;link(o,col);o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(ma);return o
def rod(n,a,b,r,ma,parent=None,col=ACT):
 o=sphere(n,(0,0,0),(r,r,1),ma,parent,col);segment(o,a,b,r);return o
def segment(o,a,b,r=None):
 a,b=Vector(a),Vector(b);o.location=(a+b)*.5;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 if r is not None:o.scale.x=r;o.scale.y=r
 o.scale.z=(b-a).length*.5+.018
def key(o,t,props=('location','rotation_euler','scale')):
 f=round(t*24)+1
 for p in props:o.keyframe_insert(p,frame=f)
def smooth(u):return max(0,min(1,u))**2*(3-2*max(0,min(1,u)))
def lerp(a,b,u):return a+(b-a)*u
def tween(keys,t):
 if t<=keys[0][0]:return keys[0][1]
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if t<=b:
   u=smooth((t-a)/(b-a));return [lerp(i,j,u) for i,j in zip(x,y)] if isinstance(x,(list,tuple)) else lerp(x,y,u)
 return keys[-1][1]
# Reuse the saved source's static architecture; never import its cameras or actions.
inv=json.loads((ROOT/'审核/旧工程只读结构.json').read_text(encoding='utf8'))
names=[o['name'] for o in inv['objects'] if o['type'] in ('MESH','CURVE') and o['parent'] is None and not o['anim'] and any(c.startswith(('01_','04_','06_')) for c in o['collections'])]
source=EP/'04_新版预演/第29集_电影白模预演_最终版.blend'
with bpy.data.libraries.load(str(source),link=False) as (data,to):to.objects=names
for o in to.objects:
 ENV.objects.link(o);o.animation_data_clear();o['复用来源']='2026-10-22保存工程，仅静态环境，Append/link=False'
 if o.data and hasattr(o.data,'materials'):
  o.data.materials.clear();o.data.materials.append(GRAY)
# Clock tower recognition volume from newly available official reference, behind preserved building.
box('钟楼_参考识别补充',(0,20,11.5),(3.4,3.5,7))
bpy.ops.mesh.primitive_cone_add(vertices=4,radius1=3,radius2=0,depth=3,location=(0,20,16.5));link(bpy.context.object,ENV);bpy.context.object.name='钟楼尖顶';bpy.context.object.data.materials.append(GRAY)
clock=sphere('钟面',(0,18.20,13),(.8,.04,.8),WHITE,col=ENV)
rod('钟针_长',(0,18.14,13),(0,18.14,13.55),.035,DARK,col=ENV);rod('钟针_短',(0,18.13,13),(.4,18.13,13),.035,DARK,col=ENV)
# Lamps deliberately respond to the blackout and left/right reveal.
def area(n,loc,target,power,color,size):
 d=bpy.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(n,d);LIGHT.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('夜空柔补',(0,-4,12),(0,0,0),1600,(.63,.76,1),12)
area('北侧轮廓',(0,8,9),(0,0,1),2200,(.65,.75,1),7)
L=area('左体育场投光',(-7,-7,8),(-1.2,-1,0),2000,(1,.85,.71),5)
R=area('右体育场投光',(7,-7,8),(1,-1,0),2000,(1,.83,.73),5)
for l,on in [(L,85),(R,87.5)]:
 for t,e in [(0,1900),(83.8,1900),(84,0),(on,0),(on+.3,2400),(308,2400)]:l.data.energy=e;key(l.data,t,('energy',))
area('街区暖光',(80,-6,9),(80,0,0),3000,(1,.82,.66),12)
area('屏幕投射',(80,7,7),(80,0,1),1900,(.54,.67,1),6)
area('超市顶光',(105,-2,6),(105,0,0),1100,(1,.95,.86),5)
area('天桥照明',(119,-4,8),(119,0,3),1600,(.68,.78,1),6)
area('城市光',(165,-4,18),(165,0,0),5000,(.65,.75,1),18)
# Human proxies use connected target-driven limbs, no finger performance.
PARAM=json.loads((ASSET/'角色参数.json').read_text(encoding='utf8'))
ID={'T':'桃子','X':'欧阳雪','Y':'严诺一','PAO':'炮仗花精灵','J':'君子兰精灵','ICE':'冰箭精灵','QILIN':'冰麒麟','YOU':'幽冥精灵','XUAN':'玄舞精灵','AI':'AI精灵','SIG':'信号精灵','HOT':'热搜精灵'}
POSE={
'stand':[.79,0,0, .28,-.04,.83, -.28,-.04,.83, 0,0,0],
'listen':[.76,7,0, .26,-.08,.88, -.26,-.16,1.0, 0,0,0],
'alarm':[.73,-10,0, .32,-.32,1.2, -.35,-.28,1.15, .12,-.08,-8],
'down':[.26,40,12, .43,-.04,.12, -.35,-.42,.12, .34,.2,-12],
'kneel':[.43,15,-5, .28,-.28,.74, -.32,-.42,.25, .38,.12,-8],
'rise':[.62,17,0, .32,-.3,.92, -.26,-.26,.85, .2,0,0],
'point':[.79,4,0, .30,-.55,1.14, -.28,-.1,.9, -.08,.12,0],
'wipe':[.42,12,0, .16,-.20,1.24, -.34,-.4,.25, .35,.14,-5],
'sing':[.78,2,0, .29,-.28,1.17, -.35,-.24,1.02, .08,-.08,0],
'sword':[.72,13,-4, .34,-.42,1.16, -.30,-.25,1.05, .18,-.15,-5],
'bow':[.75,8,0, .27,-.13,1.32, -.24,-.60,1.20, .12,-.10,0],
'spear':[.72,12,0, .31,-.35,1.10, -.30,-.49,1.12, .18,-.13,-4],
'brace':[.65,23,-7, .36,-.42,1.05, -.34,-.42,1.07, .27,-.18,-8],
'hit':[.53,-17,12, .38,-.15,1.08, -.40,-.10,1.10, .28,-.23,-9],
'phone':[.78,2,0, .19,-.40,1.16, -.19,-.40,1.16, .05,-.05,5],
'raise':[.78,-4,0, .30,-.1,1.70, -.26,-.25,1.17, .05,-.05,-8],
'cry':[.38,32,0, .10,-.34,1.13, -.10,-.34,1.13, .28,.22,12],
'push':[.74,18,0, .26,-.56,1.15, -.26,-.50,1.11, .15,-.12,-5],
}
def pose(n):return POSE[n][:]
def elbow(a,b,bend):
 a,b=Vector(a),Vector(b);v=b-a;mid=(a+b)*.5
 side=Vector(bend);side-=v.normalized()*side.dot(v.normalized())
 if side.length<.001:side=Vector((1,0,0))
 return mid+side.normalized()*math.sqrt(max(.015,.30**2-(min(v.length,.59)/2)**2))
class Human:
 def __init__(self,k,name,color,h=1.6,fl=0):
  self.k=k;self.name=name;self.h=h;self.fl=fl;self.root=empty(name+'_连续根');self.root['身高米']=h;self.root['脚底离地米']=fl
  self.ma=mat(name+'_身份色',color);face=mat(name+'_脸向',tuple(.65*x+.25 for x in color))
  self.hip=sphere(name+'_骨盆',(0,0,0),(.16,.115,.12),self.ma,self.root)
  self.torso=sphere(name+'_胸腹',(0,0,0),(.19,.12,.28),self.ma,self.root)
  self.neck=rod(name+'_颈',(0,0,0),(0,0,1),.065,self.ma,self.root)
  self.head=empty(name+'_头部',parent=self.root)
  sphere(name+'_头',(0,0,0),(.135,.12,.15),self.ma,self.head)
  sphere(name+'_脸向',(0,-.103,0),(.108,.03,.105),face,self.head)
  for side in [-1,1]:
   sphere(name+f'_眼{side}',(side*.044,-.134,.025),(.014,.009,.017),DARK,self.head)
   sphere(name+f'_眼高光{side}',(side*.044-.003,-.142,.029),(.003,.003,.003),WHITE,self.head)
  sphere(name+'_鼻向',(0,-.143,-.009),(.018,.02,.023),self.ma,self.head)
  self.parts={};self.hands={};self.feet={}
  for side in [-1,1]:
   for part,r in [('上臂',.055),('前臂',.047),('大腿',.075),('小腿',.06)]:self.parts[part,side]=rod(name+f'_{part}{side}',(0,0,0),(0,0,1),r,self.ma,self.root)
   self.hands[side]=sphere(name+f'_手块{side}',(0,0,0),(.052,.044,.057),self.ma,self.root)
   self.feet[side]=sphere(name+f'_脚{side}',(0,0,0),(.074,.12,.048),self.ma,self.root)
  self.props=[];self.headpos=Vector((0,0,0));self.wrist={}
 def update(self,t,pos,yaw,p,hy=0,hp=0,animate=True):
  self.root.location=pos;self.root.rotation_euler=(0,0,math.radians(yaw));self.root.scale=(self.h/1.6,)*3
  hipz,lean,roll,rx,ry,rz,lx,ly,lz,rf,lf,headpitch=p
  pelvis=Vector((0,0,hipz));rot=Matrix.Rotation(math.radians(lean),4,'X')@Matrix.Rotation(math.radians(roll),4,'Y')
  def body(v):return pelvis+rot.to_3x3()@Vector(v)
  self.hip.location=pelvis;self.hip.rotation_euler=rot.to_euler()
  self.torso.location=body((0,0,.27));self.torso.rotation_euler=rot.to_euler()
  segment(self.neck,body((0,0,.51)),body((0,0,.57)),.064)
  self.head.location=body((0,0,.66));self.head.rotation_euler=(math.radians(headpitch+hp+lean*.25),0,math.radians(hy))
  for side,wrist,fy in [(1,(rx,ry,rz),rf),(-1,(lx,ly,lz),lf)]:
   shoulder=body((side*.19,0,.46));w=body((wrist[0],wrist[1],wrist[2]-.79))
   # Reach is bounded so the white model never stretches a forearm beyond its chain.
   if (w-shoulder).length>.58:w=shoulder+(w-shoulder).normalized()*.58
   e=elbow(shoulder,w,(side,.25,-.3))
   segment(self.parts['上臂',side],shoulder,e,.055);segment(self.parts['前臂',side],e,w,.047)
   self.hands[side].location=w;self.wrist[side]=w
   h=pelvis+Vector((side*.11,0,-.03));a=Vector((side*(.13+.10*max(0,.79-hipz)),fy,.065))
   v=a-h;k=(h+a)*.5+Vector((0,-math.sqrt(max(.002,.39**2-min(v.length,.77)**2/4)),0))
   segment(self.parts['大腿',side],h,k,.075);segment(self.parts['小腿',side],k,a,.06)
   self.feet[side].location=a+Vector((0,-.035,-.017))
  if animate:
   for o in [self.root,self.hip,self.torso,self.neck,self.head,*self.parts.values(),*self.hands.values(),*self.feet.values()]:key(o,t)
  self.headpos=self.root.matrix_local@self.head.location
  # matrix_local is current even before a depsgraph update for this transform chain.
  self.headpos=Vector(pos)+Matrix.Rotation(math.radians(yaw),3,'Z')@(self.head.location*(self.h/1.6))
  for typ,obj in self.props:
   w=self.wrist[1]
   if typ=='mic':obj.location=w+Vector((0,-.01,.06));obj.rotation_euler=(0,0,0)
   elif typ=='phone':obj.location=(self.wrist[1]+self.wrist[-1])*.5+Vector((0,-.025,.05));obj.rotation_euler=(math.radians(8),0,0)
   elif typ=='radio':obj.location=self.wrist[-1]+Vector((0,0,.06))
   elif typ=='sword':obj.location=w;obj.rotation_euler=(math.radians(-35 if t>248 else 10),0,math.radians(-14))
   elif typ=='bow':obj.location=self.wrist[-1];obj.rotation_euler=(0,0,0)
   elif typ=='spear':obj.location=(self.wrist[1]+self.wrist[-1])*.5;obj.rotation_euler=(math.radians(78),0,0)
   if animate:key(obj,t)
hum={k:Human(k,n,PARAM[n]['color'],PARAM[n]['h'],PARAM[n]['float']) for k,n in ID.items()}
for i in range(1,9):hum[f'R{i}']=Human(f'R{i}',f'路人{i:02}',(.45+i*.025,.40+i*.018,.34+i*.012),1.68)
hum['SHOP']=Human('SHOP','超市路人',(.53,.47,.35),1.68)
hum['BRIDGE']=Human('BRIDGE','天桥路人',(.42,.49,.51),1.68)
def prop(h,typ):
 r=empty(h.name+'_'+typ,parent=h.root);h.props.append((typ,r))
 if typ=='mic':rod('话筒柄',(0,0,-.07),(0,0,.09),.023,DARK,r);sphere('话筒头',(0,0,.12),(.038,.038,.05),DARK,r)
 elif typ=='phone':box('手机机身',(0,0,0),(.16,.035,.27),DARK,r,ACT);box('手机屏',(0,-.021,0),(.14,.006,.235),mat('手机待监看',(.15,.26,.5),.6),r,ACT)
 elif typ=='radio':
  box('录音机',(0,0,0),(.30,.12,.19),DARK,r,ACT)
  for x in [-.075,.075]:sphere('喇叭',(x,-.065,0),(.05,.01,.05),GRAY,r)
  rod('可伸缩天线',(.1,0,.08),(.1,0,.63),.008,WHITE,r)
 elif typ=='sword':
  rod('剑柄',(0,0,-.09),(0,0,.08),.025,DARK,r);box('剑护手',(0,0,.08),(.20,.04,.025),WHITE,r,ACT)
  box('长剑刃',(0,0,.48),(.055,.023,.78),WHITE,r,ACT)
 elif typ=='bow':
  pts=[(.10*math.sin(i*math.pi/10),0,-.4+i*.08) for i in range(11)]
  for a,b in zip(pts,pts[1:]):rod('冰弓弧',a,b,.016,WHITE,r)
  rod('弓弦',(0,0,-.4),(0,0,.4),.004,DARK,r);rod('箭',(0,.16,0),(0,-.65,0),.008,WHITE,r)
 elif typ=='spear':
  rod('中式枪杆',(0,0,-.9),(0,0,.95),.018,DARK,r)
  bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.055,radius2=0,depth=.28);o=link(bpy.context.object,ACT);o.parent=r;o.location=(0,0,1.09);o.name='中式枪头';o.data.materials.append(WHITE)
  for i in range(8):rod('黑缨',(0,0,.92),(.06*math.cos(i),.06*math.sin(i),.65),.014,DARK,r)
 return r
for k in ['T','X','Y']:prop(hum[k],'mic')
prop(hum['AI'],'phone');prop(hum['HOT'],'phone');prop(hum['SIG'],'radio');prop(hum['J'],'sword');prop(hum['ICE'],'bow');prop(hum['YOU'],'spear')
# Per-character master tracks; all cameras cover these same continuous actions.
TRACK={}
def track(k,items):TRACK[k]=items
def state_at(k,t):
 arr=TRACK[k]
 if t<=arr[0][0]:a=b=arr[0];u=0
 elif t>=arr[-1][0]:a=b=arr[-1];u=0
 else:
  for a,b in zip(arr,arr[1:]):
   if a[0]<=t<=b[0]:u=smooth((t-a[0])/(b[0]-a[0]));break
 p=[lerp(x,y,u) for x,y in zip(pose(a[3]),pose(b[3]))]
 pos=[lerp(x,y,u) for x,y in zip(a[1],b[1])];yaw=lerp(a[2],b[2],u)
 return pos,yaw,p
track('T',[(0,(0,-.6,0),180,'stand'),(3.9,(0,-.6,0),180,'alarm'),(5.4,(0,-.6,0),180,'alarm'),(6.2,(.4,-2.4,0),150,'down'),(7,(.4,-2.5,0),140,'down'),(12,(.4,-2.5,0),140,'kneel'),(22,(.4,-2.5,0),-118,'kneel'),(26,(.4,-2.5,0),-118,'rise'),(28.4,(.4,-2.5,0),175,'alarm'),(29.3,(1,-3.6,0),145,'kneel'),(31,(.7,-3,0),-105,'kneel'),(45,(.7,-3,0),-105,'rise'),(49,(.7,-3,0),-110,'listen'),(52,(.7,-3,0),-40,'listen'),(54,(.5,-2.6,0),-25,'stand'),(59,(.5,-2.6,0),0,'point'),(63,(.3,-2,0),25,'listen'),(70,(.3,-2,0),0,'point'),(77,(.3,-2,0),180,'point'),(81,(.3,-2.7,0),180,'brace'),(84,(.3,-2.7,0),180,'brace'),(85,(1,-1.4,0),0,'sing'),(90,(1,-1.4,0),-30,'sing'),(94,(1,-1.4,0),0,'sing')])
track('X',[(0,(-1.7,.3,0),170,'stand'),(5.4,(-1.7,.3,0),170,'alarm'),(6.3,(-2.3,-1.3,0),80,'down'),(11,(-2.3,-1.3,0),70,'kneel'),(15,(-1,-1.5,0),35,'kneel'),(27,(-1,-1.5,0),40,'rise'),(28.4,(-1,-1.5,0),170,'alarm'),(29.3,(-.7,-2.8,0),80,'brace'),(31,(-.65,-2,0),45,'kneel'),(40,(-.65,-2,0),45,'rise'),(46,(-.65,-2,0),45,'listen'),(54,(-.65,-2,0),45,'stand'),(60,(-1.2,-1,0),80,'listen'),(69,(-1.2,-1,0),80,'stand'),(71,(-1.2,-1,0),170,'point'),(81,(-1.5,-1.4,0),170,'brace'),(84,(-1.5,-1.4,0),170,'brace'),(85,(-1.4,-.7,0),0,'sing'),(94,(-1.4,-.7,0),0,'sing')])
track('Y',[(0,(1.8,.2,0),190,'stand'),(5.3,(1.8,.2,0),190,'alarm'),(6.4,(2.5,-2.7,0),-30,'down'),(7.6,(2.5,-2.7,0),-30,'wipe'),(10,(2.5,-2.7,0),-55,'kneel'),(16,(2,-1.6,0),180,'rise'),(22,(2,-1.6,0),180,'stand'),(28.4,(2,-1.6,0),180,'alarm'),(29.2,(2.8,-2.6,0),155,'kneel'),(32,(2.6,-2.4,0),180,'rise'),(45,(2.6,-2.4,0),180,'stand'),(54,(2.6,-2.4,0),-60,'listen'),(60,(1.8,-1.4,0),-65,'listen'),(69,(1.8,-1.4,0),-65,'stand'),(74,(1.8,-1.4,0),180,'point'),(81,(1.8,-1.8,0),180,'brace'),(84,(1.8,-1.8,0),180,'brace'),(85,(-.1,.1,0),0,'sing'),(94,(-.1,.1,0),0,'sing')])
# Guardians begin in staggered positions, get displaced differently, then form a shallow diagonal.
GSTART={'PAO':(-3.6,1.1),'J':(-1.8,2.2),'ICE':(.2,2.8),'QILIN':(1.8,2.1),'YOU':(3.2,1.2),'XUAN':(4,.1)}
GEND={'PAO':(-3.0,3.2),'J':(-1.8,4.2),'ICE':(-.5,3.7),'QILIN':(.9,4.4),'YOU':(2.1,3.8),'XUAN':(3.2,3)}
for i,k in enumerate(GSTART):
 x,y=GSTART[k];ex,ey=GEND[k];attack={'J':'sword','ICE':'bow','YOU':'spear'}.get(k,'brace')
 track(k,[(0,(x,y,.3),180,'stand'),(5.4+i*.04,(x,y,.3),180,'alarm'),(6.2+i*.05,(x+(i-2.5)*.16,y-1.2,.06),160+i*7,'down'),(9+i*.3,(x,y-.9,.15),180,'kneel'),(18,(x,y-.6,.3),180,'stand'),(28.4,(x,y-.6,.3),180,'alarm'),(29.1,(x+(i%2-.5)*1.3,y-1.3,.3),180,'brace'),(34,(x,y-.6,.3),180,'stand'),(70,(x,y-.6,.3),180,'stand'),(78+i*.2,(ex,ey,.3),180,attack),(82.2,(ex,ey,.3),180,attack),(83,(ex,ey,.3),180,'brace'),(90,(ex,ey,.3),180,'stand'),(240,(ex,ey,.3),180,'stand'),(248.2+i*.07,(ex,ey-.15,.3),180,attack),(250,(ex,ey-.5,.3),180,'hit'),(251,(ex,ey-.5,.3),180,attack),(268,(ex,ey-.5,.3),180,attack),(270+i*.45,(ex,ey-.85,.3),180,'hit'),(271+i*.45,(ex+(i%2-.5)*.2,ey-1,.3),180,attack),(275,(ex,ey-1.25,.3),180,'brace'),(279,(ex,ey-1.4,.3),180,'brace'),(308,(ex,ey-1.4,.3),180,'brace')])
for k,start,end in [('AI',(-3,-2),(-2.7,-4.5)),('SIG',(3.8,-1),(3.8,-2.4)),('HOT',(3,-3),(2.9,-4.4))]:
 x,y=start;ex,ey=end
 track(k,[(0,(x,y,.3),180,'stand'),(5.5,(x,y,.3),180,'alarm'),(6.4,(x,y-1,.04),165,'down'),(12,(x,y-1,.3),180,'kneel'),(24,(x,y-1,.3),180,'stand'),(29,(x+(.6 if x>0 else -.6),y-1.3,.3),180,'brace'),(37,(x,y-1,.3),180,'stand'),(54,(x,y-1,.3),0,'listen'),(94,(ex,ey,.3),180,'phone' if k!='SIG' else 'listen'),(115,(ex,ey,.3),180,'phone' if k!='SIG' else 'listen'),(121,(ex,ey,.3),180,'phone' if k!='SIG' else 'listen'),(130,(ex,ey,.3),-25 if k=='SIG' else 180,'point' if k=='SIG' else 'phone'),(139,(ex,ey,.3),180,'raise' if k=='SIG' else 'phone'),(145,(ex,ey,.3),180,'raise' if k=='SIG' else 'phone'),(213,(ex,ey,.3),180,'raise' if k=='SIG' else 'phone'),(308,(ex,ey,.3),180,'raise' if k=='SIG' else 'phone')])
for i in range(1,9):
 x,y=[(78,-1.7),(78,-.8),(75.8,-2),(84,1),(76.5,2.4),(81,3.2),(83,-3),(77,-4)][i-1]
 yaw=[180,0,240,65,165,20,190,20][i-1]
 track(f'R{i}',[(0,(x,y,0),yaw,'push' if i<=4 else 'alarm'),(167,(x,y,0),yaw,'push' if i<=4 else 'alarm'),(169,(x+(.25 if i%2 else -.1),y+(.35 if i%2 else -.15),0),yaw,'push'),(172,(x,y,0),yaw,'alarm'),(174+i*.3,(x,y,0),yaw,'push' if i==2 else 'alarm'),(177+i*.5,(x,y,0),yaw,'listen'),(181+i*.3,(x,y,0),180,'stand'),(190,(x,y,0),180,'stand'),(192,(x,y,0),160 if i==1 else 180,'kneel' if i==1 else 'listen'),(194,(x,y,0),160 if i==1 else 180,'cry' if i==1 else 'stand'),(308,(x,y,0),160 if i==1 else 180,'cry' if i==1 else 'stand')])
track('SHOP',[(0,(105,0,0),0,'raise'),(197,(105,0,0),0,'raise'),(198.5,(105,0,0),0,'raise'),(201,(105,0,0),-25,'listen'),(308,(105,0,0),-25,'listen')])
track('BRIDGE',[(0,(119,0,3),0,'raise'),(202,(119,0,3),0,'raise'),(205,(119,0,3),-15,'stand'),(308,(119,0,3),-15,'stand')])
def dance(k,t):
 i=['T','X','Y'].index(k);base=[(.6,-1.5),(-1.5,-.3),(1.7,.1)][i]
 # A four-count phrase: plant, transfer, step, settle; alternate diagonal formations every eight counts.
 phase=(t-94)%4;block=int((t-94)//4);direction=1 if block%2==0 else -1
 step=tween([(0,0),(.65,0),(1,.42),(1.65,.42),(2,.05),(2.65,.05),(3,-.35),(3.65,-.35),(4,0)],phase)*direction
 x=base[0]+step;y=base[1]+tween([(0,0),(1,.1),(2,-.2),(3,.1),(4,0)],phase)*(1 if i==0 else -1)
 p=pose('sing');p[0]+=tween([(0,0),(.6,-.04),(1,0),(1.6,-.04),(2,0),(3,-.02),(4,0)],phase)
 p[6:9]=[(-.30-.12*direction),-.22,1.02+tween([(0,0),(1,.17),(2,.1),(3,-.08),(4,0)],phase)]
 p[9]=.10+step*.25;p[10]=-.10-step*.25;yaw=direction*9
 # Verbal hand-offs each make space; the other two retain the performance line.
 spans={'T':(100,115),'X':(122,145),'Y':(150,159)}
 a,b=spans[k]
 if a-1<t<b+1:
  u=min(smooth(t-(a-1)),smooth((b+1)-t));y+=.45*u;yaw+=(-38 if k!='Y' else 38)*u
 if t>=247:
  glance=tween([(247,0),(248,100),(249.5,100),(251,15),(254,10),(255,0),(262,15),(265,0),(277,0),(280,0)],t)
  yaw+=glance;p[1]+=tween([(247,0),(255,10),(257,2),(277,12),(280,3),(308,3)],t)
  if t>=277:p[6:9]=[-.27,-.13,.95];p[0]-=.025
 return [x,y,0],yaw,p
HEADS={};ROOTPOS={}
def update_humans(t,animate=True):
 for k,h in hum.items():
  pos,yaw,p=state_at(k,t)
  if k in ['T','X','Y'] and t>=94:pos,yaw,p=dance(k,t)
  if k=='AI' and t>=115:
   pos[0]+=tween([(115,0),(119,1),(125,.7),(155,-.2),(167,1),(210,.4),(213,1),(220,0),(270,.7),(308,0)],t)
  hy=0;hp=0
  if k=='T' and 52<t<60:hy=tween([(52,-25),(54,0),(58,10),(60,0)],t)
  if k=='SIG' and 135<t<137.1:
   u=(t-135)/2.1;pos[2]+=.9*math.sin(math.pi*u)
  h.update(t,pos,yaw,p,hy,hp,animate)
  if k=='SIG' and 135<t<137.1:
   h.root.rotation_euler.x=-(t-135)/2.1*math.tau
   if animate:key(h.root,t)
  HEADS[k]=h.headpos;ROOTPOS[k]=Vector(pos)
# Pet assets are appended from latest saved file, with old animation removed and locally reset.
petnames=[o['name'] for o in inv['objects'] if o['name'].startswith(('粉桃_','冰果_','紫珞_'))]
with bpy.data.libraries.load(str(source),link=False) as (data,to):to.objects=petnames
for o in to.objects:
 ACT.objects.link(o);o.animation_data_clear();o.rotation_euler=(0,0,0)
PETS={k:bpy.data.objects[n+'_整体移动'] for k,n in [('PET_T','粉桃'),('PET_X','冰果'),('PET_Y','紫珞')]}
for r in PETS.values():r.scale=(1,1,1)
petbase={o.name:tuple(o.scale) for o in to.objects}
def pets_update(t,animate=True):
 for i,(k,n,owner) in enumerate([('PET_T','粉桃','T'),('PET_X','冰果','X'),('PET_Y','紫珞','Y')]):
  r=PETS[k];head=HEADS[owner];p=head+Vector((.27,0,-.18));yaw=hum[owner].root.rotation_euler.z
  if t>=282:
   center=Vector((.4,-3.8,1.28));ang=[math.pi/2,7*math.pi/6,-math.pi/6][i]
   far=center+Vector((math.cos(ang)*.43,math.sin(ang)*.43,0))
   u=smooth((t-282-i*.35)/2.6);p=p.lerp(far,u)
   if 285<t<288:p+=Vector((math.sin((t-285)*4+i)*.05,math.cos((t-285)*4+i)*.05,.025*math.sin(t*6+i)))
   v=center-p;yaw=math.atan2(v.x,-v.y)
   radius=tween([(288,.43),(290,.43),(293,.105),(294,.09),(308,.09)],t)
   if t>=288:p=center+Vector((math.cos(ang)*radius,math.sin(ang)*radius,0));v=center-p;yaw=math.atan2(v.x,-v.y)
  r.location=p;r.rotation_euler=(0,0,yaw)
  HEADS[k]=p+Vector((0,0,.13))
  if animate:key(r,t)
  for side in [-1,1]:
   e=bpy.data.objects[n+f'_眼{side}'];base=petbase[e.name];e.scale=(base[0],base[1],base[2]*(1-.92*smooth((t-294-i*.15)/.6)))
   ear=bpy.data.objects[n+f'_耳{side}'];ear.rotation_euler.y=math.radians(8*math.sin((t-294)*4+i+side)) if t>294 else 0
   paw=bpy.data.objects[n+f'_前爪{side}'];paw.rotation_euler.x=math.radians(-55*(.5+.5*math.sin(t*8+i))) if 282<t<288 else 0
   if animate:key(e,t,('scale',));key(ear,t,('rotation_euler',));key(paw,t,('rotation_euler',))
  tail=bpy.data.objects[n+'_尾'];tail.rotation_euler.z=math.radians(12*math.sin((t-294)*3+i)) if t>294 else 0
  if animate:key(tail,t,('rotation_euler',))
# Darkness mass, fast attacks, hit echoes, screen purification, and city propagation.
cloud=empty('苍冥夜_本轮黑雾根',(0,10,5),col=FX)
for i in range(18):
 a=i*2.4;rad=.45+(i%4)*.2;sphere('苍冥夜_雾体', (math.cos(a)*rad,math.sin(a)*rad*.6,(i%5-2)*.37),(.8,.7,.7),BLACK,cloud,FX)
for x in [-.43,.43]:
 sphere('苍冥夜_眼光',(x,-1.1,.2),(.28,.08,.2),PURPLE,cloud,FX)
 sphere('苍冥夜_竖瞳',(x,-1.19,.2),(.045,.022,.17),DARK,cloud,FX)
flow=[]
for i in range(14):flow.append(sphere('聚拢黑雾_'+str(i),(0,0,0),(.2,.2,.8),BLACK,col=FX))
bolts=[sphere('袭击黑球_'+str(i),(0,0,-20),(.2,.2,.2),BLACK,col=FX) for i in range(10)]
beams=[rod('合击能量_'+k,(0,0,0),(0,0,1),.045,mat(k+'_法力',PARAM[ID[k]]['color'],2),col=FX) for k in GSTART]
hitglow=sphere('合击闪光',(0,10,5),(.001,)*3,GOLD,col=FX)
shield=[rod('守护压力_'+str(i),(0,0,0),(0,0,1),.04,GOLD,col=FX) for i in range(6)]
stars=[sphere('三色星点_'+str(i),(0,0,-30),(.018,)*3,mat('星色'+str(i),[(1,.2,.48),(.22,.65,1),(.65,.3,1)][i%3],4),col=FX) for i in range(36)]
streetfog=[sphere('路人负能量_'+str(i),(78+(i%3)*.2,-1.6,1),(.2,.15,.3),BLACK,col=FX) for i in range(12)]
streetgold=[sphere('主观剥雾金光_'+str(i),(0,0,-20),(.02,)*3,GOLD,col=FX) for i in range(20)]
citylines=[];citynodes=[]
for i in range(24):
 p=Vector((156+(i%6)*3.5,-8+(i//6)*5,1.5+(i%6)*.5));citynodes.append(sphere('主观城市光点_'+str(i),p,(.09,)*3,GOLD,col=FX))
 if i%6:citylines.append(rod('主观城市横线',p-Vector((3.5,0,.5)),p,.035,GOLD,col=FX))
 if i>=6:citylines.append(rod('主观城市纵线',p-Vector((0,5,0)),p,.035,GOLD,col=FX))
def fx_update(t,animate=True):
 cpos=Vector(tween([(0,(0,10,5)),(240,(0,10,5)),(242,(0,18,10)),(247,(0,18,10)),(249.6,(0,5.6,2.1)),(269,(0,5.6,2.1)),(280,(0,4.6,2)),(308,(0,4.6,2))],t))
 cscale=tween([(0,.08),(2.2,.65),(3,.45),(3.7,1.15),(5.3,1.1),(6,1),(26,1),(27.8,1.4),(81.9,1.4),(82.6,.03),(84,.001),(219,.001),(239,.4),(242,1.05),(247,1.05),(250,.95),(269,.72),(308,.66)],t)
 cloud.location=cpos;cloud.scale=(cscale,)*3;cloud.rotation_euler.z=.06*math.sin(t*.7)
 HEADS['C']=cpos+Vector((0,0,.1))
 for i,o in enumerate(flow):
  ang=i*math.tau/len(flow);u=smooth(t/2.9);dist=13*(1-u)+.3;o.location=(dist*math.cos(ang),10+dist*math.sin(ang),5+(1-u)*math.sin(i)*3);o.scale=(.18,.18,.8) if t<3 else (.001,)*3
 for i,o in enumerate(bolts):
  launch=4.85+i*.02;end=5.65+i*.025;target=Vector(((-3+i*.7),-1.5-(i%3)*.6,.7))
  if launch<=t<=end:u=(t-launch)/(end-launch);o.location=Vector((0,9,5)).lerp(target,u);o.scale=(.23,)*3
  elif 28.35<=t<=29.05 and i==0:o.location=Vector((0,10,5)).lerp(Vector((.3,-2.5,.3)),(t-28.35)/.7);o.scale=(.45,)*3
  else:o.scale=(.001,)*3
 for i,(k,o) in enumerate(zip(GSTART,beams)):
  u=max(0,min(1,(t-81-i*.05)/.65));a=HEADS[k]+Vector((0,-.1,-.35));b=a.lerp(Vector((0,10,5)),u);segment(o,a,b,.05)
  if not 81+i*.05<=t<=82.5:o.scale=(.001,)*3
 pulse=max(0,1-abs(t-82.55)/.3)*2.7;hitglow.scale=(max(.001,pulse),)*3
 for i,(k,o) in enumerate(zip(GSTART,shield)):
  a=HEADS[k]+Vector((0,.3,-.25));b=a+Vector((0,.45,.15));segment(o,a,b,.04)
  if t<249:o.scale=(.001,)*3
 for i,o in enumerate(stars):
  u=max(0,t-297-i*.09);o.location=(.4+math.sin(i*2.4+u*.35)*(.1+u*.025),-3.8+math.cos(i*2.4)*(.1+u*.02),1.45+u*.38)
  o.scale=(.018 if u>0 else .001,)*3
 for i,o in enumerate(streetfog):
  o.location=(78+math.cos(i*2.4+t)*.3,-1.7+math.sin(i*2.4+t)*.2,1+(i%4)*.25)
  o.scale=(.17,.14,.28) if t<16 or 186<=t<189 else (.001,)*3
 for i,o in enumerate(streetgold):
  u=max(0,min(1,(t-186)/3));o.location=(78+math.cos(i*2.4)*(.2+u*.4),-1.7+math.sin(i*2.4)*(.2+u*.4),.6+(i%5)*.25+u*.3);o.scale=(.025,)*3 if 186<=t<190 else (.001,)*3
 for i,o in enumerate(citynodes):o.scale=(.10 if t>236+i*.055 else .001,)*3
 for i,o in enumerate(citylines):o.hide_render=t<237.2+i*.06;o.hide_viewport=o.hide_render
 if animate:
  for o in [cloud,*flow,*bolts,*beams,hitglow,*shield,*stars,*streetfog,*streetgold,*citynodes]:key(o,t)
  for o in citylines:key(o,t,('hide_render','hide_viewport'))
# Anonymous broadcast is geometrically separate from the real-world action.
font=bpy.data.fonts.load(str(ASSET/'字体/msyh.ttc'))
def text_obj(n,body,pos,size,parent=None,ma=WHITE):
 d=bpy.data.curves.new(n,'FONT');d.body=body;d.font=font;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=0
 o=bpy.data.objects.new(n,d);LIVE.objects.link(o);o.parent=parent;o.location=pos;o.rotation_euler=(math.pi/2,0,0);d.materials.append(ma);return o
screens=[]
def screen(n,pos,w,h):
 r=empty(n,pos,col=LIVE);bg=mat(n+'_背景',(.035,.025,.12),.45)
 box(n+'_机框',(0,.04,0),(w+.12,.12,h+.12),DARK,r,LIVE);box(n+'_虚拟背景',(0,0,0),(w,.025,h),bg,r,LIVE)
 text_obj(n+'_AI声明','作者声明：本视频由AI生成',(0,-.048,-h*.4),h*.052,r)
 for i in range(3):
  x=(i-1)*w*.24;c=[(1,.28,.55),(.3,.65,1),(.62,.36,1)][i];m=mat(n+'_虚拟角色'+str(i),c,1)
  # Faceless stylized performers: no actual facial or school identifiers.
  head=sphere(n+'_匿名头像',(x,-.06,h*.16),(h*.065,.035,h*.07),m,r,LIVE)
  body=sphere(n+'_舞台服体',(x,-.05,-h*.02),(h*.09,.035,h*.13),m,r,LIVE)
  for side in [-1,1]:rod(n+'_虚拟舞姿',(x+side*h*.06,-.06,h*.02),(x+side*h*.15,-.06,h*.10),h*.018,m,r,LIVE)
 for i in range(16):sphere(n+'_AI花瓣',(math.cos(i*2.4)*w*.43,-.08,math.sin(i*2.4)*h*.34),(.035,.015,.055),GOLD,r,LIVE)
 screens.append(r);return r
screen('公众幕墙',(80,7.9,6),10,5.625)
screen('手机插入',(140,0,2),1.2,2.05)
screen('AI监看插入',(145,0,2),2.6,1.5)
rank=empty('热搜页面',(150,0,2),col=LIVE);box('热搜界面',(0,0,0),(2.5,.05,1.5),mat('页面底',(.8,.82,.9),.3),rank,LIVE)
text_obj('榜首','热搜榜单\n1  星岚唱跳社团',(0,-.05,.12),.19,rank,DARK)
text_obj('主动入口说明','正在搜索这件事',(0,-.05,-.4),.12,rank,DARK)
# Minimal practical street props with readable causal contact.
bike=empty('新调度_单车',(75.2,-2.3,0),col=ENV)
for x in [-.55,.55]:
 bpy.ops.mesh.primitive_torus_add(major_radius=.32,minor_radius=.025,major_segments=24,minor_segments=6);o=link(bpy.context.object,ENV);o.parent=bike;o.location=(x,0,.34);o.rotation_euler=(math.pi/2,0,0);o.name='单车轮';o.data.materials.append(DARK)
for a,b in [((-.55,0,.34),(0,0,.7)),((0,0,.7),(.55,0,.34)),((-.55,0,.34),(.15,0,.34)),((.15,0,.34),(0,0,.7))]:rod('单车架',a,b,.025,GRAY,bike,ENV)
binroot=empty('新调度_垃圾桶',(83.4,.7,0),col=ENV);box('垃圾桶',(0,0,.42),(.5,.5,.84),GRAY,binroot,ENV)
product=box('举起的商品',(0,0,0),(.22,.16,.25),GRAY,hum['SHOP'].hands[1],ACT)
for t,rx in [(0,0),(170.6,0),(171.2,85),(308,85)]:bike.rotation_euler.x=math.radians(rx);key(bike,t)
for t,rx in [(0,0),(172,0),(172.6,-90),(308,-90)]:binroot.rotation_euler.x=math.radians(rx);key(binroot,t)
# Bake the master scene at quarter-second intervals, plus attack/contact precision samples.
sample_times=set(i/4 for i in range(DURATION*4+1))
for a,b in [(4.5,7),(27.8,31),(81,84),(248,251),(290,297)]:sample_times.update(i/24 for i in range(round(a*24),round(b*24)+1,2))
for arr in TRACK.values():sample_times.update(p[0] for p in arr)
for idx,t in enumerate(sorted(sample_times)):
 update_humans(t);pets_update(t);fx_update(t)
 if idx%200==0:print('BAKE',idx,'/',len(sample_times),flush=True)
print('MASTER BAKED',len(sample_times),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra调度_v01.blend'))
def target(name):
 if name in HEADS:return HEADS[name].copy()
 if name=='GROUP':return (HEADS['T']+HEADS['X']+HEADS['Y'])/3-Vector((0,0,.35))
 if name=='PAIR':return (HEADS['T']+HEADS['X'])/2-Vector((0,0,.15))
 if name=='DIGITAL':return (HEADS['AI']+HEADS['SIG']+HEADS['HOT'])/3
 if name=='DEFENCE':return (HEADS['J']+HEADS['YOU'])/2-Vector((0,0,.25))
 if name=='STAGE':return Vector((.2,-.7,.95))
 if name=='LEFT':return Vector((-.7,-.3,1))
 if name=='PETS':return Vector((.4,-3.8,1.43))
 if name=='STARS':return Vector((.4,-3.8,1.6))
 return Vector({'BLACK':(300,0,-40),'PHONE':(140,0,2),'SCREEN':(80,7.9,6),'CITY':(165,0,2),'RANK':(150,0,2)}[name])
shots=[]
for i,(a,b,subject,off,lens,offend,intent) in enumerate(SHOTS,1):
 d=bpy.data.cameras.new(f'CAM_{i:03d}');o=bpy.data.objects.new(f'CAM_{i:03d}_{intent[:18]}',d);CAM.objects.link(o)
 d.lens=lens;d.sensor_width=36;d.clip_start=.03;d.clip_end=350;d.passepartout_alpha=1
 d.dof.use_dof=subject not in ['BLACK','SCREEN','PHONE','CITY'];d.dof.aperture_fstop=5.6 if subject in ['GROUP','PAIR','STAGE','DEFENCE','DIGITAL','PETS','LEFT'] else 3.2
 focus=empty(f'FOCUS_{i:03d}',col=CAM);d.dof.focus_object=focus
 o['视角']=subject;o['运动停留动机']=intent
 for f in sorted(set([round(a*24)+1,round(b*24)]+list(range(round(a*24)+1,round(b*24)+1,6)))):
  t=(f-1)/24;u=smooth((t-a)/(b-a));update_humans(t,False);pets_update(t,False);fx_update(t,False)
  tar=target(subject)
  if subject=='STARS':tar.z+=u*2.8
  ofs=Vector(off).lerp(Vector(offend),u);o.location=tar+ofs;o.rotation_euler=(tar-o.location).to_track_quat('-Z','Y').to_euler();focus.location=tar
  key(o,t,('location','rotation_euler'));key(focus,t,('location',))
 marker=S.timeline_markers.new(f'{i:03d} {intent[:18]}',frame=round(a*24)+1);marker.camera=o
 shots.append({'镜号':f'{i:03d}','开始秒':a,'结束秒':b,'起帧':round(a*24)+1,'止帧':round(b*24),'相机':o.name,'焦段':lens,'光圈':d.dof.aperture_fstop,'主体':subject,'视角与动机':intent})
S.camera=bpy.data.objects[shots[0]['相机']]
# Temporary dialogue is preserved verbatim and timed independently from camera cuts.
tasks=json.loads((ASSET/'声音/对白任务.json').read_text(encoding='utf8'));byid={x['id']:x for x in tasks};dialog=[]
ed=S.sequence_editor_create()
for start,id in DIALOG:
 task=byid[id];p=ASSET/'声音'/task['file']
 with wave.open(str(p)) as w:duration=w.getnframes()/w.getframerate()
 st=ed.strips.new_sound(f'D{id}_{task["speaker"]}',str(p),channel=1,frame_start=round(start*24)+1);st.volume=1
 dialog.append({'id':id,'开始秒':start,'结束秒':round(start+duration,3),'说话人':task['speaker'],'原文':task['text'],'文件':task['file']})
music=ed.strips.new_sound('临时120BPM_无正式歌词',str(ASSET/'声音/临时120BPM节拍_无歌词.wav'),channel=2,frame_start=round(90*24)+1);music.volume=.15
music.frame_final_end=S.frame_end
for j,t in enumerate([5.6,28.9,82.5,249.6,270,273.2]):
 s=ed.strips.new_sound('临时冲击'+str(j),str(ASSET/'声音/临时冲击.wav'),channel=3,frame_start=round(t*24)+1);s.volume=.38
# Pack only this round's actual local copies; source paths are provenance, not dependencies.
for m in json.loads((ASSET/'迁移核验.json').read_text(encoding='utf8')):
 im=bpy.data.images.load(str(ASSET/m['local']),check_existing=True);im.pack()
 im['本地核验SHA256']=m['sha256'];im['正式身份状态']='候选待确认' if ('冰鉴' in m['local'] or '冰箭卡牌' in m['local'] or '贺岁花' in m['local']) else '已核图'
for sound in bpy.data.sounds:
 try:sound.pack()
 except:pass
font.pack()
for act in bpy.data.actions:
 for slot in act.slots:
  for layer in act.layers:
   for strip in layer.strips:
    bag=strip.channelbag(slot)
    if bag:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='LINEAR'
S.render.use_sequencer=False
S['本轮授权']='整集重新设计、自主自审，保留旧工程与手改'
S['剧本依据']='第29集_用户原始剧本.md；24条原文对白；公开入口、主动搜索、匿名化、AI声明保留'
S['审核标记使用']='在任意帧新增普通【修改】标记，不更改相机切镜标记'
S['状态']='v01连续调度与摄影覆盖，待实际图像与回放审核；不是验收结论'
S.frame_set(1)
for screen_area in bpy.context.screen.areas if bpy.context.screen else []:
 if screen_area.type=='VIEW_3D':screen_area.spaces.active.region_3d.view_perspective='CAMERA'
text=bpy.data.texts.new('本轮说明_先读');text.write((ROOT/'本轮拍法与不可改事实.md').read_text(encoding='utf8'))
(ROOT/'镜头表_v01.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
(ROOT/'对白时间表.json').write_text(json.dumps(dialog,ensure_ascii=False,indent=2),encoding='utf8')
(ROOT/'分段计划.json').write_text(json.dumps([{'编号':f'P{i:02}','开始秒':a,'结束秒':b,'主题':n} for i,(a,b,n) in enumerate(SEGMENTS,1)],ensure_ascii=False,indent=2),encoding='utf8')
(ROOT/'审核/复用对象.json').write_text(json.dumps([o.name if hasattr(o,'name') else o for o in names],ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v01.blend'))
bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v01.blend'))
print('SAVED V01',len(shots),'shots',DURATION,'seconds',flush=True)
