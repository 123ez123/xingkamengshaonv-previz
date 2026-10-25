import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_情感摄影重拍_v04.blend'));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));r=rows[13];cam=bpy.data.objects[r['camera']];s.frame_set(686);s.camera=cam;s.render.resolution_percentage=50;s.eevee.taa_render_samples=32;s.render.image_settings.file_format='JPEG';dst=P/'透明罩景深试验';dst.mkdir(exist_ok=True)
for o in bpy.data.objects:
 if o.get('Workbench内部粗剪隐藏'):
  for m in o.data.materials:
   if m:m.use_backface_culling=True;print(o.name,m.name,m.surface_render_method,flush=True)
s.render.filepath=str(dst/'背面剔除.jpg');bpy.ops.render.render(write_still=True)
cam.data.dof.use_dof=False;s.render.filepath=str(dst/'关闭透明罩内镜头景深.jpg');bpy.ops.render.render(write_still=True)
