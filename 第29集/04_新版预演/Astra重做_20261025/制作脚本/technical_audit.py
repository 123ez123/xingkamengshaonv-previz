import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
shots=json.loads((R/'镜头表_v02.json').read_text(encoding='utf8'))
names={'T':'桃子','X':'欧阳雪','Y':'严诺一','J':'君子兰精灵','PAO':'炮仗花精灵','ICE':'冰箭精灵','QILIN':'冰麒麟','YOU':'幽冥精灵','XUAN':'玄舞精灵','AI':'AI精灵','SIG':'信号精灵','HOT':'热搜精灵','SHOP':'超市路人','BRIDGE':'天桥路人'}
rows=[]
for shot in shots:
 k=shot['主体'];n=names.get(k,'路人'+k[1:].zfill(2) if k.startswith('R') and k[1:].isdigit() else None)
 if not n:continue
 for f in [shot['起帧'],(shot['起帧']+shot['止帧'])//2,shot['止帧']]:
  s.frame_set(f);cam=bpy.data.objects[shot['相机']];head=bpy.data.objects[n+'_头部'];pos=head.matrix_world.translation;normal=head.matrix_world.to_quaternion()@Vector((0,-1,0));view=(cam.matrix_world.translation-pos).normalized()
  points=[head.matrix_world@Vector((x,-.13,z)) for x in [-.08,0,.08] for z in [-.07,0,.07]]
  uv=[world_to_camera_view(s,cam,p) for p in points]
  blocks=[];dg=bpy.context.evaluated_depsgraph_get()
  for p in points:
   start=cam.matrix_world.translation;v=p-start;hit,loc,no,idx,obj,mat=s.ray_cast(dg,start,v.normalized(),distance=v.length+.01)
   if hit and not obj.name.startswith(n+'_'):blocks.append(obj.name)
  rows.append({'镜号':shot['镜号'],'frame':f,'name':n,'face_front_dot':round(normal.dot(view),3),'face_inside':all(.02<p.x<.98 and .02<p.y<.98 and p.z>0 for p in uv),'nonself_blocking_rays':len(blocks),'blocking_objects':sorted(set(blocks))})
report={'file':bpy.data.filepath,'note':'仅技术投影和射线筛查，不能替代实际构图或导演判断','fps':s.render.fps,'resolution':[s.render.resolution_x,s.render.resolution_y],'frames':[s.frame_start,s.frame_end],'libraries':[l.filepath for l in bpy.data.libraries],'images':[{'name':i.name,'packed':bool(i.packed_file),'path':i.filepath} for i in bpy.data.images],'sounds':[{'name':i.name,'packed':bool(i.packed_file),'path':i.filepath} for i in bpy.data.sounds],'face_samples':rows}
(R/'审核/技术筛查_v02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('SAMPLES',len(rows),'FLAGS',[r for r in rows if (not r['face_inside'] or r['nonself_blocking_rays']>4 or r['face_front_dot']<.05)])
