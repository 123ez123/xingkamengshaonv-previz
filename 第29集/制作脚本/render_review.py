import bpy,sys,json,time
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'sample'
version=args[1] if len(args)>1 else 'v02'
blend=OUT/('第29集_电影白模预演_%s.blend'%version)
bpy.ops.wm.open_mainfile(filepath=str(blend));s=bpy.context.scene
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));t=time.time()
s.render.use_sequencer=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=83
s.render.resolution_percentage=100
if mode in ['movie','sample','boards']:
    s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=384 if mode=='movie' else 640;s.render.resolution_y=216 if mode=='movie' else 360
    d=s.display.shading;d.light='STUDIO';d.studiolight_rotate_z=.4;d.color_type='MATERIAL';d.show_shadows=True;d.show_cavity=True;d.cavity_type='WORLD';d.show_specular_highlight=False;d.background_type='VIEWPORT';d.background_color=(.007,.009,.014)
    s.display.render_aa='FXAA'
    if mode=='movie':d.show_cavity=False;d.show_shadows=False
else:
    s.render.engine='BLENDER_EEVEE';s.render.resolution_x=960;s.render.resolution_y=540
    if hasattr(s,'eevee'):s.eevee.taa_render_samples=12
if mode=='movie':
    destination=REVIEW/('完整粗剪帧_'+version);destination.mkdir(exist_ok=True)
    start=int(args[2]) if len(args)>2 else 1;end=int(args[3]) if len(args)>3 else s.frame_end
    fast=[(r['start'],r['end']) for r in rows if r['id'] in [3,4,5,6,12,13,24,25,66,67,74,80,81]]
    fast.append((rows[35]['start'],rows[35]['start']+round(rows[35]['frames']*.2)))
    boundaries={f for r in rows for f in [r['start'],r['end']]}
    frames=[f for f in range(start,end+1) if f%2==1 or f in boundaries or any(a<=f<=b for a,b in fast)]
elif mode=='boards':
    destination=REVIEW/('逐镜起中末_'+version+'_Workbench');destination.mkdir(exist_ok=True)
    frames=sorted(set(f for r in rows for f in [r['start'],(r['start']+r['end'])//2,r['end']]))
elif mode=='eevee':
    destination=REVIEW/('关键Eevee_'+version);destination.mkdir(exist_ok=True)
    ids=[8,14,17,24,27,28,31,32,36,41,43,45,46,47,48,49,50,52,54,56,57,61,65,67,69,70,71,74,76,78,79,81,82,83,84]
    frames=[(rows[i-1]['start']+rows[i-1]['end'])//2 for i in ids]
else:
    destination=REVIEW/'初审代表帧';destination.mkdir(exist_ok=True)
    ids=[8,14,16,24,31,32,36,43,45,46,47,49,50,52,54,56,57,61,65,67,69,70,71,76,78,81,83]
    frames=[(rows[i-1]['start']+rows[i-1]['end'])//2 for i in ids]
active_group=None
for frame in frames:
    if mode=='movie':
        r=next(r for r in rows if r['start']<=frame<=r['end']);st=r['style']
        if st in ['phone_public','phone_gold','ranking']:group={'05','07'}
        elif st.startswith('city_'):group={'06','07'}
        elif st.startswith('street_') or st in ['screen_public','screen_transition','market','bridge']:group={'04','05','07'}
        elif st=='black':group={'07'}
        else:group={'01','02','03','07'}
        if group!=active_group:
            for col in s.collection.children:col.hide_render=col.name[:2] not in group
            active_group=group
    path=destination/('f_%05d.jpg'%frame)
    if path.exists() and mode=='movie' and 'force' not in args:continue
    s.frame_set(frame);s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    print('RENDERED',frame,flush=True)
print('RENDER_FINISHED',mode,'elapsed',round(time.time()-t,2),flush=True)
