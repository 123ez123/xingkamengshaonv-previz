import bpy,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
src=P.parent/'全程制作_20261015'/'第03集_3-3_Seedance参考预演_最终_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(src));s=bpy.context.scene
out={'markers':[(m.name,m.frame,m.camera.name if m.camera else None) for m in s.timeline_markers], 'frames':[]}
for f in [650,720,1460,2180,2470,2740,2800,3010,3400,3550,3690]:
 s.frame_set(f);bpy.context.view_layer.update();a={'f':f,'actors':{}}
 for n in ['桃子','严诺一','水仙花精灵','风铃草精灵','男生A','男生B','男生C','粉桃','紫珞']:
  hd=bpy.data.objects[n+'_头部朝向'];rt=bpy.data.objects[n+'_整体移动']
  a['actors'][n]={'root':list(rt.location),'head':list(hd.matrix_world.translation),'front':list(hd.matrix_world.to_quaternion()@Vector((0,1,0))),'head_dim':list(bpy.data.objects[n+'_头'].dimensions) if n+'_头' in bpy.data.objects else None}
 out['frames'].append(a)
out['eye_objects']=[{'name':o.name,'parent':o.parent.name if o.parent else None,'local':list(o.location),'type':o.type} for o in bpy.data.objects if any(x in o.name for x in ['目光','脸向','黑雾','眼','后门'])]
(P/'源工程快照.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
