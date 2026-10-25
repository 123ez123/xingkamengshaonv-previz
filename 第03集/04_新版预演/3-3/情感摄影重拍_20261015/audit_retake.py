import bpy,json,wave,io,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
files=sorted(P.glob('*情感摄影重拍_v*.blend'));file=files[-1]
bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));N=s.frame_end
heads={n:bpy.data.objects[n+'_头部朝向'] for n in ['桃子','严诺一','欧阳雪','男生A','男生B','男生C','水仙花精灵','风铃草精灵','粉桃','紫珞','冰果']};roots={n:bpy.data.objects[n+'_整体移动'] for n in heads}
door=bpy.data.objects['Open door leaf 2'];s.frame_set(1);d0=door.matrix_world.copy();door_delta=0;space=[];face=[];projections=[];forward=[];camera_body=[];last=None;turn=0;orbit=None;opening_markers=[]
def ray(p,t,n):
 d=t-p;u=d.normalized();origin=p.copy();left=d.length+.035;deps=bpy.context.evaluated_depsgraph_get()
 for i in range(12):
  hit,loc,no,idx,ob,ma=s.ray_cast(deps,origin,u,distance=left)
  if not hit:return False,None
  if '护花铜铃' in ob.name or '瞳孔黑雾' in ob.name:
   left-=(loc-origin).length+.002;origin=loc+u*.002;continue
  return ob.name.startswith(n+'_头') or ob.name.startswith(n+'_脸向') or ob.name.startswith(n+'_目光') or (n=='严诺一' and '脸部轻微伤痕' in ob.name),ob.name
 return False,'skip_limit'
ri=0;review=[]
for f in range(1,N+1):
 s.frame_set(f);bpy.context.view_layer.update()
 while ri+1<len(rows) and rows[ri+1]['start']<=f:ri+=1
 r=rows[ri];cam=bpy.data.objects[r['camera']];p=cam.matrix_world.translation
 door_delta=max(door_delta,max(abs(door.matrix_world[i][j]-d0[i][j]) for i in range(4) for j in range(4)))
 for n in ['男生A','男生B','男生C']:
  q=roots[n].location
  if not(6.25<=q.x<=7.85 and 4.4<=q.y<=6.85):space.append([f,n,list(q)])
 for n in ['桃子','水仙花精灵','风铃草精灵']:
  q=roots[n].location
  if not(2.3<=q.x<=6.55 and 2.4<=q.y<=5):space.append([f,n,list(q)])
 if r['kind'] in ['cu','ecu','eyes','pov','pov_eyes']:
  n=r['subject'];locals=[(-.034,.142,.020),(.034,.142,.020)]
  if r['kind'] not in ['eyes','pov_eyes']:locals+=[(0,.146,-.020)]
  for local in locals:
   target=heads[n].matrix_world@Vector(local);q=world_to_camera_view(s,cam,target)
   if not(.03<q.x<.97 and .03<q.y<.97 and q.z>0):projections.append([f,r['id'],n,list(q)])
   if f%6==0 or f in [r['start'],r['end'],(r['start']+r['end'])//2]:
    ok,block=ray(p,target,n)
    if not ok:face.append([f,r['id'],n,block])
  normal=(heads[n].matrix_world.to_quaternion()@Vector((0,1,0))).normalized();dot=normal.dot((p-heads[n].matrix_world.translation).normalized())
  if dot<.15:forward.append([f,r['id'],n,dot])
 if r['kind']=='orbit':
  centre=(heads['桃子'].matrix_world.translation+heads['严诺一'].matrix_world.translation)*.5
  a=math.atan2(p.y-centre.y,p.x-centre.x)
  if last is not None:turn+=math.atan2(math.sin(a-last),math.cos(a-last))
  last=a;orbit=r['id']
  for n in ['桃子','严诺一','水仙花精灵','风铃草精灵']:
   for part in ['头','躯干']:
    o=bpy.data.objects[n+'_'+part];q=o.matrix_world.inverted()@p
    if q.length<1.25:camera_body.append([f,n,part,q.length])
 if f in [r['start'],r['end'],(r['start']+r['end'])//2]:review.append(dict(shot=r['id'],frame=f,image=('%02d_%04d.jpg'%(r['id'],f))))
sounds=[]
for q in s.sequence_editor.strips:
 if q.type!='SOUND':continue
 with wave.open(io.BytesIO(bytes(q.sound.packed_file.data)),'rb') as w:valid=w.getnframes()>0
 sounds.append(dict(name=q.name,packed_valid=valid,relative=q.sound.filepath.startswith('//'),exists=Path(bpy.path.abspath(q.sound.filepath)).exists(),muted=q.mute))
result=dict(file=file.name,frames=N,fps=s.render.fps,seconds=N/s.render.fps,shots=len(rows),camera_markers=sum(bool(m.camera) for m in s.timeline_markers),ordinary_markers=[(m.name,m.frame) for m in s.timeline_markers if not m.camera],space_violations=space,rear_door_matrix_delta=door_delta,face_occlusion_candidates=face,eye_projection_candidates=projections,back_facing_candidates=forward,orbit_shot=orbit,orbit_degrees=math.degrees(turn),orbit_camera_inside_actor_candidates=camera_body,sounds=sounds,review_images=review,libraries=[x.filepath for x in bpy.data.libraries],scope='逐帧空间/眼部投影/面朝；近景每6帧及起中末射线；环绕逐帧转角及摄影机入体筛查。截图另行实际审核。')
(P/'重拍技术核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({k:len(v) if isinstance(v,list) else v for k,v in result.items() if k not in ['review_images','sounds','ordinary_markers']},ensure_ascii=False))
