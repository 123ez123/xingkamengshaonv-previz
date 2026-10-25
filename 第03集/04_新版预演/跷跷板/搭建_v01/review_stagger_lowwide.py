import bpy,os
s=bpy.context.scene;out=os.path.join(os.path.dirname(bpy.data.filepath),'摄影审核','开场交错与165低广角');os.makedirs(out,exist_ok=True)
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for f in dict.fromkeys([1,54,108,138,165,185]+list(range(1,186))):
 s.frame_set(f);s.render.filepath=os.path.join(out,f'{f:04d}.png');bpy.ops.render.render(write_still=True)
print('STAGGER_LOWWIDE_REVIEW_READY')
