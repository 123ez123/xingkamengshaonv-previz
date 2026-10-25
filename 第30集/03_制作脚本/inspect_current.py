import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
res={'file':bpy.data.filepath,'scenes':[],'motions':[]}
def curves(o):
 if not o.animation_data or not o.animation_data.action:return []
 return [f for l in o.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]
for s in bpy.data.scenes:
 bpy.context.window.scene=s
 res['scenes'].append({'name':s.name,'end':s.frame_end,'markers':[{'name':m.name,'frame':m.frame,'camera':m.camera.name if m.camera else None} for m in s.timeline_markers]})
 for o in s.objects:
  if o.type=='CAMERA' or ('角色' in o):
   fs=curves(o)
   res['motions'].append({'scene':s.name,'object':o.name,'curves':[{'path':f.data_path,'axis':f.array_index,'keys':[(round(k.co.x,2),round(k.co.y,3),k.interpolation) for k in f.keyframe_points]} for f in fs]})
(R/'05_内部审核/v009_实际时间轴检查.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf-8')
print([(s['name'],s['end'],len(s['markers'])) for s in res['scenes']]);print('意见标记',[(s['name'],m) for s in res['scenes'] for m in s['markers'] if not m['camera']])
