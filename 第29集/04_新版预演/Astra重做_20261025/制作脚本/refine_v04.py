import bpy,sys,json,math,ast
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(Path(__file__).parent));from plan import *
s=bpy.context.scene
src3=(Path(__file__).parent/'refine_v03.py').read_text(encoding='utf8')
for node in ast.parse(src3).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['key','curves','set_segment','arm']:exec(compile(ast.Module(body=[node],type_ignores=[]),'<local_helpers>','exec'))
def ease(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def replace_values(o,path,index,func):
 for fc in curves(o):
  if fc.data_path==path and fc.array_index==index:
   for kp in fc.keyframe_points:kp.co.y=func((kp.co.x-1)/24,kp.co.y)
# Correct all existing sampled keys, avoiding interleaved old/new values.
sig=bpy.data.objects['信号精灵_连续根']
replace_values(sig,'rotation_euler',2,lambda t,v:math.radians(-25 if 129<=t<=134.5 else (-25+205*ease(134.5,137.1,t)) if 134.5<t<137.1 else 180) if 129<=t<=139 else v)
replace_values(sig,'rotation_euler',0,lambda t,v:0 if t<=135 else -math.tau*ease(135,137.1,t) if t<137.1 else -math.tau)
replace_values(sig,'location',2,lambda t,v:.3+1.7*math.sin(math.pi*max(0,min(1,(t-135)/2.1))) if 135<=t<=137.1 else v)
for name,yaw in [('路人03',300),('路人04',295)]:
 o=bpy.data.objects[name+'_连续根'];replace_values(o,'rotation_euler',2,lambda t,v,ya=yaw:math.radians(ya) if 169<=t<=174 else v)
# Break the parade-like line into a staggered defensive wedge with two motivated replacements.
changes={'炮仗花精灵':(.2,-.2),'君子兰精灵':(.4,.3),'冰箭精灵':(-.3,-1.2),'冰麒麟':(-.2,-.2),'幽冥精灵':(.6,-.4),'玄舞精灵':(-1.2,-1.1)}
for n,(dx,dy) in changes.items():
 o=bpy.data.objects[n+'_连续根']
 for axis,delta in enumerate((dx,dy)):
  def fn(t,v,axis=axis,delta=delta,n=n):
   val=v+delta*ease(70,80,t)
   if n=='玄舞精灵':val+=(-.65 if axis==0 else 1.25)*ease(269.3,271,t)
   if n=='炮仗花精灵':val+=(.6 if axis==0 else .25)*ease(272,273.2,t)
   return val
  replace_values(o,'location',axis,fn)
# Pet approach and eye closure have no residual interleaved keys.
for i,n in enumerate(['粉桃','冰果','紫珞']):
 r=bpy.data.objects[n+'_整体移动'];ang=[math.pi/2,7*math.pi/6,-math.pi/6][i]
 for axis,center,trig in [(0,.4,math.cos(ang)),(1,-3.8,math.sin(ang))]:
  replace_values(r,'location',axis,lambda t,v,c=center,z=trig:c+z*(.43+(.068-.43)*ease(290,294,t)) if t>=290 else v)
 for side in [-1,1]:
  eye=bpy.data.objects[n+'_眼'+str(side)]
  for fc in curves(eye):
   if fc.data_path=='scale' and fc.array_index==2:
    base=fc.keyframe_points[0].co.y
    for kp in fc.keyframe_points:
     t=(kp.co.x-1)/24;kp.co.y=base*(1-.92*ease(293.7+i*.1,294.5+i*.1,t))
# All smoke samples use the same path, so no old opaque blobs flicker back in.
for i in range(12):
 o=bpy.data.objects['路人负能量_'+str(i)]
 def smoke(t):
  if 12<=t<16:u=((t-12)*.4+i/12)%1;return (78+(-1 if i%2 else 1)*(.32+u*.5),-1.7+u*2,.45+u*3.2),(.075,.065,.22*(1-u)+.04)
  if 186<=t<190:u=(t-186)/4;return (78+(-1 if i%2 else 1)*(.34+u*.4),-1.7+u*.3,.45+(i%3)*.22+u*1.4),(.075,.065,.22*(1-u)+.04)
  return None
 for fc in curves(o):
  if fc.data_path in ['location','scale']:
   for kp in fc.keyframe_points:
    d=smoke((kp.co.x-1)/24)
    if d:kp.co.y=d[0 if fc.data_path=='location' else 1][fc.array_index]
for o in bpy.data.objects:
 if o.name.startswith(('主观城市横线','主观城市纵线')):o.location.y-=1.15
# Reattach each spell and shield to its moved character.
spellids={'PAO':'炮仗花精灵','J':'君子兰精灵','ICE':'冰箭精灵','QILIN':'冰麒麟','YOU':'幽冥精灵','XUAN':'玄舞精灵'}
for f in range(81*24+1,round(82.5*24)+2,2):
 s.frame_set(f);t=(f-1)/24
 for i,(k,n) in enumerate(spellids.items()):
  o=bpy.data.objects['合击能量_'+k];a=bpy.data.objects[n+'_头部'].matrix_world.translation+Vector((0,-.1,-.35));u=max(0,min(1,(t-81-i*.05)/.65));set_segment(o,a,a.lerp(Vector((0,10,5)),u));key(o,f)
for f in range(249*24+1,7393,6):
 s.frame_set(f)
 for i,n in enumerate(spellids.values()):
  o=bpy.data.objects['守护压力_'+str(i)];a=bpy.data.objects[n+'_头部'].matrix_world.translation+Vector((0,.3,-.25));set_segment(o,a,a+Vector((0,.45,.15)));key(o,f)
# Put the support hand on the injured guardian's shoulder.
samples=[]
for f in range(272*24+1,277*24+1,3):
 s.frame_set(f);u=ease(272.2,273.5,(f-1)/24);r=bpy.data.objects['炮仗花精灵_连续根'];j=bpy.data.objects['君子兰精灵_胸腹'];dest=r.matrix_world.inverted()@(j.matrix_world.translation+Vector((-.15,-.15,.15)));base=bpy.data.objects['炮仗花精灵_手块1'].location.copy();samples.append((f,base.lerp(dest,u)))
for f,w in samples:s.frame_set(f);arm('炮仗花精灵',1,w,f)
# Soft motivated glow keeps the tiny final contact visible from both coverage angles.
for loc,power in [((.3,-4.8,2.8),75),((.3,-2.6,2.8),85)]:
 d=bpy.data.lights.new('萌宠星光补光','AREA');d.energy=0;d.size=1.4;o=bpy.data.objects.new('萌宠星光补光',d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((.4,-3.8,1.4))-o.location).to_track_quat('-Z','Y').to_euler()
 for f,e in [(1,0),(281*24,0),(283*24,power),(7392,power)]:d.energy=e;d.keyframe_insert('energy',frame=f)
# Complete the point-line-surface sensation with fine connected light threads, only in the subjective city insert.
gold=bpy.data.materials['净化_金色'];col=bpy.data.collections['03_因果特效']
for i in range(20):
 a=Vector((155,-9.15+i*.8,8.3));b=Vector((174,-9.15+i*.8,8.3));bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4);o=bpy.context.object;o.name='主观网络成面_'+str(i);o.data.materials.append(gold);o.scale=(.009,.009,1);set_segment(o,a,b)
 for f,hid in [(1,True),(round((240+i*.06)*24),True),(round((240+i*.06)*24)+1,False),(7392,False)]:o.hide_render=hid;o.hide_viewport=hid;key(o,f,('hide_render','hide_viewport'))
# Rebuild coverage after the actual master scene correction.
src=(Path(__file__).parent/'refine_v02.py').read_text(encoding='utf8')
for node in ast.parse(src).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['head','target']:exec(compile(ast.Module(body=[node],type_ignores=[]),'<camera_helpers>','exec'))
base_target=target
def target(k):
 if k=='SIG_FLIP':return Vector((3.8,-2.4,1.5))
 if k=='BIKE':return Vector((75.5,-2.1,.85))
 if k=='BIN':return Vector((83.6,.8,.85))
 return base_target(k)
exec(compile(src[src.index('# Regenerate coverage only.'):src.index('for scr in')],'<new_coverage>','exec'))
for act in bpy.data.actions:
 for slot in act.slots:
  for layer in act.layers:
   for strip in layer.strips:
    bag=strip.channelbag(slot)
    if bag:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path in ['hide_render','hide_viewport'] else 'LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[shots[0]['相机']];s['状态']='v04_连续曲线修正及防线补位，待整段回放'
for filename in ['镜头表_v04.json','镜头表_v02.json']:(ROOT/filename).write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v04.blend'));print('V04 saved',len(shots),flush=True)
