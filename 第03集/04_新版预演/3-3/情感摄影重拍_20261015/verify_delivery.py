import bpy,json,wave,io,hashlib
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;file=P/'第03集_3-3_情感摄影重拍_v06.blend';bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps,s.frame_current)==(1,4326,24,1)
assert s.render.engine=='BLENDER_EEVEE'
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
sounds=[q for q in s.sequence_editor.strips if q.type=='SOUND'];assert len(sounds)==100
for q in sounds:
 assert not q.mute and q.sound.packed_file and q.sound.filepath.startswith('//') and Path(bpy.path.abspath(q.sound.filepath)).exists()
 with wave.open(io.BytesIO(bytes(q.sound.packed_file.data)),'rb') as w:assert w.getnframes()>0
assert sum(bool(m.camera) for m in s.timeline_markers)==91;assert not bpy.data.libraries
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));r=rows[-1];cam=bpy.data.objects[r['camera']];checks=[]
for f in range(r['start'],r['end']+1):
 s.frame_set(f);bpy.context.view_layer.update()
 for n in ['桃子','严诺一']:
  hd=bpy.data.objects[n+'_头部朝向'];pt=hd.matrix_world@Vector((0,.131,.020));q=world_to_camera_view(s,cam,pt);dot=(hd.matrix_world.to_quaternion()@Vector((0,1,0))).normalized().dot((cam.location-pt).normalized());assert .03<q.x<.97 and .03<q.y<.97 and q.z>0 and dot>.6,(f,n,list(q),dot)
  if f in [r['start'],(r['start']+r['end'])//2,r['end']]:checks.append(dict(frame=f,actor=n,front_cosine=dot,projection=list(q)))
result=dict(file=file.name,reopened=True,frames=4326,fps=24,seconds=180.25,shots=91,packed_sounds=100,libraries=0,resolution=[1280,720,100],engine='BLENDER_EEVEE',phone_reaction_checks=checks,screenshots=len(list((P/'逐机位截图_最终').glob('*.jpg'))),sha256=hashlib.sha256(file.read_bytes()).hexdigest())
(P/'最终重开与交付核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('FINAL_DELIVERY_REOPEN_OK',flush=True)
