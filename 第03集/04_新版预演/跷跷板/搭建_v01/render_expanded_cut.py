import bpy,os,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath);folder=os.path.join(out,'摄影审核','舒展节奏','序列');os.makedirs(folder,exist_ok=True)
shots=json.load(open(os.path.join(out,'摄影机清单_22镜.json'),encoding='utf-8'))
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
errors=[];lava_hits=[]
for f in range(1,s.frame_end+1):
    s.frame_set(f);bpy.context.view_layer.update();sh=next(sh for sh in shots if sh['start']<=f<=sh['end']);c=bpy.data.objects[sh['camera']]
    assert s.camera==c,(f,c.name,s.camera.name)
    if sh['shot'] in (4,8,9,12,14,17,21):
        h=bpy.data.objects['驾驶员04_头盔球' if sh['shot']==8 else '驾驶员01_头盔球']
        pts=[world_to_camera_view(s,c,h.matrix_world@Vector(v)) for v in h.bound_box]
        if min(p.z for p in pts)<=0 or min(p.x for p in pts)<-.03 or min(p.y for p in pts)<-.03 or max(p.x for p in pts)>1.03 or max(p.y for p in pts)>1.03:errors.append((f,sh['shot']))
    if sh['shot']==13:
        hit,loc,n,i,o,ma=s.ray_cast(bpy.context.evaluated_depsgraph_get(),c.location,c.rotation_quaternion@Vector((0,0,-1)))
        lava_hits.append(o.name if hit else None)
    s.render.filepath=os.path.join(folder,f'{f:04d}.png');bpy.ops.render.render(write_still=True)
report=dict(frames=s.frame_end,fps=24,head_clipping_frames=errors,lava_center_first_hit_all_floor=all(o=='下层地面' for o in lava_hits),empty_seesaw_final_angle=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']['倾角_度'],camera_markers_valid=True)
json.dump(report,open(os.path.join(out,'摄影审核','舒展节奏','全段技术检查.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('EXPANDED_CUT_DONE',report)
