import bpy,json,sys,wave,io,hashlib,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
version=args[0] if args else 'v04';file=OUT/('第29集_电影白模预演_%s.blend'%version)
bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'))
projections=[];occlusions=[];back=[];checks=[];mismatch=[]
for r in rows:
    cam=bpy.data.objects[r['camera']]
    markers=[m for m in s.timeline_markers if m.frame==r['start'] and m.camera==cam]
    if not markers:mismatch.append(r['id'])
    who=r['subject']
    if r['style']=='street_cry':who='路人01'
    if r['style'] in ['pets_worry','pet_idea']:who='粉桃'
    hd=bpy.data.objects.get(who+'_头部朝向')
    if hd is None or r['style'] not in ['close','ground','call','street_cry','pets_worry','pet_idea']:continue
    height=bpy.data.objects[who+'_整体移动'].get('身高米',1.6)
    localface=Vector((0,-height*.106,height*.01)) if height>.3 else Vector((0,-.043,.01))
    frames=sorted(set([r['start'],(r['start']+r['end'])//2,r['end']]+list(range(r['start'],r['end']+1,6))))
    for f in frames:
        s.frame_set(f);bpy.context.view_layer.update();p=hd.matrix_world@localface
        q=world_to_camera_view(s,cam,p);front=hd.matrix_world.to_quaternion()@Vector((0,-1,0));dot=front.normalized().dot((cam.matrix_world.translation-p).normalized())
        if not(.04<q.x<.96 and .06<q.y<.94 and q.z>0):projections.append([r['id'],f,who,list(q)])
        if dot<.15:back.append([r['id'],f,who,dot])
        if f in [r['start'],(r['start']+r['end'])//2,r['end']]:
            origin=cam.matrix_world.translation;direction=p-origin
            hit,point,normal,index,obj,matrix=s.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,direction.normalized(),distance=direction.length+.05)
            if hit and not any(obj.name.startswith(who+x) for x in ['_头','_脸','_眼','_鼻']):occlusions.append([r['id'],f,who,obj.name])
            checks.append(dict(shot=r['id'],frame=f,who=who,face_projection=list(q),front_cosine=dot,first_hit=obj.name if hit else None))
sounds=[]
for q in s.sequence_editor.strips:
    if q.type!='SOUND':continue
    valid=False
    if q.sound.packed_file:
        with wave.open(io.BytesIO(bytes(q.sound.packed_file.data)),'rb') as w:valid=w.getnframes()>0
    sounds.append(dict(name=q.name,packed=bool(q.sound.packed_file),wav_readable=valid,muted=q.mute,path=q.sound.filepath,path_exists=Path(bpy.path.abspath(q.sound.filepath)).is_file(),start=q.frame_start,end=q.frame_final_end))
pet_contact=[]
for f in [rows[80]['start'],rows[80]['end'],rows[82]['end']]:
    s.frame_set(f);bpy.context.view_layer.update();pts={}
    for who in ['粉桃','冰果','紫珞']:
        root=bpy.data.objects[who+'_整体移动'];pts[who]=root.matrix_world@Vector((0,-.065,.15))
    pet_contact.append(dict(frame=f,forehead_points={k:list(v) for k,v in pts.items()},max_distance=max((a-b).length for a in pts.values() for b in pts.values())))
out=dict(version=version,reopened=True,file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
    frames=[s.frame_start,s.frame_end],fps=s.render.fps,fps_base=s.render.fps_base,seconds=(s.frame_end-s.frame_start+1)/(s.render.fps/s.render.fps_base),
    shot_count=len(rows),camera_markers=sum(bool(m.camera) for m in s.timeline_markers),marker_mismatch=mismatch,
    libraries=[l.filepath for l in bpy.data.libraries],sounds=sounds,packed_images=[x.name for x in bpy.data.images if x.packed_file],
    fonts=[dict(name=x.name,packed=bool(x.packed_file),filepath=x.filepath) for x in bpy.data.fonts if x.name!='Bfont'],
    face_projection_candidates=projections,face_back_candidates=back,face_occlusion_candidates=occlusions,face_sample_checks=checks,
    pet_forehead_contact=pet_contact,scope='仅指定近景面部每6帧投影/朝向、起中末首条射线；技术候选不是全像素/导演验收；未Seedance生成')
(OUT/('技术核验_%s.json'%version)).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('AUDIT_DONE',version,'PROJECTION',len(projections),'BACK',len(back),'OCCLUSION',len(occlusions),'SOUNDS',len(sounds),flush=True)
for issue in occlusions:print('OCCLUSION',issue[0],issue[1],repr(issue[3]),flush=True)
