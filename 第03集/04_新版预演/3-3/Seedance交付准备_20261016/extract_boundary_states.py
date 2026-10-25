import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;SRC=P.parent/'情感摄影重拍_20261015';bpy.ops.wm.open_mainfile(filepath=str(SRC/'第03集_3-3_情感摄影重拍_v06.blend'));s=bpy.context.scene;plans=json.loads((P/'分段与本地对白.json').read_text(encoding='utf-8'));names=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪','粉桃','紫珞','冰果'];door=bpy.data.objects['Open door leaf 2'];s.frame_set(1);door0=door.matrix_world.copy();results=[]
for plan in plans:
 states=[]
 for label,f in [('首',plan['start']),('尾',plan['end'])]:
  s.frame_set(f);bpy.context.view_layer.update();actors=[]
  for n in names:
   root=bpy.data.objects[n+'_整体移动'];hd=bpy.data.objects[n+'_头部朝向'];actors.append(dict(actor=n,present=max(root.scale)>.5,position=[round(v,4) for v in root.matrix_world.translation],head_forward=[round(v,4) for v in hd.matrix_world.to_quaternion()@Vector((0,1,0))],costume=('变身' if f>=2123 else '校服') if n=='严诺一' else ('校服' if n=='欧阳雪' else '变身' if n=='桃子' else '依正式图')))
  delta=max(abs(door.matrix_world[i][j]-door0[i][j]) for i in range(4) for j in range(4));assert delta<1e-7
  states.append(dict(boundary=label,frame=f,actors=actors,rear_door='关闭，变换与首帧一致',peach_props={'right':'魔法麦克风','left':'答案之书'},bell_allocation='AB一罩、C一罩；首次落铃前尚未出现' if f<327 else 'AB一罩、C一罩，后门原地',source_camera=s.camera.name))
 results.append(dict(segment=plan['id'],title=plan['title'],states=states))
(P/'逐段首尾连戏状态.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8');print('BOUNDARY_STATES_READY',len(results)*2)
