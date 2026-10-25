import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'));d=R/'05_内部审核/v006_代表帧';d.mkdir(exist_ok=True)
for sh in shots:
 s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;s.render.resolution_percentage=67
 for lab,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
  s.frame_set(f);s.render.filepath=str(d/(sh['镜号']+'_'+lab+'.png'));bpy.ops.render.render(write_still=True)

