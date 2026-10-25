import bpy,json,time,sys
from pathlib import Path
P=Path(__file__).resolve().parent
patch='--patch05' in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(P/('第03集_3-1_Seedance参考预演_重做_v05.blend' if patch else '第03集_3-1_Seedance参考预演_重做_v04.blend'))))
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=85;s.render.use_sequencer=False
s.render.fps=24;s.frame_step=1;s.render.use_file_extension=True
sh=s.display.shading;sh.light='STUDIO';sh.studiolight_rotate_z=.3;sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.2
folder='内部粗剪帧_v05' if patch else '内部粗剪帧_v04'
sh.background_type='WORLD';s.display.render_aa='8';s.render.filepath=str(P/folder/'f_')
(P/folder).mkdir(exist_ok=True)
if patch:s.frame_start=313;s.frame_end=384
t=time.time();bpy.ops.render.render(animation=True)
(P/('粗剪v05更新记录.json' if patch else '粗剪生成记录.json')).write_text(json.dumps({'source':'第03集_3-1_Seedance参考预演_重做_v05.blend' if patch else '第03集_3-1_Seedance参考预演_重做_v04.blend','frames_rendered':[s.frame_start,s.frame_end],'unchanged_frames_reused_from':'v04' if patch else None,'fps':24,'resolution':[480,270],'engine':'Workbench','seconds_render':time.time()-t,'limits':'内部真实速度粗剪；无真实景深，景深另用Eevee关键帧核对；未作为最终视频交付或Seedance试生成'},ensure_ascii=False,indent=2),encoding='utf-8')
