import bpy,os,json,hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath); folder=os.path.join(out,'摄影审核','内部粗剪序列'); os.makedirs(folder,exist_ok=True)
shots=json.load(open(os.path.join(out,'摄影机清单_18镜.json'),encoding='utf-8'))
s.render.resolution_x=640; s.render.resolution_y=360; s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'; s.render.engine='BLENDER_WORKBENCH'
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
bikes=[bpy.data.objects[f'摩托{i:02d}_长方体_车头朝+X'] for i in range(1,5)]
tilt=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; baseline=[]; errors=[]; closeups=[]
for f in range(1,710):
    s.frame_set(f); bpy.context.view_layer.update()
    sh=next(sh for sh in shots if sh['start']<=f<=sh['end']); cam=bpy.data.objects[sh['camera']]
    assert s.camera==cam,(f,s.camera.name,cam.name)
    assert abs(cam.rotation_quaternion.magnitude-1)<1e-4
    baseline.append([f,round(tilt['倾角_度'],7),*[round(v,7) for o in [*roots,*bikes] for v in (*o.location,*o.rotation_euler)]])
    if sh['shot'] in (3,7,8,13,17):
        i=4 if sh['shot']==7 else 1; head=bpy.data.objects[f'驾驶员{i:02d}_头盔球']
        points=[world_to_camera_view(s,cam,head.matrix_world@Vector(v)) for v in head.bound_box]
        bbox=[min(p.x for p in points),min(p.y for p in points),max(p.x for p in points),max(p.y for p in points)]
        if min(p.z for p in points)<=0 or bbox[0]<-.03 or bbox[1]<-.03 or bbox[2]>1.03 or bbox[3]>1.03: closeups.append([f,sh['shot'],bbox])
    path=os.path.join(folder,f'{f:04d}.png'); s.render.filepath=path; bpy.ops.render.render(write_still=True)
digest=hashlib.sha256(json.dumps(baseline).encode()).hexdigest()
previous=json.load(open(os.path.join(out,'摄影前后动画指纹.json'),encoding='utf-8'))
assert previous['before']==digest,'Approved action changed'
report={'rendered_frames':709,'fps':24,'duration_seconds':709/24,'camera_count':18,'camera_marker_consistency':True,'approved_motion_hash':digest,'approved_motion_unchanged':True,'closeup_head_out_of_frame':closeups,'full_flight_and_touchdown_shot':16,'frame_556_car1_z':None}
json.dump(report,open(os.path.join(out,'摄影审核','全段技术检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('INTERNAL_CUT_COMPLETE',json.dumps(report))
