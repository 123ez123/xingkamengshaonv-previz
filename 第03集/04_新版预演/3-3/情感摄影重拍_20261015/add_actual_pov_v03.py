import bpy,json,math,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v02.blend'));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));N=s.frame_end
heads={n:bpy.data.objects[n+'_头部朝向'] for n in ['桃子','严诺一','男生C','男生A','男生B','水仙花精灵','风铃草精灵','欧阳雪','粉桃','紫珞','冰果']}
tree=ast.parse((P/'rebuild_cameras.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[q for q in tree.body if isinstance(q,ast.FunctionDef) and q.name in ['key','lin','ease','H','F','side','ignore','hit_target','pose']],type_ignores=[]),'<shared>','exec'))
# A resting cheek faces sideways on the shoulder; do not bury the speaking face in the other torso.
for f in range(2698,3409):
 s.frame_set(f);hd=heads['严诺一'];weight=ease((f-2698)/37)*(1-ease((f-3360)/48));hd.rotation_euler.z+=math.radians(30)*weight;key(hd,f,('rotation_euler',))
lin(heads['严诺一'])
reframed=[]
for r in rows:
 if r['kind'] not in ['cu','ecu','eyes'] or not(2698<=r['start']<=3408):continue
 cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object
 def adjusted(f,a):
  p,rot,le,ap,t=pose(r,f,a)
  if r['subject']=='桃子' and 2735<=f<=3359:p.z+=.12;rot=(t-p).to_track_quat('-Z','Y').to_euler()
  return p,rot,le,ap,t
 samples=sorted(set(r['start']+round((r['end']-r['start'])*k/10) for k in range(11)));pref=r.get('angle',30);best=pref;bestscore=-1
 for a in [pref]+sorted([-75,-60,-45,-30,-15,0,15,30,45,60,75],key=lambda x:abs(x-pref)):
  score=0
  for f in samples:
   s.frame_set(f);bpy.context.view_layer.update();p,rot,le,ap,t=adjusted(f,a)
   for local in [(-.034,.142,.02),(.034,.142,.02),(0,.146,-.02)]:score+=int(hit_target(p,heads[r['subject']].matrix_world@Vector(local),r['subject'])[0])
  if score>bestscore:bestscore=score;best=a
  if score==len(samples)*3:break
 r['angle']=best
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update();p,rot,le,ap,t=adjusted(f,best);cam.location=p;cam.rotation_euler=rot;fo.location=heads[r['subject']].matrix_world@Vector((0,.135,.020));key(cam,f);key(fo,f,('location',))
 lin(cam);lin(fo);reframed.append(dict(shot=r['id'],angle=best,visible=bestscore,total=len(samples)*3))
targets={14:('男生C','桃子','pov','男C眼位仰看：我熬夜刻苦，失控近景'),15:('桃子','男生C','pov','桃子眼位俯看：C听见努力融入却仍惊恐'),16:('男生C','桃子','pov','男C主观：而你们呢，桃子指责大特写'),30:('严诺一','桃子','pov','诺一眼位：桃子控诉被抛弃'),33:('桃子','严诺一','pov','桃子眼位：诺一要求认真看着她'),51:('桃子','严诺一','pov','桃子眼位：诺一受伤仍解释'),52:('严诺一','桃子','pov','诺一眼位：桃子仍越陷越深'),59:('严诺一','桃子','pov_eyes','诺一主观眼部特写：桃子瞳孔中的黑雾')}
changed=[r['id'] for r in rows if 2698<=r['start']<=3408]
for r in rows:
 if r['id'] not in targets:continue
 observer,subject,kind,title=targets[r['id']]
 # Protect against changing the wrong story beat if the cut list changes.
 expected={14:13,15:13,16:14,30:24,33:25,51:41,52:41,59:45}
 assert r['origin']==expected[r['id']],(r['id'],r['origin'])
 r.update(kind=kind,subject=subject,observer=observer,title=title,motive=title,view=observer+'实际眼位')
 cam=bpy.data.objects[r['camera']];cam.name='CAM_%02d_%s'%(r['id'],title);r['camera']=cam.name;fo=cam.data.dof.focus_object
 for f in range(r['start'],r['end']+1):
  s.frame_set(f);bpy.context.view_layer.update();u=(f-r['start'])/max(1,r['end']-r['start']);t=heads[subject].matrix_world@Vector((0,.135,.020))
  eye=heads[observer].matrix_world@Vector((0,.135,.020));toward=(t-eye).normalized();p=eye+toward*.10
  height=.110 if kind=='pov_eyes' else (.35 if r['id']==16 else .44-.035*ease(u));le=(t-p).length*20.25/height
  aim=t if kind=='pov_eyes' else t-Vector((0,0,.015))
  cam.location=p;cam.rotation_euler=(aim-p).to_track_quat('-Z','Y').to_euler();cam.data.lens=le;cam.data.dof.aperture_fstop=5.6;fo.location=t;key(cam,f);key(fo,f,('location',));cam.data.keyframe_insert(data_path='lens',frame=f)
 lin(cam);lin(fo);r['lens']=le;r['fstop']=5.6;cam['视角']=r['view'];cam['情绪意图']=title
 for m in s.timeline_markers:
  if m.camera==cam:m.name='%02d_%s'%(r['id'],title)
 changed.append(r['id'])
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100;s.eevee.taa_render_samples=48;s['制作状态']='情感摄影重拍v03：主观眼位、脸部近景/大特写、360度拥抱；最终截图与声音复查'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v03.blend'),relative_remap=False);(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'实际眼位改镜.json').write_text(json.dumps(changed),encoding='utf-8');(P/'拥抱面朝与露脸修正.json').write_text(json.dumps(reframed,ensure_ascii=False,indent=2),encoding='utf-8');print('ACTUAL_POV_SAVED',flush=True)
dst=P/'逐机位截图_v02';s.render.resolution_percentage=50;s.eevee.taa_render_samples=32;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for r in rows:
 if r['id'] not in changed:continue
 fs=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]))
 if r['kind']=='orbit':fs=sorted(set(fs+[r['start']+round((r['end']-r['start'])*k/12) for k in range(13)]))
 for f in fs:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
print('ACTUAL_POV_SCREENSHOTS_READY',flush=True)
