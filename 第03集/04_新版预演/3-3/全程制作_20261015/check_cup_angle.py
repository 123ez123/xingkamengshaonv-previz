import bpy,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_Seedance参考预演_最终_v05.blend'));s=bpy.context.scene
rs=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));r=rs[64];s.frame_set((r['start']+r['end'])//2);cam=bpy.data.objects[r['camera']]
p=bpy.data.objects['桃子_头部朝向'].matrix_world.translation.copy();n=bpy.data.objects['严诺一_头部朝向'].matrix_world.translation.copy();centre=(p+n)/2
s.render.resolution_percentage=50;dst=P/'托脸机位选择';dst.mkdir(exist_ok=True)
for j,height in enumerate([1.05,1.20,1.35]):
    base=cam.location.copy();base.z=height;target=centre-Vector((0,0,.015));cam.location=base;cam.rotation_euler=(target-base).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert(data_path='location',frame=s.frame_current);cam.keyframe_insert(data_path='rotation_euler',frame=s.frame_current)
    s.render.filepath=str(dst/('cup_%d.png'%j));bpy.ops.render.render(write_still=True)
print('CUP_TEST_ONLY_NO_SAVE')
