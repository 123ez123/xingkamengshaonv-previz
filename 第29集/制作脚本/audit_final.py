import bpy,json,sys,hashlib,wave,io,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';args=sys.argv[sys.argv.index('--')+1:];ver=args[0]
file=OUT/('第29集_电影白模预演_'+ver+'.blend');bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/('镜头表_'+ver+'.json')).read_text(encoding='utf-8'));issues=[];samples=[];warnings=[]
assert rows[0]['start']==1 and rows[-1]['end']==s.frame_end
assert all(a['end']+1==b['start'] for a,b in zip(rows,rows[1:]))
assert sum(bool(m.camera) for m in s.timeline_markers)==len(rows)
for r in rows:
    cam=bpy.data.objects[r['camera']];who=r.get('subject','');hd=bpy.data.objects.get(who+'_头部朝向')
    if hd is None or r['style'] not in ['close','call']:continue
    h=bpy.data.objects[who+'_整体移动'].get('身高米',1.6);local=Vector((0,-h*.106,h*.01)) if h>.3 else Vector((0,-.043,.01))
    for f in sorted(set(list(range(r['start'],r['end']+1,6))+[r['end']])):
        s.frame_set(f);bpy.context.view_layer.update();face=hd.matrix_world@local;q=world_to_camera_view(s,cam,face);front=hd.matrix_world.to_quaternion()@Vector((0,-1,0));dot=front.dot((cam.matrix_world.translation-face).normalized())
        if not(.06<q.x<.94 and .08<q.y<.92 and q.z>0):issues.append(dict(kind='face_frame',shot=r['id'],source=r['source_shot'],frame=f,who=who,q=list(q)))
        if dot<.10:warnings.append(dict(kind='face_side_or_back',shot=r['id'],source=r['source_shot'],frame=f,who=who,dot=dot))
        if f in [r['start'],r['end']] or f==min(range(r['start'],r['end']+1,6),key=lambda x:abs(x-(r['start']+r['end'])/2)):
            origin=cam.matrix_world.translation;v=face-origin;hit,p,n,idx,obj,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,v.normalized(),distance=v.length+.03)
            blocked=hit and not any(obj.name.startswith(who+x) for x in ['_头','_脸','_眼','_鼻'])
            if blocked:issues.append(dict(kind='face_occlusion',shot=r['id'],source=r['source_shot'],frame=f,who=who,hit=obj.name))
            samples.append(dict(shot=r['id'],source=r['source_shot'],frame=f,who=who,q=list(q),front_cos=dot,first_hit=obj.name if hit else None))
sounds=[]
for strip in s.sequence_editor.strips:
    if strip.type!='SOUND':continue
    sound=strip.sound;assert sound.packed_file,strip.name
    with wave.open(io.BytesIO(bytes(sound.packed_file.data)),'rb') as w:duration=w.getnframes()/w.getframerate();assert duration>0
    sounds.append(dict(name=strip.name,start=strip.frame_final_start,end=strip.frame_final_end,volume=strip.volume,muted=strip.mute,packed=True,seconds=duration))
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'));scale=[]
for who,a in params.items():
    rr=bpy.data.objects[who+'_整体移动'];assert abs(rr['身高米']-a['h'])<1e-6
    z=[]
    for f in [1,198,1000,2400,3200,5000,6240,6700,s.frame_end]:s.frame_set(f);z.append(float(rr.location.z))
    if a['kind']=='fairy':assert all(abs(x-.3)<.0001 for x in z),(who,z)
    scale.append(dict(who=who,declared_height=rr['身高米'],root_z_samples=z))
contact=[]
contact_rows=[r for r in rows if r['source_shot'] in [81,83]]
for f in [contact_rows[0]['start'],contact_rows[0]['end'],contact_rows[-1]['start']]:
    s.frame_set(f);bpy.context.view_layer.update();pts=[bpy.data.objects[w+'_整体移动'].matrix_world@Vector((0,-.065,.15)) for w in ['粉桃','冰果','紫珞']];contact.append(dict(frame=f,max_distance=max((a-b).length for a in pts for b in pts)))
out=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),reopened=True,fps=s.render.fps,frames=s.frame_end,seconds=s.frame_end/24,camera_count=len(rows),contiguous=True,ordinary_notes=[dict(frame=m.frame,name=m.name) for m in s.timeline_markers if not m.camera],libraries=[l.filepath for l in bpy.data.libraries],packed_images=[x.name for x in bpy.data.images if x.packed_file],sounds=sounds,scale=scale,contact=contact,issues=issues,side_back_warnings=warnings,face_samples=samples,scope='近景每6帧投影/前向，起中末附近首条射线；不代表导演或全像素审核')
(OUT/('最终技术核验_'+ver+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_AUDIT',ver,'ISSUES',len(issues),'SIDE_BACK',len(warnings),'SOUNDS',len(sounds),flush=True)
for x in issues[:30]:print(x,flush=True)
