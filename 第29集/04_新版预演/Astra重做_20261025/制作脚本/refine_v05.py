import bpy,sys,json,math,ast
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];EP=ROOT.parents[1];A=EP/'02_资产/Astra重做_20261025';sys.path.insert(0,str(Path(__file__).parent));from plan import *
s=bpy.context.scene
src3=(Path(__file__).parent/'refine_v03.py').read_text(encoding='utf8')
for node in ast.parse(src3).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['key','curves','set_segment']:exec(compile(ast.Module(body=[node],type_ignores=[]),'<local_helpers>','exec'))
def ease(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
# Contact is tangent rather than an intersection of three heads.
for i,n in enumerate(['粉桃','冰果','紫珞']):
 r=bpy.data.objects[n+'_整体移动'];ang=[math.pi/2,7*math.pi/6,-math.pi/6][i]
 for fc in curves(r):
  if fc.data_path=='location' and fc.array_index in [0,1]:
   for kp in fc.keyframe_points:
    t=(kp.co.x-1)/24
    if t>=290:kp.co.y=(.4 if fc.array_index==0 else -3.8)+(math.cos(ang) if fc.array_index==0 else math.sin(ang))*(.43+(.079-.43)*ease(290,294,t))
 for side in [-1,1]:
  e=bpy.data.objects[n+'_眼'+str(side)]
  for fc in curves(e):
   if fc.data_path=='scale' and fc.array_index==2:
    base=fc.keyframe_points[0].co.y
    for kp in fc.keyframe_points:kp.co.y=base*(1-.95*ease(292.2+i*.12,292.8+i*.12,(kp.co.x-1)/24))
  cu=bpy.data.curves.new(n+'_闭眼弧','CURVE');cu.dimensions='3D';cu.bevel_depth=.0013;cu.bevel_resolution=2;sp=cu.splines.new('POLY');sp.points.add(4)
  for j,p in enumerate(sp.points):x=(j-2)*.0038;p.co=(side*.02+x,-.050,.004-.0015*(1-abs(j-2)/2),1)
  o=bpy.data.objects.new(n+'_闭眼弧'+str(side),cu);s.collection.objects.link(o);o.parent=bpy.data.objects[n+'_头部朝向'];cu.materials.append(bpy.data.materials['眼与道具_深灰'])
  for f,h in [(1,True),(round((292.65+i*.12)*24),True),(round((292.65+i*.12)*24)+1,False),(7392,False)]:o.hide_render=h;o.hide_viewport=h;key(o,f,('hide_render','hide_viewport'))
for o in bpy.data.objects:
 if o.type=='LIGHT' and o.name.startswith('萌宠星光补光'):
  for fc in curves(o.data):
   for kp in fc.keyframe_points:kp.co.y*=.4
# Prevent distant insert sets from leaking into the physical world as horizon pixels.
for rootname,spans in [('手机插入',[(181,184),(234,236)]),('热搜页面',[(217.5,219)]),('AI监看插入',[])]:
 r=bpy.data.objects[rootname]
 for o in [r,*r.children_recursive]:
  o.hide_render=True;o.hide_viewport=True;key(o,1,('hide_render','hide_viewport'))
  for a,b in spans:
   for f,h in [(round(a*24),True),(round(a*24)+1,False),(round(b*24),False),(round(b*24)+1,True)]:o.hide_render=h;o.hide_viewport=h;key(o,f,('hide_render','hide_viewport'))
# Gold reaches the song, visibly, while the face stays readable.
m=bpy.data.materials['桃子_身份色'];pr=m.node_tree.nodes['Principled BSDF'];pr.inputs['Emission Color'].default_value=(1,.5,.12,1)
for f,p in [(1,0),(219*24,0),(231*24,.22),(7392,.22)]:pr.inputs['Emission Strength'].default_value=p;pr.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
for i in range(12):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=.014);o=bpy.context.object;o.name='歌声金粉_'+str(i);o.data.materials.append(bpy.data.materials['净化_金色'])
 for f in range(219*24+1,232*24+1,6):
  s.frame_set(f);t=(f-1)/24;h=bpy.data.objects['桃子_头部'].matrix_world.translation;u=((t-219)*.45+i/12)%1;ang=i*2.4;o.location=h+Vector((.3*math.cos(ang),.1*math.sin(ang),-.5+u*.75));key(o,f)
 for f,h in [(1,True),(219*24,True),(219*24+1,False),(232*24,False),(232*24+1,True)]:o.hide_render=h;o.hide_viewport=h;key(o,f,('hide_render','hide_viewport'))
# Final coverage rebuild preserves the full master animation.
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
for o in bpy.data.objects:
 if o.type=='CAMERA':o.data.clip_end=75 if o.get('视角')=='CITY' else 55
for act in bpy.data.actions:
 for slot in act.slots:
  for layer in act.layers:
   for strip in layer.strips:
    bag=strip.channelbag(slot)
    if bag:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path in ['hide_render','hide_viewport'] else 'LINEAR'
for rec in json.loads((A/'迁移核验.json').read_text(encoding='utf8')):
 im=bpy.data.images.load(str(A/rec['local']),check_existing=True);im.use_fake_user=True;im.pack();im['SHA256']=rec['sha256'];im['身份状态']='候选待确认' if any(x in rec['local'] for x in ['冰鉴','冰箭卡牌','贺岁花']) else '已核图'
s.frame_set(1);s.camera=bpy.data.objects[shots[0]['相机']];s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.fps=24;s.render.engine='BLENDER_EEVEE';s['状态']='v05_待连续回放确认'
for filename in ['镜头表_v05.json','镜头表_v02.json']:(ROOT/filename).write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v05.blend'));bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v05.blend'));print('V05',len(shots),'images',len(bpy.data.images),flush=True)
