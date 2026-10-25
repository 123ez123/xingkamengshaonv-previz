import bpy,os
s=bpy.context.scene;out=os.path.join(os.path.dirname(bpy.data.filepath),'摄影审核','透视辅助格线');os.makedirs(out,exist_ok=True)
s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for f in [54,165,498,710,763]:
 s.frame_set(f);s.render.filepath=os.path.join(out,f'{f:04d}.png');bpy.ops.render.render(write_still=True)
print('PERSPECTIVE_GRID_CHECK_READY')
