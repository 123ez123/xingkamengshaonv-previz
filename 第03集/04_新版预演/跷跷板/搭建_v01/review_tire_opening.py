import bpy,os,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);folder=os.path.join(out,'摄影审核','轮胎与开场修订');os.makedirs(folder,exist_ok=True)
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
shots=json.load(open(os.path.join(out,'摄影机清单_23镜.json'),encoding='utf-8'))
frames=list(range(1,139))+list(range(684,801))+[980]
report={'opening_cars_moving_forward':True,'camera_consistency':True,'contact_in_frame':True,'contact_world_gap':[],'opening_car1_projected':[]}
previous=None
for f in frames:
    s.frame_set(f);bpy.context.view_layer.update();sh=next(x for x in shots if x['start']<=f<=x['end']);assert s.camera.name==sh['camera']
    if f<=109:
        poses=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'].location.x for i in range(1,5)]
        if previous:assert all(x>p for x,p in zip(poses,previous))
        previous=poses
    if f in (1,54,108):
        p=world_to_camera_view(s,s.camera,bpy.data.objects['CTRL_摩托01_整体移动'].matrix_world.translation);report['opening_car1_projected'].append([f,*p])
    if 716<=f<=738:
        root=bpy.data.objects['CTRL_摩托01_整体移动'];point=root.matrix_world@Vector((-.78,0,0));p=world_to_camera_view(s,s.camera,point)
        assert 0<p.x<1 and 0<p.y<1,(f,tuple(p))
        board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m'];q=board.matrix_world.inverted()@point
        report['contact_world_gap'].append(q.z-.075)
    s.render.filepath=os.path.join(folder,f'{f:04d}.png');bpy.ops.render.render(write_still=True)
json.dump(report,open(os.path.join(folder,'技术检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('TIRE_OPENING_REVIEW_DONE',report)
