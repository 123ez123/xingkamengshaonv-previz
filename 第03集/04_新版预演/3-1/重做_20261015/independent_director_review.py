import bpy,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
REV=3 if '--v03' in sys.argv else 2
source=P/('第03集_3-1_重新导演_工作_v%02d.blend'%REV)
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
out=P/('独立复核_v03' if REV==3 else '独立导演复核_v02');out.mkdir(exist_ok=True)
s.render.engine='BLENDER_EEVEE';s.render.resolution_percentage=50;s.eevee.taa_render_samples=16
s.render.image_settings.file_format='PNG'
checks={3:[156,168,183,195,210,225,254],6:[429,438,447,451],10:[793,808,824,850,880],13:[1037,1058,1090,1125],15:[1217,1227,1238,1252,1264,1284,1314,1344]}
if REV==3:
    checks={3:[156,168,183,195,210,225,254],6:[420,438,447,451,456],10:[793,811,835,860,900],15:[1217,1227,1238,1252,1264,1280,1300,1320,1344]}
metadata=[]
for sid,frames in checks.items():
    cam=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM_%02d_'%sid))
    for f in frames:
        s.frame_set(f);s.camera=cam;bpy.context.view_layer.update()
        s.render.filepath=str(out/('%02d_%04d.png'%(sid,f)))
        bpy.ops.render.render(write_still=True)
        row={'shot':sid,'frame':f,'camera':list(cam.matrix_world.translation)}
        for key in ['桃子_头部朝向','桃子_躯干','粉桃_整体移动','男生C_整体移动','男生C_头部朝向','后门把手_接触位置']:
            o=bpy.data.objects.get(key)
            if o: row[key]=list(o.matrix_world.translation)
        metadata.append(row)
(out/'空间参考.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
print('REVIEW_RENDER_COMPLETE',len(metadata))
