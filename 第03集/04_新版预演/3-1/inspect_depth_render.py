import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_电影化关系运镜与对白_v08.blend'))
data={'layers':[{'name':v.name,'override':v.material_override.name if v.material_override else None} for v in bpy.context.scene.view_layers],'settings':{'color_mode':bpy.context.scene.render.image_settings.color_mode,'view_transform':bpy.context.scene.view_settings.view_transform,'exposure':bpy.context.scene.view_settings.exposure},'materials':[]}
for o in [bpy.data.objects['桃子_头'],bpy.data.objects['男生A_头']]:
    data['materials'].append({'object':o.name,'mats':[{'name':m.name,'diffuse':list(m.diffuse_color),'nodes':[{'name':n.name,'type':n.type,'base':list(n.inputs['Base Color'].default_value) if 'Base Color' in n.inputs else None} for n in m.node_tree.nodes]} for m in o.data.materials]})
print(json.dumps(data,ensure_ascii=False))
