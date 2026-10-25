import bpy,json
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v13.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v13.json').read_text(encoding='utf-8'));a=next(r for r in rows if r['source_shot']==41)['start'];cam=bpy.data.objects[next(r for r in rows if r['source_shot']==31)['camera']]
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
s.render.use_sequencer=False;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.display.render_aa='FXAA'
d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.4;d.color_type='MATERIAL';d.show_shadows=False;d.show_cavity=False;d.show_specular_highlight=False;d.background_type='VIEWPORT';d.background_color=(.007,.009,.014)
for col in s.collection.children:col.hide_render=col.name[:2] not in {'01','02','03','07'}
dest=REV/'v13_叠化舞台源';dest.mkdir(exist_ok=True)
for f in range(a,a+24):
    s.frame_set(f);s.camera=cam;s.render.filepath=str(dest/('d_%05d.jpg'%f));bpy.ops.render.render(write_still=True)
print('TRANSITION_RENDERED',a,a+23,cam.name,flush=True)
