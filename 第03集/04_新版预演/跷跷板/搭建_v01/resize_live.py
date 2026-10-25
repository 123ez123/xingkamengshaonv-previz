import bpy, json
from mathutils import Vector
s=bpy.context.scene
p=next(o for o in s.objects if o.name.startswith('跷跷板_长') and o.type=='MESH')
bpy.context.view_layer.update()
old_length,old_width,_=p.dimensions
dx=(20-old_length)/2
dy=(2-old_width)/2
# Change mesh coordinates only, preserving user selection and current viewport.
for vert in p.data.vertices:
    vert.co.x*=20/old_length
    vert.co.y*=2/old_width
p.name='跷跷板_长20m_宽2m_厚0.15m'; p['尺寸_米']='20 × 2 × 0.15'
for o in s.objects:
    if o.name.startswith('板端识别条'):
        o.location.x+=dx if o.location.x>0 else -dx
        o.dimensions.y=1.98
    elif o.name.startswith(('中央支柱','支柱底座')):
        o.location.y+=dy if o.location.y>0 else -dy
    elif o.name=='中央固定转轴_Y轴':
        lo=min(v.co.z for v in o.data.vertices); hi=max(v.co.z for v in o.data.vertices)
        for v in o.data.vertices: v.co.z*=3.15/(hi-lo)
    elif o.name in ('入口路基','出口路基') or o.name.startswith('道路边线'):
        o.location.x+=dx if o.location.x>0 else -dx
    elif o.name.startswith('CTRL_摩托'):
        o.location.x-=dx
    elif o.name=='板长标注': o.data.body='20 m'
    elif o.name=='板宽厚标注': o.data.body='2 m wide / 0.15 m thick'; o.location.y+=dy
    elif o.name=='行驶方向': o.location.x-=dx
    elif o.name=='下层地面': o.dimensions.x=max(o.dimensions.x,60)
bpy.context.view_layer.update()
assert all(abs(a-b)<1e-4 for a,b in zip(p.dimensions,(20,2,.15))), list(p.dimensions)
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'file':bpy.data.filepath,'board_dimensions':list(p.dimensions),'axle_dimensions':list(bpy.data.objects['中央固定转轴_Y轴'].dimensions),'saved':True},ensure_ascii=False))
