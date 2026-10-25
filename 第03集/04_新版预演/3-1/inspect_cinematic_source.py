import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v07.blend'))
s=bpy.context.scene;s.frame_set(1)
data={'engine':s.render.engine,'lights':[{'name':o.name,'type':o.data.type,'energy':o.data.energy,'loc':list(o.location)} for o in bpy.data.objects if o.type=='LIGHT'],'actors':[{'name':o.name,'parent':o.parent.name if o.parent else None,'loc':list(o.location),'scale':list(o.scale),'rotation':list(o.rotation_euler)} for o in bpy.data.objects if any(c.name=='11_新版_极简角色' for c in o.users_collection)],'materials':[{'name':m.name,'nodes':m.use_nodes,'diffuse':list(m.diffuse_color)} for m in bpy.data.materials if m.name.startswith('新版')],'markers':[{'name':m.name,'frame':m.frame,'camera':m.camera.name if m.camera else None} for m in s.timeline_markers],'world_nodes':s.world.use_nodes}
(P/'电影化修改_源工程检查.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ['actors','materials','markers']},ensure_ascii=False))
