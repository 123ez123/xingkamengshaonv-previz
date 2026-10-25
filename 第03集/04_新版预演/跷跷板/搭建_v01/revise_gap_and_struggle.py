import bpy, math, json, os, ast
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
old=json.loads(bpy.data.texts['动画节拍与控制计划.json'].as_string())
# Read only the interpolation helper, never rerun the earlier scene/animation builder.
source=open(os.path.join(out,'animate_story_revision.py'),encoding='utf-8').read()
tree=ast.parse(source)
helper=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='curve')
exec(compile(ast.Module(body=[helper],type_ignores=[]),'<interpolation>','exec'))
speed=1.15
paths=[[(t/speed,x) for t,x in keys] for keys in old['paths']]
paths[0]=[(t/speed,x) for t,x in old['paths'][0] if t<=33.3]+[
    (29.4,-7.3),(30.1,-8.2),(30.4,-8.2),
    (31.9,-4.7),(32.15,-4.7),(33.2,-7.9),
    (34.7,-5.8),(34.95,-5.8),(35.9,-8.45),(36.25,-8.45),
    (36.85,-6.6),(37.4,-2.0),(38.0,3.4),(38.7,9.0),(39.3,12.4),(40.3,14.9),(42,14.9)]
for keys in paths[1:]:
    # Keep their final destinations beyond the last rider's stopping position.
    keys.append((42,keys[-1][1]))
lanes=[[(t/speed,y) for t,y in keys] for keys in old['lanes']]
lanes[0]=[(0,0),(2.5/speed,0),(4/speed,-.48),(36.25,-.48),(37.6,0),(42,0)]
# Allow the motorcycles to bridge the small seam with their wheelbase while the
# board is approximately level; no hidden ramp joins the banks to the board.
old_angles=[(0,0),(2.25,0),(3.7,-8.8),(5.5,-9.5),(6.5,-9.2),(7.5,0),(8.65,0),(9.7,-4),(11.5,-1),(12.5,1),(13.1,0),(14.6,0),(15.5,-6),(17.5,-3),(19,-.3),(19.9,0),(23,0),(24,-6),(26,-3),(28,0),(30.7,-.3),(31.7,.8),(32.25,0),(33.4,0)]
angles=[(t/speed,a) for t,a in old_angles]+[(29.45,-7.5),(29.9,-10.4),(30.6,-10.2),(31.9,-9.2),(32.2,-9.4),(33.2,-10.4),(34.7,-9.8),(34.95,-10),(35.9,-10.7),(36.25,-10.5),(37.1,-9),(37.65,-4),(38.1,3),(38.3,4),(38.65,0),(40.3,0),(40.9,-.5),(41.4,.2),(42,0)]
# Disable only our two generated transition plates; preserve all other meshes and materials.
for name in ('入口活动接坡','出口活动接坡'):
    o=bpy.data.objects.get(name)
    if o:
        o.hide_render=True; o.hide_viewport=True; o['停用原因']='用户要求板端与地面保留缝隙，禁止接坡搭桥'
depth=-12
for name,sign in [('入口路基',-1),('出口路基',1)]:
    o=bpy.data.objects[name]
    o.dimensions.x=17.3; o.location.x=sign*18.85
    o.dimensions.z=2.075-depth; o.location.z=(2.075+depth)/2
for o in s.objects:
    if o.name.startswith('道路边线'):
        o.location.x=18.85 if o.location.x>0 else -18.85; o.dimensions.x=17.2
    elif o.name.startswith('中央支柱'):
        o.dimensions.z=14; o.location.z=-5
    elif o.name.startswith('支柱底座'): o.location.z=depth+.12
floor=bpy.data.objects.get('下层地面')
if floor:
    floor.location.z=depth-.15
    # This is a neutral gray depth blockout, without lava assets or shaders.
    if floor.active_material:
        m=floor.active_material.copy(); m.name='深坑底_预演灰'; m.diffuse_color=(.12,.13,.15,1); floor.data.materials.clear(); floor.data.materials.append(m)
