import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
for s in bpy.data.scenes:
 bpy.context.window.scene=s
 for root in [o for o in s.objects if '身高m' in o and o['身高m']>1]:
  name=root['角色'];h=root['身高m'];body=next(o for o in s.objects if o.parent==root and '_重心' in o.name)
  for side in [-1,1]:
   bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6)
   o=bpy.context.object;o.name=name+'_肩连接';o.parent=body;o.location=(side*h*.13,0,h*.44);o.scale=(h*.065,h*.05,h*.045)
   torso=next(o for o in s.objects if o.parent==body and '_躯干' in o.name);o.data.materials.append(torso.data.materials[0])
   for p in o.data.polygons:p.use_smooth=True
   for c in list(o.users_collection):c.objects.unlink(o)
   body.users_collection[0].objects.link(o)
 s.frame_set(1)
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜']
bpy.data.texts['从这里开始_审核说明'].write('\n当前交付v006：补充肩连接体块，避免粗臂根部视觉断开。相机、调度和时长均沿用v004；v004内部片用于动作时机回放，v006代表帧用于最终体块检查。26图持久打包。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v006.blend'))
