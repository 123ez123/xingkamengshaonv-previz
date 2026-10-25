import bpy,sys,json,math,ast
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(Path(__file__).parent));from plan import *
s=bpy.context.scene
def key(o,f,props=('location','rotation_euler','scale')):
 for p in props:o.keyframe_insert(p,frame=f)
def curves(o):
 a=o.animation_data.action if o.animation_data else None
 if not a:return []
 result=[]
 for sl in a.slots:
  for l in a.layers:
   for st in l.strips:
    bag=st.channelbag(sl)
    if bag:result.extend(list(bag.fcurves))
 return result
def set_segment(o,a,b):
 a,b=Vector(a),Vector(b);o.location=(a+b)*.5;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.scale.z=(b-a).length*.5+.018
def arm(name,side,w,f):
 hip=bpy.data.objects[name+'_骨盆'];torso=bpy.data.objects[name+'_胸腹'];rot=torso.rotation_euler.to_quaternion();a=hip.location+rot@Vector((side*.19,0,.46));v=w-a
 if v.length>.59:w=a+v.normalized()*.59;v=w-a
 bend=Vector((side,.3,-.1));bend-=v.normalized()*bend.dot(v.normalized());e=(a+w)*.5+bend.normalized()*math.sqrt(max(.006,.30**2-(v.length/2)**2))
 for label,p,q in [('上臂',a,e),('前臂',e,w)]:o=bpy.data.objects[name+'_'+label+str(side)];set_segment(o,p,q);key(o,f)
 o=bpy.data.objects[name+'_手块'+str(side)];o.location=w;key(o,f)
# A continuous somersault must not snap its Euler angle back through a reverse spin.
sig=bpy.data.objects['信号精灵_连续根']
for fc in curves(sig):
 if fc.data_path=='rotation_euler' and fc.array_index==0:
  for kp in fc.keyframe_points:
   t=(kp.co.x-1)/24;kp.co.y=0 if t<=135 else -math.tau if t>=137.1 else -(t-135)/2.1*math.tau
for f in range(135*24+1,round(137.1*24)+2,2):
 t=(f-1)/24;u=max(0,min(1,(t-135)/2.1));s.frame_set(f);sig.location.z=.3+1.7*math.sin(math.pi*u);sig.keyframe_insert('location',index=2,frame=f)
# Keep the receiving fairy looking at the speaker until the excited answer is done.
for f,yaw in [(129*24+1,-25),(134.5*24+1,-25),(135*24+1,0),(137.1*24+1,180),(139*24+1,180)]:
 sig.rotation_euler.z=math.radians(yaw);sig.keyframe_insert('rotation_euler',index=2,frame=f)
# Support hand/ground contact is corrected on actual evaluated poses, without rebuilding roots.
samples=[]
for f in range(5*24+1,54*24+1,6):
 s.frame_set(f)
 for name in ['桃子','欧阳雪','严诺一']:
  for side in [-1,1]:
   hand=bpy.data.objects[name+'_手块'+str(side)];w=hand.location.copy()
   if w.z<.075:w.z=.075;samples.append((name,side,w,f))
for name,side,w,f in samples:s.frame_set(f);arm(name,side,w,f)
# Wipe dust and cover the face are actual contact gestures, not dialogue-only annotations.
samples=[]
for f in range(7*24+1,9*24+1,2):
 s.frame_set(f);t=(f-1)/24;u=max(0,min(1,(t-7.1)/.45,(8.9-t)/.45));u=u*u*(3-2*u)
 h=bpy.data.objects['严诺一_头部'];base=bpy.data.objects['严诺一_手块1'].location.copy();dest=h.location+h.rotation_euler.to_quaternion()@Vector((.07-.10*max(0,min(1,(t-7.5))),-.13,.045));samples.append(('严诺一',1,base.lerp(dest,u),f))
for f in range(190*24+1,197*24+1,3):
 s.frame_set(f);u=max(0,min(1,((f-1)/24-191.5)/2));u=u*u*(3-2*u);h=bpy.data.objects['路人01_头部']
 for side in [-1,1]:
  base=bpy.data.objects['路人01_手块'+str(side)].location.copy();dest=h.location+h.rotation_euler.to_quaternion()@Vector((side*.065,-.126,-.025));samples.append(('路人01',side,base.lerp(dest,u),f))
for name,side,w,f in samples:s.frame_set(f);arm(name,side,w,f)
# The bicycle push and the bin kick have contact, release, and visible results.
for name,yaw in [('路人03',300),('路人04',295)]:
 o=bpy.data.objects[name+'_连续根']
 for f in [169*24+1,170*24+1,171*24+1,172*24+1,174*24+1]:o.rotation_euler.z=math.radians(yaw);o.keyframe_insert('rotation_euler',index=2,frame=f)
samples=[]
for f in range(170*24+1,172*24+1,2):
 s.frame_set(f);t=(f-1)/24;u=max(0,min(1,(t-170)/.55,(171.8-t)/.6));u=u*u*(3-2*u);r=bpy.data.objects['路人03_连续根'];w=bpy.data.objects['路人03_手块1'].location.copy();dest=r.matrix_world.inverted()@Vector((75.45,-2.3,.85));samples.append(('路人03',1,w.lerp(dest,u),f))
