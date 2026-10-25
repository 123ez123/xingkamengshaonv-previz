import bpy, os
from mathutils import Vector
out=os.path.dirname(os.path.abspath(__file__))
s=bpy.context.scene
p=bpy.data.objects['跷跷板_长15m_宽1.5m_厚0.15m']
p.dimensions=(20,2,.15)
bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); bpy.context.view_layer.objects.active=p
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
p.name='跷跷板_长20m_宽2m_厚0.15m'; p['尺寸_米']='20 × 2 × 0.15'
for o in bpy.data.objects:
    if o.name.startswith('板端识别条'):
        o.location.x=9.8 if o.location.x>0 else -9.8; o.dimensions.y=1.98
    if o.name.startswith(('中央支柱','支柱底座')): o.location.y+=.25 if o.location.y>0 else -.25
    if o.name=='中央固定转轴_Y轴': o.dimensions.y=3.15
    if o.name in ('入口路基','出口路基') or o.name.startswith('道路边线'): o.location.x+=2.5 if o.location.x>0 else -2.5
    if o.name.startswith('CTRL_摩托'): o.location.x-=2.5
    if o.name=='板长标注': o.data.body='20 m'
    if o.name=='板宽厚标注': o.data.body='2 m wide / 0.15 m thick'; o.location.y=3
    if o.name=='行驶方向': o.location.x-=2.5
    if o.name=='下层地面': o.dimensions.x=60
bpy.ops.object.select_all(action='DESELECT')
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.context.view_layer.update()
assert all(abs(a-b)<1e-5 for a,b in zip(p.dimensions,(20,2,.15)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'跷跷板_场景搭建_v02.blend'))
d=bpy.data.cameras.new('TEMP_REVIEW'); c=bpy.data.objects.new('TEMP_REVIEW',d); s.collection.objects.link(c)
c.location=(-30,-37,30); c.rotation_euler=(Vector((-4,0,1))-c.location).to_track_quat('-Z','Y').to_euler()
d.type='ORTHO'; d.ortho_scale=46; s.camera=c
s.render.resolution_x=1500; s.render.resolution_y=850; s.render.resolution_percentage=100
s.render.filepath=os.path.join(out,'场景审核_v02.png'); bpy.ops.render.render(write_still=True)
