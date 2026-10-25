import bpy,os
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.display.render_aa='5';s.render.image_settings.file_format='PNG'
folder=os.path.join(root,'审核','v04','playblast_frames');os.makedirs(folder,exist_ok=True)
s.render.filepath=os.path.join(folder,'p_');s.frame_step=1
bpy.ops.render.render(animation=True)
