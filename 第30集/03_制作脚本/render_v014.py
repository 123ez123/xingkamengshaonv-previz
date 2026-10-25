import bpy,json,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单_v014.json').read_text(encoding='utf-8'));mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'samples'
if mode=='samples':
 d=R/'05_内部审核/v014_代表帧';d.mkdir(exist_ok=True)
 for sh in shots:
  s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;s.render.resolution_percentage=67;s.render.use_sequencer=False
  for label,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
   s.frame_set(f);s.render.filepath=str(d/(sh['镜号']+'_'+label+'.png'));bpy.ops.render.render(write_still=True)
else:
 d=R/'05_内部审核/v014_连续帧';d.mkdir(exist_ok=True)
 for s in bpy.data.scenes:
  bpy.context.window.scene=s;s.render.resolution_percentage=50;s.render.use_sequencer=False;dd=d/s.name;dd.mkdir(exist_ok=True)
  for f in range(1,s.frame_end+1):
   full=s.name.startswith('30-2') and (f<=1154 or f>=2747)
   if not full and f%2==0:continue
   s.frame_set(f);s.render.filepath=str(dd/f'{f:05d}.png');bpy.ops.render.render(write_still=True)
 print('RENDER_COMPLETE')
