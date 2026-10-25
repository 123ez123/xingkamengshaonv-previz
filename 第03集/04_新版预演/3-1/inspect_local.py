import bpy, json
from pathlib import Path
base=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
files=[base/'03_场景母版/S01_正常教室/教室_S01_正常_精校母版.blend',base/'03_场景母版/角色代理与初始站位/第03集_3-1_人物站位审核_v01.blend']
data=[]
for p in files:
    if not p.exists(): continue
    bpy.ops.wm.open_mainfile(filepath=str(p))
    data.append({'file':p.name,'collections':[c.name for c in bpy.data.collections],'objects':[{'name':o.name,'type':o.type,'loc':list(o.matrix_world.translation),'dimensions':list(o.dimensions),'parent':o.parent.name if o.parent else None,'collections':[c.name for c in o.users_collection]} for o in bpy.data.objects]})
(out/'local_inspection.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('INSPECT_DONE')
