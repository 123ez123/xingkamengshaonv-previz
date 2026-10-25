import bpy,json,sys,time
from pathlib import Path
R=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'samples'
shots=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'))
version=Path(bpy.data.filepath).stem.rsplit('_',1)[-1]
out=R/'05_内部审核'/(version+'_代表帧' if mode=='samples' else version+'_连续帧');out.mkdir(parents=True,exist_ok=True)
start=time.time()
if mode=='test':
 s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;s.frame_set(18*24+1);s.render.resolution_percentage=50;s.render.filepath=str(R/'05_内部审核/render_test.png');bpy.ops.render.render(write_still=True);print('RENDER_SECONDS',time.time()-start)
elif mode=='samples':
 for sh in shots:
  s=bpy.data.scenes[sh['场']];bpy.context.window.scene=s;s.render.resolution_percentage=67
  for label,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
   s.frame_set(f);s.render.filepath=str(out/(sh['镜号']+'_'+label+'.png'));bpy.ops.render.render(write_still=True)
else:
 for n in ['30-1_精灵世界','30-2_操场夜']:
  s=bpy.data.scenes[n];bpy.context.window.scene=s;s.render.resolution_percentage=40
  d=out/n;d.mkdir(exist_ok=True)
  for f in range(1,s.frame_end+1,2):
   s.frame_set(f);s.render.filepath=str(d/f'{f:05d}.png');bpy.ops.render.render(write_still=True)
print('RENDER_SECONDS',time.time()-start)

