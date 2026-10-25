import bpy,json,time
from pathlib import Path
P=Path(__file__).resolve().parent;f=sorted(P.glob('*情感摄影重拍_v*.blend'))[-1];bpy.ops.wm.open_mainfile(filepath=str(f));s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.use_sequencer=False;s.frame_step=1
sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.display.render_aa='8'
for o in bpy.data.objects:
 if o.get('Workbench内部粗剪隐藏'):o.hide_render=True
dst=P/'带声粗剪帧';dst.mkdir(exist_ok=True);s.render.filepath=str(dst/'f_');a=time.time();bpy.ops.render.render(animation=True)
(P/'粗剪渲染记录.json').write_text(json.dumps(dict(source=f.name,frames=[1,s.frame_end],fps=24,resolution=[640,360],engine='Workbench',seconds=time.time()-a,limitations='内部调度节奏与机位检查，Eevee景深/透明罩面见工程及逐机位截图'),ensure_ascii=False,indent=2),encoding='utf-8');print('MOVIE_FRAMES_READY',flush=True)
