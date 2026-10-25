import bpy,json
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v06.blend'));s=bpy.context.scene
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));r=rows[81];cam=bpy.data.objects[r['camera']]
s.frame_set((r['start']+r['end'])//2);bpy.context.view_layer.update();head=bpy.data.objects['粉桃_头部朝向'];target=head.matrix_world.translation.copy();front=head.matrix_world.to_quaternion()@Vector((0,-1,0));cam.location=target+front*.19+Vector((0,0,.27));cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(target-cam.location).to_track_quat('-Z','Y');cam.data.lens=55;cam.data.dof.focus_object.location=target;s.camera=cam
s.render.engine='BLENDER_EEVEE';s.render.use_sequencer=False;s.render.resolution_x=960;s.render.resolution_y=540;s.render.image_settings.file_format='JPEG';s.render.filepath=str(REVIEW/'闭眼近景备选.jpg');bpy.ops.render.render(write_still=True)