for name in ('板长标注','板宽厚标注'):
    o=bpy.data.objects.get(name)
    if o: o.hide_render=True; o.hide_viewport=True
s['资产采用规则']='用户补充或替换的资产优先；仅用户未提供的项目继续使用AI生成代理。不得从旧脚本整场重建覆盖用户资产。'
s['环境确认']='板长20m、宽2m、厚0.15m；两端与固定道路各留0.2m水平缝隙（中性水平时）；无活动接坡；下方深坑为岩浆危险区占位，本轮不制作岩浆。'
def surface(x,a):
    co,si=math.cos(a),math.sin(a)
    left=-10*co+.075*si; right=10*co+.075*si
    zl=2+10*si+.075*co; zr=2-10*si+.075*co
    if x<=-10.2 or x>=10.2: return 2.075
    if x<left: return 2.075+(zl-2.075)*(x+10.2)/(left+10.2)
    if x>right: return zr+(2.075-zr)*(x-right)/(10.2-right)
    return 2+.075/co-x*math.tan(a)
def pose(x,a):
    pitch=-math.atan2(surface(x+.8,a)-surface(x-.8,a),1.6)
    z=max(surface(x+math.cos(pitch)*u,a)+math.sin(pitch)*u for u in (-1.05,-.8,-.4,0,.4,.8,1.05))+.008
    return z,pitch
for o in [rig,*roots]:
    if o.animation_data: o.animation_data.action=None
s.render.fps=24; s.frame_start=1; s.frame_end=1009
for frame in range(1,1010):
    t=(frame-1)/24; a=math.radians(curve(angles,t))
    rig['倾角_度']=math.degrees(a); rig.keyframe_insert(data_path='["倾角_度"]',frame=frame,group='悬空板面受重变化')
    for i,root in enumerate(roots):
        x=curve(paths[i],t); y=curve(lanes[i],t); z,pitch=pose(x,a)
        root.location=(x,y,z); root.rotation_euler=(0,pitch,0)
        root.keyframe_insert(data_path='location',frame=frame,group='车辆动作_两次失败后爆发')
        root.keyframe_insert(data_path='rotation_euler',frame=frame,group='路面俯仰')
for marker in list(s.timeline_markers):
    if marker.camera is None and marker.name.startswith('【表演】'): s.timeline_markers.remove(marker)
beats=[(0,'初始平衡_板端小缝'),(4/speed,'1号打滑'),(8/speed,'1号留守_其他车接续'),(28.6/speed,'4号犹豫'),(30/speed,'1号让4号先走'),(31.6/speed,'4号决定冲出'),(33.4/speed,'4号离板_1号尾端急降'),(30.4,'1号第一次爬升'),(31.9,'第一次失败_滑回'),(33.2,'止住后溜_再次加油'),(34.7,'第二次失败_再次下滑'),(35.9,'逼近尾端_最后蓄力'),(36.25,'最后爆发冲刺'),(37.65,'越过中央支点'),(39.3,'冲出板端'),(40.3,'全部安全通过'),(42,'空板恢复平衡')]
for t,name in beats: s.timeline_markers.new('【表演】'+name,frame=round(t*24)+1)
plan={'angles':angles,'paths':paths,'lanes':lanes,'fps':24,'duration':42,'speed_change':1.15,'bank_inner_edge':10.2,'gap_neutral':.2,'pit_bottom':depth,'last_rider_attempts':2}
text=bpy.data.texts['动画节拍与控制计划.json']; text.clear(); text.write(json.dumps(plan,ensure_ascii=False,indent=2))
s['本轮范围']='原工程修改：悬空缝隙、深坑白模、前段速度增加15%、1号两次爬升失败后爆发；无相机，无岩浆'
s.frame_set(1); bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'duration':42,'frames':1009,'speed_change':1.15,'gap_m':.2,'asset_rule':s['资产采用规则']},ensure_ascii=True))
