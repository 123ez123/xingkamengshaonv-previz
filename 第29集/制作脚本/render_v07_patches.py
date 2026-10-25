import bpy,json
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v07.blend'));s=bpy.context.scene
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));changed=[r for r in rows if r['id'] in [29,32,35,39]]
s.render.use_sequencer=False;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=384;s.render.resolution_y=216;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=83
d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.4;d.color_type='MATERIAL';d.show_shadows=False;d.show_cavity=False;d.show_specular_highlight=False;d.background_type='VIEWPORT';d.background_color=(.007,.009,.014);s.display.render_aa='FXAA'
for col in s.collection.children:col.hide_render=col.name[:2] not in {'01','02','03','07'}
count=0
for r in changed:
    for f in range(r['start'],r['end']+1):
        if f%2==0 and f not in [r['start'],r['end']]:continue
        s.frame_set(f);s.render.filepath=str(REVIEW/'完整粗剪帧_v06'/('f_%05d.jpg'%f));bpy.ops.render.render(write_still=True);count+=1
dst=REVIEW/'v07四镜补充';dst.mkdir(exist_ok=True);s.render.resolution_x=640;s.render.resolution_y=360;d.show_shadows=True;d.show_cavity=True;d.cavity_type='WORLD'
for r in changed:
    for f in [r['start'],(r['start']+r['end'])//2,r['end']]:
        s.frame_set(f);s.render.filepath=str(dst/('WB_%02d_%05d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
for col in s.collection.children:col.hide_render=False
s.render.engine='BLENDER_EEVEE';s.render.resolution_x=960;s.render.resolution_y=540
for r in changed:
    f=(r['start']+r['end'])//2;s.frame_set(f);s.render.filepath=str(dst/('Eevee_%02d_%05d.jpg'%(r['id'],f)));bpy.ops.render.render(write_still=True)
print('V07_PATCH_RENDER_DONE',count,flush=True)
