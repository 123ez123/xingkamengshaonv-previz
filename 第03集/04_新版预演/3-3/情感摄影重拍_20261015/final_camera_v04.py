import bpy,json,math,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v03.blend'));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'))
heads={n:bpy.data.objects[n+'_头部朝向'] for n in ['桃子','严诺一','男生A','男生B','男生C']}
tree=ast.parse((P/'rebuild_cameras.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in ['key','lin','ease','H','F','side','pose']],type_ignores=[]),'<shared>','exec'))
hidden=[]
for o in bpy.data.objects:
 if '护花铜铃' in o.name and '_环' in o.name and o.type=='CURVE':
  points=[p.co.z for sp in o.data.splines for p in sp.points]
  if points and .80<sum(points)/len(points)<1.30:o.hide_render=True;hidden.append(o.name)
for r in rows:
 if r['id'] not in [9,19,44]:continue
 cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update()
  if r['id']==9:
   t=(H('男生A')+H('男生B')+H('男生C'))/3;p=Vector((5.45,5.80,1.25));le=30;ap=8;focus=t
  elif r['id']==19:
   p=Vector((5.7,6.10,1.55));t=H('桃子');focus=heads['桃子'].matrix_world@Vector((0,.135,.015));le=(t-p).length*20.25/.60;ap=5.6
  else:
   p,rot,le,ap,t=pose(r,f,30);focus=heads['桃子'].matrix_world@Vector((0,.135,.015));r['angle']=30
  cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=le;cam.data.dof.aperture_fstop=ap;fo.location=focus;key(cam,f);key(fo,f,('location',));cam.data.keyframe_insert(data_path='lens',frame=f)
 lin(cam);lin(fo);r['lens']=le;r['fstop']=ap
 if r['id']==9:r['title']='铜铃撞击：受困三人的压迫反应';r['motive']=r['title'];r['view']='受困男生'
 elif r['id']==19:r['title']='桃子被呼声打断，循声音回头';r['motive']=r['title'];r['view']='桃子'
 cam['情绪意图']=r['title']
 for m in s.timeline_markers:
  if m.camera==cam:m.name='%02d_%s'%(r['id'],r['title'])
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=48;s.render.image_settings.file_format='PNG'
s['制作状态']='3-3情感摄影重拍最终v04；91镜；真实眼位反打/脸部近景与眼部大特写/接触后360环绕；配音保留'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v04.blend'),relative_remap=False)
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'截图检查后最终修正.json').write_text(json.dumps(dict(changed_cameras=[9,19,44],hidden_eye_height_outline_rings=hidden,reason='实际截图发现灰墙空画、主脸擦边、翅膀侵入、眼高环线；不是只查头中心'),ensure_ascii=False,indent=2),encoding='utf-8');print('FINAL_V04_SAVED',flush=True)
dst=P/'逐机位截图_最终';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50;s.eevee.taa_render_samples=32;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for r in rows:
 fs=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]))
 if r['kind']=='orbit':fs=sorted(set(fs+[r['start']+round((r['end']-r['start'])*k/12) for k in range(13)]))
 for f in fs:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
 print('FINAL_SCREENSHOT',r['id'],flush=True)
print('ALL_FINAL_SCREENSHOTS_DONE',flush=True)
