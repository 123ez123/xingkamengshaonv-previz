import bpy,json
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v06.blend'));s=bpy.context.scene
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));s.render.use_sequencer=False
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=384;s.render.resolution_y=216;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=83
d=s.display.shading;d.light='STUDIO';d.color_type='MATERIAL';d.show_shadows=False;d.show_cavity=False;d.background_type='VIEWPORT';d.background_color=(.007,.009,.014);s.display.render_aa='FXAA'
dst=REVIEW/'歌舞至幕墙叠化源';dst.mkdir(exist_ok=True)
for col in s.collection.children:col.hide_render=col.name[:2] not in {'01','02','03','07'}
for f in range(rows[40]['start'],rows[40]['start']+12):
    s.frame_set(f);s.camera=bpy.data.objects[rows[30]['camera']];s.render.filepath=str(dst/('d_%05d.jpg'%f));bpy.ops.render.render(write_still=True)
for col in s.collection.children:col.hide_render=False
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=960;s.render.resolution_y=540
for name,f,filename in [('MASTER_操场俯视',1,'操场_战斗站位俯视.jpg'),('MASTER_操场总览',rows[30]['start'],'操场_表演站位总览.jpg'),('MASTER_步行街',rows[42]['start'],'步行街_场景总览.jpg')]:
    s.frame_set(f);s.camera=bpy.data.objects[name];s.render.filepath=str(REVIEW/filename);bpy.ops.render.render(write_still=True)
print('SUPPLEMENT_RENDER_DONE',flush=True)
