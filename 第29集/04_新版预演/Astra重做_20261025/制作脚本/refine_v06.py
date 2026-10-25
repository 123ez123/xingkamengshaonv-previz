import bpy,sys,json,math,ast
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(Path(__file__).parent));from plan import *
s=bpy.context.scene
def key(o,f,props=('location','rotation_euler')):
 for p in props:o.keyframe_insert(p,frame=f)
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
s.frame_set(1);s.camera=bpy.data.objects[shots[0]['相机']];s['状态']='v06_真实24fps渲染与回放候选'
for filename in ['镜头表_v06.json','镜头表_v02.json','镜头表_交付.json']:(ROOT/filename).write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v06.blend'));print('V06',len(shots),flush=True)
