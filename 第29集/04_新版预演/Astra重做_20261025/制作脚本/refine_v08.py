import bpy,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
# The fallen bin was pivoting through the floor. Keep the bottom in contact,
# and let the visible foot reach the bin before its fall starts.
b=bpy.data.objects['新调度_垃圾桶'];b.animation_data_clear()
for f in [1,*range(4129,4178),7392]:
 t=(f-1)/24;u=max(0,min(1,(t-172.25)/.65));angle=math.pi*.5*u*u
 b.location.z=.25*math.sin(angle);b.rotation_euler.x=angle
 b.keyframe_insert('location',index=2,frame=f);b.keyframe_insert('rotation_euler',index=0,frame=f)
for slot in b.animation_data.action.slots:
 for layer in b.animation_data.action.layers:
  for strip in layer.strips:
   bag=strip.channelbag(slot)
   if bag:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
s.frame_set(1);s['状态']='v08_垃圾桶受踢后绕地面接触边倾倒；继承v07商品与v06已核摄影'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_Astra预演_v08.blend'))
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
p=R/'审核/v08_垃圾桶修正';p.mkdir(exist_ok=True)
for f in range(4129,4177):
 s.frame_set(f);s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
print('V08_BIN_DONE',flush=True)
