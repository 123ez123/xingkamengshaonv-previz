import bpy,json,math,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v02.blend'));s=bpy.context.scene
heads={'严诺一':bpy.data.objects['严诺一_头部朝向']};tree=ast.parse((P/'rebuild_cameras.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in ['H','F','side','ignore','hit_target']],type_ignores=[]),'<shared>','exec'))
results=[]
for f in [2963,3187]:
 for lift in [0,.04,.07]:
  for yaw in [0,-30,30,-45,45]:
   s.frame_set(f);hd=heads['严诺一'];hip=bpy.data.objects['严诺一_腰部整体倾身'];hip.location.z+=lift;hd.rotation_euler.z+=math.radians(yaw);bpy.context.view_layer.update()
   vals=[]
   for a in [-75,-60,-45,-30,-15,0,15,30,45,60,75]:
    fw=F('严诺一');p=H('严诺一')+(fw*math.cos(math.radians(a))+side(fw)*math.sin(math.radians(a)))*1.35+Vector((0,0,.015));hits=[hit_target(p,hd.matrix_world@Vector(v),'严诺一') for v in [(-.034,.142,.02),(.034,.142,.02),(0,.146,-.02)]];vals.append([a,sum(x[0] for x in hits),[x[1] for x in hits]])
   best=max(vals,key=lambda x:x[1]);results.append(dict(f=f,lift=lift,yaw=yaw,best=best))
(P/'拥抱脸面试验.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print('HUG_FACE_CHECK_DONE')
