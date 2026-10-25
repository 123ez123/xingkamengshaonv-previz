import bpy,json,os
from pathlib import Path
out=Path(__file__).resolve().parent.parent/'审核'
scenes=[]
for s in bpy.data.scenes:
    scenes.append({'name':s.name,'objects':len(s.objects),'collections':[c.name for c in s.collection.children]})
objs=[]
for o in bpy.data.objects:
    if o.type=='CAMERA':continue
    objs.append({'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,'collections':[c.name for c in o.users_collection],'loc':list(o.location),'dim':list(o.dimensions),'props':{k:str(o[k])[:300] for k in o.keys()},'anim':bool(o.animation_data)})
(out/'旧工程只读结构.json').write_text(json.dumps({'scenes':scenes,'objects':objs,'images':[{'name':i.name,'file':i.filepath,'packed':bool(i.packed_file)} for i in bpy.data.images],'libraries':[l.filepath for l in bpy.data.libraries]},ensure_ascii=False,indent=2),encoding='utf8')
print('SCENES',scenes)
print('COLLECTIONS',[(c.name,len(c.objects)) for c in bpy.data.collections])
