import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['第29集_Astra_连续场面'];shots=json.loads((R/'镜头表_交付.json').read_text(encoding='utf8'))
if bpy.context.window:bpy.context.window.scene=s
row=next(x for x in shots if x['镜号']=='068');c=bpy.data.objects[row['相机']];focus=c.data.dof.focus_object;c.animation_data_clear();focus.animation_data_clear()
for f in range(5929,5977):
 s.frame_set(f);target=bpy.data.objects['桃子_头部'].matrix_world.translation.copy();c.location=target+Vector((.8,-2.8,.2));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();focus.location=target
 c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f);focus.keyframe_insert('location',frame=f)
row['视角与动机']='桃子听见扑来的压迫声，眼神先回向防线；正前侧机位避开信号精灵近处遮镜'
(R/'镜头表_交付.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8');(R/'镜头表_v11.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
c['运动停留动机']=row['视角与动机'];s.frame_set(1);s['最终版本']='v11修正068镜连续遮镜；继承v10及审核VSE'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_Astra预演_v11.blend'))
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
p=R/'审核/v11_反应镜修正';p.mkdir(exist_ok=True)
for f in range(5929,5977):s.frame_set(f);s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
print('V11_OCCLUSION_DONE',flush=True)
