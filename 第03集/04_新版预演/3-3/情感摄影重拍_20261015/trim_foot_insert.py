import bpy,json,shutil
from pathlib import Path
P=Path(__file__).resolve().parent;file=P/'第03集_3-3_情感摄影重拍_v06.blend';bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));before=[r.copy() for r in rows[11:14]]
rows[11]['end']=649;rows[12]['start']=650;rows[12]['end']=662;rows[13]['start']=663
for r in rows[11:14]:
 r['seconds']=(r['end']-r['start']+1)/24
 for m in s.timeline_markers:
  if m.camera and m.camera.name==r['camera']:m.frame=r['start']
assert all(a['end']+1==b['start'] for a,b in zip(rows,rows[1:]))
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];bpy.ops.wm.save_as_mainfile(filepath=str(file),relative_remap=False);(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'最后踩铃切点修正.json').write_text(json.dumps(dict(before=before,after=rows[11:14],reason='连续抽帧发现旧踩沿插入前段空地较多，切点挪到脚真正落沿前后；不改动作/声音/总长/镜头数量'),ensure_ascii=False,indent=2),encoding='utf-8')
dst=P/'逐机位截图_最终';archive=P/'切点调整前截图';archive.mkdir(exist_ok=True)
for r in before:
 for f in [r['start'],(r['start']+r['end'])//2,r['end']]:
  path=dst/('%02d_%04d.jpg'%(r['id'],f))
  if path.exists():shutil.copy2(path,archive/path.name);path.unlink()
s.render.resolution_percentage=50;s.eevee.taa_render_samples=32;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
for r in rows[11:14]:
 for f in [r['start'],(r['start']+r['end'])//2,r['end']]:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.use_sequencer=False;s.display.render_aa='8';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD'
for o in bpy.data.objects:
 if o.get('Workbench内部粗剪隐藏'):o.hide_render=True
s.frame_start=635;s.frame_end=662;s.render.filepath=str(P/'带声粗剪帧/f_');bpy.ops.render.render(animation=True);print('FOOT_CUT_PATCH_READY',flush=True)
