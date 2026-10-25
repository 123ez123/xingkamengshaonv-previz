import bpy,sys,json,time
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料'
args=sys.argv[sys.argv.index('--')+1:];version=args[0];mode=args[1];start=int(args[2]) if len(args)>2 else 1;end=int(args[3]) if len(args)>3 else 100000
bpy.ops.wm.open_mainfile(filepath=str(OUT/('第29集_电影白模预演_'+version+'.blend')));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/('镜头表_'+version+'.json')).read_text(encoding='utf-8'))
s.render.use_sequencer=False;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
dest=REV/(version+'_'+mode);dest.mkdir(exist_ok=True)
if mode=='eevee':
    s.render.engine='BLENDER_EEVEE';s.render.resolution_x=960;s.render.resolution_y=540;s.eevee.taa_render_samples=16
    frames=[(r['start']+r['end'])//2 for r in rows if r['source_shot'] in [1,6,8,10,14,16,17,24,27,28,31,32,33,34,35,36,39,42,43,44,47,51,52,56,57,58,61,63,67,69,70,71,73,74,75,76,78,79,81,82,83,84]]
else:
    board=mode in ['boards','patchboards','groupboards'];s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=640 if board else 480;s.render.resolution_y=360 if board else 270
    d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.4;d.color_type='MATERIAL';d.show_shadows=board;d.show_cavity=board;d.cavity_type='WORLD';d.show_specular_highlight=False;d.background_type='VIEWPORT';d.background_color=(.007,.009,.014);s.display.render_aa='FXAA'
    if mode=='boards':frames=sorted(set(f for r in rows for f in [r['start'],(r['start']+r['end'])//2,r['end']]))
    elif mode=='patchboards':frames=sorted(set(f for r in rows if r['source_shot'] in [51,75] for f in [r['start'],(r['start']+r['end'])//2,r['end']]))
    elif mode=='groupboards':frames=sorted(set(f for r in rows if r['id'] in [47,68] for f in [r['start'],(r['start']+r['end'])//2,r['end']]))
    elif mode=='patch':frames=sorted(set(f for r in rows if r['source_shot'] in [51,75] for f in range(r['start'],r['end']+1)))
    else:frames=list(range(start,min(end,s.frame_end)+1))
frames=[f for f in frames if start<=f<=end]
for f in frames:
    path=dest/('f_%05d.jpg'%f)
    if path.exists():continue
    r=next(r for r in rows if r['start']<=f<=r['end']);orig=r['source_shot']
    if orig in [45,54,60]:active={'05','07'}
    elif orig in [59,61,62,63]:active={'06','07'}
    elif orig==9 or 41<=orig<=50 or orig==58:active={'04','05','07'}
    elif orig==26:active={'07'}
    else:active={'01','02','03','07'}
    for col in s.collection.children:col.hide_render=col.name[:2] not in active
    s.frame_set(f);s.camera=bpy.data.objects[r['camera']];s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    if f%24==0 or mode!='movie':print('FINAL_RENDER',version,mode,f,flush=True)
print('FINAL_RENDER_DONE',version,mode,len(frames),flush=True)
