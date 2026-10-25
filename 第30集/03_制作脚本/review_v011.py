import bpy,json,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1];shots=json.loads((R/'00_项目交接/镜头清单_v011.json').read_text(encoding='utf-8'))
mode=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'samples'
if mode=='samples':
 d=R/'05_内部审核/v011_代表帧';d.mkdir(exist_ok=True)
 for sh in shots:
  s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;s.render.resolution_percentage=67
  for label,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
   s.frame_set(f);s.render.filepath=str(d/(sh['镜号']+'_'+label+'.png'));bpy.ops.render.render(write_still=True)
else:
 d=R/'05_内部审核/v011_连续帧';d.mkdir(exist_ok=True)
 battle_end=next(sh['止帧'] for sh in shots if sh['镜号']=='02_28')
 for s in bpy.data.scenes:
  bpy.context.window.scene=s;s.render.resolution_percentage=40;dd=d/s.name;dd.mkdir(exist_ok=True)
  for f in range(1,s.frame_end+1):
   if not (s.name.startswith('30-2') and f<=battle_end) and f%2==0:continue
   s.frame_set(f);s.render.filepath=str(dd/f'{f:05d}.png');bpy.ops.render.render(write_still=True)
 print('RENDER_DONE battle_full24_until',battle_end)

