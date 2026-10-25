import bpy,os,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);folder=os.path.join(out,'摄影审核','三处镜头修改');os.makedirs(folder,exist_ok=True)
shots=json.load(open(os.path.join(out,'摄影机清单_24镜.json'),encoding='utf-8'))
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
reps=[186,208,218,481,498,516,660,710,719];frames=reps+list(range(180,228))+list(range(428,543))+list(range(660,720))
metrics=[]
for f in dict.fromkeys(frames):
    s.frame_set(f);bpy.context.view_layer.update();sh=next(x for x in shots if x['start']<=f<=x['end']);assert s.camera.name==sh['camera']
    if f in reps:
        row={'frame':f,'shot':sh['shot'],'heads':[],'angle':bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']['倾角_度']}
        for i in range(1,5):
            h=bpy.data.objects[f'驾驶员{i:02d}_头盔球'];p=world_to_camera_view(s,s.camera,h.matrix_world.translation)
            row['heads'].append({'id':i,'projection':list(p)})
        metrics.append(row)
    s.render.filepath=os.path.join(folder,f'{f:04d}.png');bpy.ops.render.render(write_still=True)
json.dump(metrics,open(os.path.join(folder,'构图检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('THREE_SHOT_REVIEW_DONE',len(dict.fromkeys(frames)))
