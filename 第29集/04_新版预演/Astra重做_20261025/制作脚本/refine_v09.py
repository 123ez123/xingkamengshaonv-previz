import bpy,json
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene;shots=json.loads((R/'镜头表_交付.json').read_text(encoding='utf8'))
row=next(x for x in shots if x['镜号']=='076');c=bpy.data.objects[row['相机']];focus=c.data.dof.focus_object
c.animation_data_clear();focus.animation_data_clear();c.data.lens=42;c.data.dof.aperture_fstop=5.6
for f in sorted(set([6457,6528,*range(6457,6529,3)])):
 s.frame_set(f);q=bpy.data.objects['冰麒麟_头部'].matrix_world.translation;x=bpy.data.objects['玄舞精灵_头部'].matrix_world.translation;target=q*.65+x*.35-Vector((0,0,.25))
 c.location=target+Vector((3.2,2.6,.6));c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();focus.location=target
 c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f);focus.keyframe_insert('location',frame=f)
for o in [c,focus]:
 for sl in o.animation_data.action.slots:
  for layer in o.animation_data.action.layers:
   for strip in layer.strips:
    bag=strip.channelbag(sl)
    if bag:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
row['焦段']=42;row['光圈']=5.6;row['视角与动机']='冰麒麟吃下一击，镜头容纳玄舞从侧后横移填补缺口，保留两者承接关系'
for file in ['镜头表_v09.json','镜头表_交付.json']:(R/file).write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
s.frame_set(1);s['状态']='v09_076镜补位双人关系；继承v08/v07接触修正'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_Astra预演_v09.blend'))
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
p=R/'审核/v09_补位镜修正';p.mkdir(exist_ok=True)
for f in range(6457,6529):s.frame_set(f);s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
print('V09_COVERAGE_DONE',flush=True)