for name,side,w,f in samples:s.frame_set(f);arm(name,side,w,f)
for f in range(172*24+1,174*24+1,2):
 s.frame_set(f);t=(f-1)/24;u=max(0,min(1,(t-172)/.3,(173.3-t)/.7));u=u*u*(3-2*u);name='路人04';foot=bpy.data.objects[name+'_脚1'];a=foot.location.copy()+Vector((0,.035,.017));a=a.lerp(Vector((.13,-.55,.22)),u);hip=bpy.data.objects[name+'_骨盆'].location+Vector((.11,0,-.03));k=(hip+a)*.5+Vector((0,-.2,0))
 for label,p,q in [('大腿',hip,k),('小腿',k,a)]:o=bpy.data.objects[name+'_'+label+'1'];set_segment(o,p,q);key(o,f)
 foot.location=a-Vector((0,.035,.017));key(foot,f)
# Slim smoke trails preserve the person and visually peel away rather than covering the face.
for i in range(12):
 o=bpy.data.objects['路人负能量_'+str(i)]
 for f in range(12*24+1,190*24+1,4):
  t=(f-1)/24
  if 12<=t<16:u=((t-12)*.4+i/12)%1;z=.45+u*3.2;x=78+(-1 if i%2 else 1)*(.32+u*.5);y=-1.7+u*2
  elif 186<=t<190:u=(t-186)/4;z=.45+(i%3)*.22+u*1.4;x=78+(-1 if i%2 else 1)*(.34+u*.4);y=-1.7+u*.3
  else:continue
  o.location=(x,y,z);o.scale=(.075,.065,.22*(1-u)+.04);key(o,f)
# Light is dark enough for the left/right reveal but keeps the clay performance readable.
bpy.data.objects['夜空柔补'].data.energy=320;bpy.data.objects['北侧轮廓'].data.energy=650
for name,power,target in [('左体育场投光',3800,(-1,-.3,0)),('右体育场投光',3000,(1,-1.3,0))]:
 o=bpy.data.objects[name];o.data.type='SPOT';o.data.spot_size=math.radians(32 if '左' in name else 24);o.data.spot_blend=.45;o.data.shadow_soft_size=.7;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
 for fc in curves(o.data):
  if fc.data_path=='energy':
   for kp in fc.keyframe_points:
    if kp.co.y>0:kp.co.y=power if kp.co.x>85*24 else 1700
# Rebuild the visible city network above the rooftops, anchored to public-screen fronts.
for i in range(24):
 o=bpy.data.objects['主观城市光点_'+str(i)];base=Vector((156+(i%6)*3.5,-9.15+(i//6)*5,1.3+(i%6)*.65))
 for f in range(236*24+1,242*24+1,4):
  t=(f-1)/24;u=max(0,min(1,(t-236-i*.045)/1.7));o.location=base.lerp(Vector((base.x,base.y,8.3)),u);key(o,f,('location',))
for o in list(bpy.data.objects):
 if o.name.startswith('主观城市横线') or o.name.startswith('主观城市纵线'):o.location.z=8.3;o.rotation_euler=(math.pi/2,0,0) if '纵线' in o.name else (0,math.pi/2,0)
# Phone portrait composition keeps three distinct anonymous figures.
for o in bpy.data.objects['手机插入'].children:
 if any(x in o.name for x in ['匿名头像','舞台服体','虚拟舞姿']):o.scale*=.65
# Animate actual glow in the broadcast and in the microphone's outgoing power.
for m in bpy.data.materials:
 if '_虚拟角色0' in m.name:
  p=m.node_tree.nodes.get('Principled BSDF')
  if p:
   for f,e in [(1,1),(219*24,1),(231*24,3.5),(7392,3.5)]:p.inputs['Emission Strength'].default_value=e;p.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
ant=bpy.data.objects.get('可伸缩天线')
if ant:
 for f,length in [(1,.25),(213*24,.25),(216*24,.65),(7392,.65)]:ant.scale.z=length*.5;ant.location.z=.08+length*.5;key(ant,f)
# Reuse camera construction code only; no reuse of the old source engineering scripts.
src=(Path(__file__).parent/'refine_v02.py').read_text(encoding='utf8');tree=ast.parse(src)
for node in tree.body:
 if isinstance(node,ast.FunctionDef) and node.name in ['head','target']:exec(compile(ast.Module(body=[node],type_ignores=[]),'<camera_helpers>','exec'))
base_target=target
def target(k):
 if k=='SIG_FLIP':return Vector((3.8,-2.4,1.5))
 if k=='BIKE':return Vector((75.5,-2.1,.85))
 if k=='BIN':return Vector((83.6,.8,.85))
 return base_target(k)
block=src[src.index('# Regenerate coverage only.'):src.index('for scr in')]
exec(compile(block,'<new_coverage>','exec'))
for act in bpy.data.actions:
 for slot in act.slots:
  for layer in act.layers:
   for strip in layer.strips:
    bag=strip.channelbag(slot)
    if bag:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path in ['hide_render','hide_viewport'] else 'LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[shots[0]['相机']];s['状态']='v03_实帧发现后的动作与机位修正，待复查'
(ROOT/'镜头表_v03.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
(ROOT/'镜头表_v02.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v03.blend'))
print('V03 saved',len(shots),flush=True)
