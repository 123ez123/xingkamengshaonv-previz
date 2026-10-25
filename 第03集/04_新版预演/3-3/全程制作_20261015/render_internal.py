import bpy,json,time
from pathlib import Path
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_Seedance参考预演_最终_v05.blend'));s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=85;s.render.use_sequencer=False;s.frame_step=1
sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.display.render_aa='8'
for o in bpy.data.objects:
    if o.get('Workbench内部粗剪隐藏'):o.hide_render=True
dst=P/'内部粗剪帧_v05';dst.mkdir(exist_ok=True);s.render.filepath=str(dst/'f_');start=time.time()
bpy.ops.render.render(animation=True)
(P/'内部粗剪生成记录.json').write_text(json.dumps(dict(source='第03集_3-3_Seedance参考预演_最终_v05.blend',frames=[s.frame_start,s.frame_end],fps=24,resolution=[480,270],engine='Workbench',seconds_render=time.time()-start,limitations='内部节奏审核；真实景深与透明钟形表面见Eevee工程，不作为正式Seedance参考导出'),ensure_ascii=False,indent=2),encoding='utf-8')
