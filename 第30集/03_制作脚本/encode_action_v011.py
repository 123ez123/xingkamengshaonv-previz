import bpy
from pathlib import Path
R=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.render.resolution_x=384;s.render.resolution_y=216;s.render.resolution_percentage=100;s.render.fps=24;s.view_settings.view_transform='Standard';s.render.engine='BLENDER_WORKBENCH';s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='MEDIUM';s.render.ffmpeg.ffmpeg_preset='GOOD';s.render.filepath=str(R/'05_内部审核/E30_v011_节奏检查_无声.mp4')
ed=s.sequence_editor_create();cursor=1
for name,total in [('30-1_精灵世界',812),('30-2_操场夜',2854)]:
 d=R/'05_内部审核/v011_连续帧'/name;assert (d/'00001.png').exists()
 strip=ed.strips.new_image(name,str(d/'00001.png'),channel=1,frame_start=cursor);last='00001.png'
 for f in range(2,total+1):
  current=f'{f:05d}.png'
  if (d/current).exists():last=current
  strip.elements.append(last)
 strip.frame_final_duration=total;cursor+=total
s.frame_start=1;s.frame_end=cursor-1;s.render.use_sequencer=True;s.frame_start=813;s.frame_end=1094;s.render.filepath=str(R/'05_内部审核/E30_v011_开场交锋复查.mp4');bpy.ops.render.render(animation=True);print('ACTION_SECONDS',(s.frame_end-s.frame_start+1)/24)


