import bpy,json,math,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v05.blend'));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));N=s.frame_end
names=['桃子','严诺一','男生C','粉桃','紫珞'];heads={n:bpy.data.objects[n+'_头部朝向'] for n in names};roots={n:bpy.data.objects[n+'_整体移动'] for n in names}
tree=ast.parse((P/'rebuild_cameras.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in ['key','lin','ease','H','F','side','pose']],type_ignores=[]),'<shared>','exec'))
for f in range(2690,2907):
 s.frame_set(f);fox=roots['粉桃'];fox.location.z+=.38*ease((f-2690)/20)*(1-ease((f-2866)/40));key(fox,f,('location',))
lin(roots['粉桃'])
# At the phone threat the listener must turn to the actual speaker, rather than continuing to stare at Peach.
for f in range(4194,N+1):
 s.frame_set(f);bpy.context.view_layer.update();u=ease((f-4194)/36);root=roots['严诺一'];v=roots['男生C'].location-root.location;wanted=math.atan2(-v.x,v.y);old=root.rotation_euler.z;diff=math.atan2(math.sin(wanted-old),math.cos(wanted-old));root.rotation_euler.z=old+diff*u;key(root,f,('rotation_euler',));bpy.context.view_layer.update()
 for n in ['桃子','粉桃','紫珞']:
  hd=heads[n];direction=roots['男生C'].matrix_world.translation-hd.matrix_world.translation;local=hd.parent.matrix_world.to_quaternion().inverted()@direction;angle=math.atan2(-local.x,local.y);old=hd.rotation_euler.z;diff=math.atan2(math.sin(angle-old),math.cos(angle-old));hd.rotation_euler.z=old+diff*u;key(hd,f,('rotation_euler',))
lin(roots['严诺一'])
for n in ['桃子','粉桃','紫珞']:lin(heads[n])
changed=list(range(67,73))+[80,81,83,85,91]
for r in rows:
 if r['id'] not in [67,80,81,83,85,91]:continue
 cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
 if r['id'] in [80,83,85]:r['kind']='ecu'
 if r['id']==80:r['title']='永远在你身边：诺一真心承诺大特写'
 if r['id']==81:r['kind']='relation';r['title']='托脸之后的双人肩部关系，诺一继续解释'
 if r['id']==83:r['title']='你已经没事了：诺一安定的眼神大特写'
 if r['id']==85:r['title']='认出自己伤害朋友：桃子愧疚大特写'
 if r['id']==91:r['kind']='phone_reaction';r['title']='两人循手机威胁转头，关系近景反应'
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update()
  if r['id'] in [81,91]:
   t=(H('桃子')+H('严诺一'))*.5-Vector((0,0,.035))
   if r['id']==81:
    axis=(H('桃子')-H('严诺一')).normalized();v=side(axis);p=t+v*1.65+axis*.60+Vector((0,0,.08));le=52;ap=6.3
   else:
    v=H('男生C')-t;v.z=0;v.normalize();p=t+v*1.60+side(v)*.18+Vector((0,0,.07));le=48;ap=6.3
   focus=t+(p-t).normalized()*.10
  else:
   a=46 if r['id']==67 else r.get('angle',58);p,rot,le,ap,t=pose(r,f,a);focus=heads[r['subject']].matrix_world@Vector((0,.135,.015))
  cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=le;cam.data.dof.aperture_fstop=ap;fo.location=focus;key(cam,f);key(fo,f,('location',));cam.data.keyframe_insert(data_path='lens',frame=f)
 lin(cam);lin(fo);r['lens']=le;r['fstop']=ap;r['motive']=r['title'];cam['情绪意图']=r['title']
 for m in s.timeline_markers:
  if m.camera==cam:m.name='%02d_%s'%(r['id'],r['title'])
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100;s.eevee.taa_render_samples=48;s['制作状态']='3-3情感摄影重拍最终v06：每机位截图修正，91镜/180.25秒/100打包声音，360完整环绕'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v06.blend'),relative_remap=False);(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'最后面朝与情绪层次修正.json').write_text(json.dumps(dict(shots=changed,pet='粉桃在冲入/环绕时上浮0.38m暂避面部，后回肩位；其他阶段不变',phone='诺一整体转向男C；桃子/粉桃/紫珞随威胁转头',coverage='承诺大特写—短双人关系—清澈眼睛反应—安定大特写，避免连续重复相同近景'),ensure_ascii=False,indent=2),encoding='utf-8');print('FINAL_V06_SAVED',flush=True)
s.render.resolution_percentage=50;s.eevee.taa_render_samples=32;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for r in rows:
 if r['id'] not in changed:continue
 fs=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]))
 if r['kind']=='orbit':fs=sorted(set(fs+[r['start']+round((r['end']-r['start'])*k/12) for k in range(13)]))
 for f in fs:s.frame_set(f);s.render.filepath=str(P/'逐机位截图_最终'/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
print('V06_SCREENSHOTS_READY',flush=True)
