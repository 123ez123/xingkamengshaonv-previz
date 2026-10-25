import bpy,json,os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);folder=os.path.join(out,'摄影审核','舒展节奏');os.makedirs(folder,exist_ok=True)
shots=json.load(open(os.path.join(out,'摄影机清单_22镜.json'),encoding='utf-8'))
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
metrics=[]
for sh in shots:
    for tag,f in [('a',sh['start']),('b',(sh['start']+sh['end'])//2),('c',sh['end'])]:
        s.frame_set(f);cam=bpy.data.objects[sh['camera']];assert s.camera==cam
        s.render.filepath=os.path.join(folder,f'{sh["shot"]:02d}_{tag}_{f:04d}.png');bpy.ops.render.render(write_still=True)
        row={'shot':sh['shot'],'frame':f}
        if sh['shot']==13:
            d=cam.rotation_quaternion@Vector((0,0,-1));hit,loc,n,idx,obj,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.location,d)
            row['center_ray_first_hit']=obj.name if hit else None
        metrics.append(row)
json.dump(metrics,open(os.path.join(folder,'代表帧检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('REPRESENTATIVE_FRAMES_DONE',len(metrics))
