import bpy,os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene;s.frame_start=649;s.frame_end=720
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.display.render_aa='5';s.render.image_settings.file_format='PNG'
s.render.filepath=os.path.join(root,'审核','playblast_frames','p_')
bpy.ops.render.render(animation=True)
