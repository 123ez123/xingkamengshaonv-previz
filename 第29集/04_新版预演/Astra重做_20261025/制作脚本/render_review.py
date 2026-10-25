import bpy,json,sys,time,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['mids']
mode=args[0];s=bpy.context.scene
s.render.use_sequencer=False
shots=json.loads((ROOT/('镜头表_v02.json' if (ROOT/'镜头表_v02.json').exists() else '镜头表_v01.json')).read_text(encoding='utf8'))
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16
s.render.use_persistent_data=True
s.render.resolution_percentage=50;s.render.image_settings.file_format='PNG'
if mode=='mids':frames=[(x['起帧']+x['止帧'])//2 for x in shots]
elif mode=='edges':frames=sorted(set(f for x in shots for f in (x['起帧'],x['止帧'])))
elif mode=='all':frames=sorted(set(f for x in shots for f in (x['起帧'],(x['起帧']+x['止帧'])//2,x['止帧'])))
elif mode=='frames':frames=[int(x) for x in args[1:]]
elif mode in ['play','final']:
 s.render.resolution_percentage=25 if mode=='play' else 100
 if mode=='play':
  s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True
  s.display.shading.background_type='WORLD';s.world.color=(.025,.03,.045)
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
 frames=range(int(args[1]) if len(args)>1 else 1,int(args[2])+1 if len(args)>2 else s.frame_end+1)
else:raise Exception(mode)
folder=ROOT/'审核'/((os.environ.get('PREVIZ_RENDER_TAG','')+'_')+mode if os.environ.get('PREVIZ_RENDER_TAG') else mode)
folder.mkdir(exist_ok=True,parents=True)
start=time.time();count=0
for f in frames:
 ext='.jpg' if mode in ['play','final'] else '.png';p=folder/f'{f:06}{ext}'
 if p.exists():continue
 s.frame_set(f);s.render.filepath=str(p);bpy.ops.render.render(write_still=True);count+=1
 if count%24==0:print('PROGRESS',mode,f,'elapsed',round(time.time()-start,1),flush=True)
(folder/f'render_info_{min(frames)}_{max(frames)}.json').write_text(json.dumps({'file':bpy.data.filepath,'engine':s.render.engine,'resolution':[s.render.resolution_x*s.render.resolution_percentage//100,s.render.resolution_y*s.render.resolution_percentage//100],'fps':s.render.fps,'range':[min(frames),max(frames)],'rendered_count':count,'elapsed_seconds':time.time()-start},ensure_ascii=False,indent=2),encoding='utf8')
