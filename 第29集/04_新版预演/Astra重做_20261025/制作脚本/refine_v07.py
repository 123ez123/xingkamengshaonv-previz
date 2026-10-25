import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];s=bpy.context.scene
# The raised hand in the supermarket needs an actual object to make stopping legible.
hand=bpy.data.objects['超市路人_手块1']
bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name='超市路人_举起待砸商品';o.parent=hand
# Parent hand has scaled sphere geometry; cancel its scale so this is a 12 cm carton.
o.scale=(.12/hand.scale.x,.09/hand.scale.y,.16/hand.scale.z);o.location=(0,0,1.55)
ma=bpy.data.materials.new('商品_暖纸盒');ma.diffuse_color=(.42,.28,.12,1);ma.use_nodes=True;next(n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.42,.28,.12,1);o.data.materials.append(ma)
s['状态']='v07_补齐超市举物动作的实物；其余沿用已核v06'
bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_Astra预演_v07.blend'))
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=16;s.render.resolution_percentage=100;s.render.use_sequencer=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
p=R/'审核/v07_超市修正';p.mkdir(exist_ok=True)
for f in range(4705,4825):
 s.frame_set(f);s.render.filepath=str(p/f'{f:06}.jpg');bpy.ops.render.render(write_still=True)
print('V07_PRODUCT_DONE',flush=True)
