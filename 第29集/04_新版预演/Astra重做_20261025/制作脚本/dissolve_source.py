import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene;shots=json.loads((R/'镜头表_交付.json').read_text(encoding='utf8'))
cam=bpy.data.objects[next(x['相机'] for x in shots if x['镜号']=='044')]
# Rendering itself reevaluates camera-bound markers. Remove them in this temporary
# in-memory scene only, so the outgoing camera remains active during its handle.
for m in list(s.timeline_markers):
 if m.camera:s.timeline_markers.remove(m)
s.camera=cam;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
p=R/'审核/叠化舞台续拍_已核';p.mkdir(exist_ok=True)
for f in range(3961,3973):s.frame_set(f);s.camera=cam;s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
(p/'来源.json').write_text(json.dumps({'blend':bpy.data.filepath,'camera':cam.name,'frames':[3961,3972],'original_project_changed':False},ensure_ascii=False,indent=2),encoding='utf8')
print('DISSOLVE_HANDLE_DONE')
