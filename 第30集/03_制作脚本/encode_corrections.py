import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name='内部粗剪_12fps_正常时长';s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=384;s.render.resolution_y=216;s.render.resolution_percentage=100;s.render.fps=12;s.view_settings.view_transform='Standard';s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='MEDIUM';s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.filepath=str(R/'05_内部审核/E30_v009_内部粗剪_无声.mp4')
ed=s.sequence_editor_create();start=1
for name,expected in [('30-1_精灵世界',504),('30-2_操场夜',1980)]:
 d=R/'05_内部审核/v009_连续帧'/name;files=sorted(d.glob('*.png'));assert len(files)==expected,(name,len(files),expected)
 st=ed.strips.new_image(name,str(files[0]),channel=1,frame_start=start)
 for f in files[1:]:st.elements.append(f.name)
 st.frame_final_duration=len(files);start+=len(files)
s.frame_start=1;s.frame_end=start-1;s.render.use_sequencer=True
for label,a,b in [('散雾复查',54,70),('末段复查',186,207)]:
 s.frame_start=a*12+1;s.frame_end=b*12;s.render.filepath=str(R/('05_内部审核/E30_v009_'+label+'.mp4'));bpy.ops.render.render(animation=True)
print('ENCODED',s.render.filepath,'seconds',s.frame_end/12)






