import bpy,shutil,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];out=R/'05_内部审核/v007_连续帧'
shutil.copytree(R/'05_内部审核/v004_连续帧',out,dirs_exist_ok=True)
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;s.render.resolution_percentage=40
for f in range(144*24+1,s.frame_end+1,2):
 s.frame_set(f);s.render.filepath=str(out/s.name/f'{f:05d}.png');bpy.ops.render.render(write_still=True)
d=R/'05_内部审核/v007_代表帧';shutil.copytree(R/'05_内部审核/v006_代表帧',d,dirs_exist_ok=True)
for sh in json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8')):
 if sh['镜号'] not in ['02_37','02_38','02_39','02_40']:continue
 s.render.resolution_percentage=67
 for lab,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
  s.frame_set(f);s.render.filepath=str(d/(sh['镜号']+'_'+lab+'.png'));bpy.ops.render.render(write_still=True)
print('TAIL_RENDERED')
