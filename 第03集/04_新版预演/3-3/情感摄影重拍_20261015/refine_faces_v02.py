import bpy,json,math,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v01.blend'));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));N=s.frame_end
heads={n:bpy.data.objects[n+'_头部朝向'] for n in ['桃子','严诺一','欧阳雪','男生A','男生B','男生C','水仙花精灵','风铃草精灵','粉桃','紫珞','冰果']}
tree=ast.parse((P/'rebuild_cameras.py').read_text(encoding='utf-8'));names=['key','lin','ease','H','F','side','ignore','hit_target','pose'];exec(compile(ast.Module(body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in names],type_ignores=[]),'<camera functions>','exec'))
# Keep the mist a subtle location cue, rather than solid repeated marks in every emotional close-up.
mist=bpy.data.materials['黑灵力_淡灰雾丝'];mist.diffuse_color=(.06,.045,.075,.20)
bs=next(q for q in mist.node_tree.nodes if q.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=mist.diffuse_color;bs.inputs['Alpha'].default_value=.20
for o in bpy.data.objects:
 if '瞳孔黑雾示意' in o.name:
  o.data.bevel_depth=.0008
  for f,v in [(1,0),(2478,0),(2487,.9),(2866,.9),(2890,0),(N,0)]:o.scale=(v,v,v);key(o,f,('scale',))
  lin(o)
fixes=[]
for r in rows:
 if r['kind'] not in ['cu','ecu','eyes'] and r['origin']!=11 and r['kind']!='reaction_ab' and r['id']!=13:continue
 cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
 if r['kind'] in ['cu','ecu','eyes']:
  samples=sorted(set([r['start']+round((r['end']-r['start'])*k/8) for k in range(9)]));pref=r.get('angle',r['preferred_angle']);angles=[pref]+sorted([-75,-60,-45,-30,-15,0,15,30,45,60,75],key=lambda x:abs(x-pref));best=None;scoremax=-1
  for a in angles:
   score=0
   for f in samples:
    s.frame_set(f);bpy.context.view_layer.update();p,rot,le,ap,t=pose(r,f,a)
    for local in [(-.034,.142,.020),(.034,.142,.020),(0,.146,-.020)]:score+=int(hit_target(p,heads[r['subject']].matrix_world@Vector(local),r['subject'])[0])
   if score>scoremax:scoremax=score;best=a
   if score==len(samples)*3:break
  r['angle']=best;fixes.append(dict(shot=r['id'],subject=r['subject'],angle=best,visible=scoremax,total=len(samples)*3))
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update()
  if r['id']==13:
   foot=bpy.data.objects['桃子_踩铃低沿接触目标'].matrix_world.translation;t=foot.copy();p=t+Vector((.55,-.75,.28));rot=(t-p).to_track_quat('-Z','Y').to_euler();le=55;ap=8;focus=t
  elif r['origin']==11 or r['kind']=='reaction_ab':
   t=(H('男生A')+H('男生B'))*.5;p=t+Vector((0,-1.75,.12));rot=(t-p).to_track_quat('-Z','Y').to_euler();le=60;ap=8;focus=t+Vector((0,-.10,.01))
  else:
   p,rot,le,ap,t=pose(r,f,r['angle']);focus=heads[r['subject']].matrix_world@Vector((0,.135,.010 if r['kind']!='eyes' else .020))
  cam.location=p;cam.rotation_euler=rot;fo.location=focus;cam.data.lens=le;cam.data.dof.aperture_fstop=ap;key(cam,f);key(fo,f,('location',));cam.data.keyframe_insert(data_path='lens',frame=f)
 lin(cam);lin(fo);r['lens']=le;r['fstop']=ap
# The mid-height boundary lines are only outlines and should not stripe the pupils.
removed=[]
for o in bpy.data.objects:
 if '护花铜铃' in o.name and '_环' in o.name and o.type=='CURVE':
  if .80<o.location.z<1.28:o.hide_render=True;removed.append(o.name)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.eevee.taa_render_samples=48;s.render.resolution_percentage=100;s['制作状态']='情感摄影重拍v02，逐镜截图及面朝/遮挡复查'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v02.blend'),relative_remap=False)
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'第二轮面部修正.json').write_text(json.dumps(dict(faces=fixes,hidden_mid_rings=removed,focus='实际脸面/眼睛，不在头部内部'),ensure_ascii=False,indent=2),encoding='utf-8');print('V02_SAVED',flush=True)
# Re-render every camera, including retained action coverage, so each final setup has actual screenshots.
dst=P/'逐机位截图_v02';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50;s.eevee.taa_render_samples=24;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for r in rows:
 fs=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]))
 if r['kind']=='orbit':fs=sorted(set(fs+[r['start']+round((r['end']-r['start'])*k/12) for k in range(13)]))
 for f in fs:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
 print('V02_SCREENSHOT',r['id'],flush=True)
