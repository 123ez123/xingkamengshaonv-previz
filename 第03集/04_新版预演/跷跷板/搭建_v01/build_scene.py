import bpy, math, os, json
from mathutils import Vector, Quaternion

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection': bpy.data.collections.remove(c)
base = bpy.data.collections.get('Collection'); base.name = '01_跷跷板与中央转轴'
def collection(name):
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c
roads=collection('02_接道路面与下方净空')
bikes=collection('03_四辆摩托_长方体代理')
guides=collection('04_尺寸与编号_可隐藏')
def mat(name, color):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m
boardmat=mat('板面_浅灰',(0.65,0.69,0.73))
supportmat=mat('支座_深灰',(0.24,0.28,0.33))
roadmat=mat('道路_灰',(0.4,0.43,0.47))
groundmat=mat('下层地面',(0.66,0.66,0.64))
whitemat=mat('标记_白',(0.96,0.96,0.94))
def move_collection(o,c):
    for old in list(o.users_collection): old.objects.unlink(o)
    c.objects.link(o)
def box(name, loc, dims, material, c=base):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material); move_collection(o,c); return o
def empty(name,loc,c):
    o=bpy.data.objects.new(name,None); c.objects.link(o); o.location=loc; return o
def text_obj(name,body,loc,size=0.45):
    d=bpy.data.curves.new(name,'FONT'); d.body=body; d.size=size; d.align_x='CENTER'
    o=bpy.data.objects.new(name,d); guides.objects.link(o); o.location=loc; d.materials.append(whitemat); return o
rig=empty('CTRL_跷跷板中央支点_调整倾角', (0,0,2),base)
rig.empty_display_type='ARROWS'; rig.empty_display_size=1.15
rig['倾角_度']=0.0
rig.id_properties_ui('倾角_度').update(min=-14,max=14,soft_min=-12,soft_max=12,description='绕中央Y轴倾斜；正值入口左端抬高；0为水平。后续可对属性插入关键帧。')
drv=rig.driver_add('rotation_euler',1).driver; drv.expression='angle*pi/180'
v=drv.variables.new(); v.name='angle'; v.targets[0].id=rig; v.targets[0].data_path='["倾角_度"]'
board=box('跷跷板_长15m_宽1.5m_厚0.15m',(0,0,0),(15,1.5,.15),boardmat)
board.parent=rig
board['尺寸_米']='15 × 1.5 × 0.15'; board['中心支点']='中央转轴穿过板体几何中心；均匀板体的重心在轴上'
for x in (-7.3,7.3):
    o=box('板端识别条',(x,0,.076),(0.13,1.48,.002),whitemat); o.parent=rig
for y in (-1.02,1.02):
    box('中央支柱',(0,y,1.0),(.5,.35,2),supportmat)
    box('支柱底座',(0,y,.12),(1.5,.85,.24),supportmat)
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.13,depth=2.65,location=(0,0,2),rotation=(math.pi/2,0,0))
axle=bpy.context.object; axle.name='中央固定转轴_Y轴'; axle.data.materials.append(supportmat); move_collection(axle,base)
box('下层地面',(0,0,-.15),(54,16,.3),groundmat,roads)
# Neutral board top and approach top are both 2.075m; a gap keeps the banks clear of the pivoting tips.
for x in (-16.45,16.45):
    box('入口路基' if x<0 else '出口路基',(x,0,1.0375),(17.1,5,2.075),roadmat,roads)
    for y in (-1.85,1.85):
        box('道路边线',(x,y,2.078),(17,.06,.006),whitemat,roads)
colors=[(.85,.19,.12),(.12,.43,.86),(.9,.65,.08),(.2,.7,.35)]
for i,(x,col) in enumerate(zip((-9.5,-12.7,-15.9,-19.1),colors),1):
    m=mat(f'摩托{i:02d}_识别色',col)
    root=empty(f'CTRL_摩托{i:02d}_整体移动',(x,0,2.075),bikes)
    root.empty_display_size=.35
    o=box(f'摩托{i:02d}_长方体_车头朝+X',(0,0,.55),(2.1,.7,1.1),m,bikes); o.parent=root
    o['代理尺寸_米']='2.1 × 0.7 × 1.1（暂定，可改）'
    t=text_obj(f'摩托{i:02d}_编号',str(i),(x,0,3.18),.55)
    t.parent=root; t.matrix_parent_inverse=root.matrix_world.inverted()
    # Labels are world-positioned before parenting; preserve the intended location explicitly.
    t.location=(0,0,1.105)
    root['行驶方向']='+X（入口 → 出口）'
text_obj('板长标注','15 m',(0,-2.4,.02),.6)
text_obj('板宽厚标注','1.5 m wide / 0.15 m thick',(0,2.6,.02),.42)
text_obj('行驶方向','TRAVEL  >>>',(-14,-3.35,2.08),.55)
s=bpy.context.scene; s.unit_settings.system='METRIC'; s.unit_settings.length_unit='METERS'; s.unit_settings.scale_length=1
s.render.fps=24; s.frame_start=1; s.frame_end=240; s.frame_set(1)
s['本轮范围']='静态场景搭建；无车辆动作、无拍摄相机、无刚体仿真'
s['初始平衡']='均匀对称板体，中央重心支点，初始倾角0度；后续预演使用可控倾角，尚未计算车辆重力和轮胎摩擦'
s['待澄清剧情']='原描述第二辆重复，第四辆具体动作未明确；动作阶段确认四车先后关系'
s.world.color=(.7,.7,.7)
s.render.engine='BLENDER_WORKBENCH'
s.display.shading.light='STUDIO'; s.display.shading.color_type='MATERIAL'
s.display.shading.show_shadows=True; s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'; s.display.shading.show_object_outline=True
s.display.shading.background_type='WORLD'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.shading.type='SOLID'; a.spaces.active.shading.color_type='MATERIAL'
            r=a.spaces.active.region_3d; r.view_distance=35; r.view_location=(-4,0,1)
            direction=Vector((-4,0,1))-Vector((-27,-30,25))
            r.view_rotation=direction.to_track_quat('-Z','Y'); r.view_perspective='ORTHO'
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'跷跷板_场景搭建_v01.blend'))
# Review cameras exist only in this background process, after the camera-free project has been saved.
def review(name,loc,target,scale):
    d=bpy.data.cameras.new('TEMP_REVIEW'); o=bpy.data.objects.new('TEMP_REVIEW',d); s.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    d.type='ORTHO'; d.ortho_scale=scale; s.camera=o
    s.render.resolution_x=1500; s.render.resolution_y=850; s.render.resolution_percentage=100
    s.render.filepath=os.path.join(OUT,name); bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(o,do_unlink=True); bpy.data.cameras.remove(d); s.camera=None
review('场景审核_斜俯视.png',(-27,-32,27),(-4,0,1),40)
review('场景审核_侧面.png',(-3,-42,9),(-3,0,1),38)
print('BUILD_COMPLETE')
