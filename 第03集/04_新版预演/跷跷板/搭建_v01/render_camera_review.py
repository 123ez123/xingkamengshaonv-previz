import bpy,json,os,math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath); review=os.path.join(out,'摄影审核'); os.makedirs(review,exist_ok=True)
shots=json.load(open(os.path.join(out,'摄影机清单_18镜.json'),encoding='utf-8'))
s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.engine='BLENDER_WORKBENCH'
metrics=[]
for shot in shots:
    cam=bpy.data.objects[shot['camera']]
    for label,f in [('a',shot['start']),('b',(shot['start']+shot['end'])//2),('c',shot['end'])]:
        s.frame_set(f); s.camera=cam; bpy.context.view_layer.update()
        name=f'{shot["shot"]:02d}_{label}_{f:04d}.png'; s.render.filepath=os.path.join(review,name)
        bpy.ops.render.render(write_still=True)
        n=4 if shot['shot'] in (7,9) else 1
        head=bpy.data.objects[f'驾驶员{n:02d}_头盔球']
        points=[world_to_camera_view(s,cam,head.matrix_world@Vector(v)) for v in head.bound_box]
        metrics.append({'shot':shot['shot'],'frame':f,'image':name,'head_bbox':[min(p.x for p in points),min(p.y for p in points),max(p.x for p in points),max(p.y for p in points)],'head_depth':min(p.z for p in points)})
json.dump(metrics,open(os.path.join(review,'构图坐标.json'),'w',encoding='utf-8'),indent=2)
print('REVIEW_RENDER_COMPLETE',len(metrics))
