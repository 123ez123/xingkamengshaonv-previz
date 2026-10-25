import bpy, math, json, os
from mathutils import Vector, Matrix
s=bpy.context.scene
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']
assert not rig.animation_data.action if rig.animation_data else True
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
assert all(not o.animation_data or not o.animation_data.action for o in roots), 'Existing user animation: do not overwrite'
OUT=os.path.dirname(bpy.data.filepath)
fps=24
def curve(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    if t>=keys[-1][0]: return keys[-1][1]
    for (ta,a),(tb,b) in zip(keys,keys[1:]):
        if ta<=t<=tb:
            u=(t-ta)/(tb-ta)
            # Smooth stops and reversals; continuous position, no interpolation overshoot.
            u=u*u*(3-2*u)
            return a+(b-a)*u
angles=[(0,0),(1.5,0),(2.5,-4),(3.7,-8.8),(5.5,-9.5),(7,-9.5),(8,-8),(9,-5),(10,-2),(11,1),(12,2),(13,4.5),(14,6.5),(15,4),(16,1),(17,-.7),(18.5,.3),(20,0)]
paths=[
 [(0,-15.5),(1,-13.8),(2,-9.4),(3,-6),(4,-4.2),(4.5,-4.35),(6,-6.5),(6.5,-6.7),(7.3,-5.6),(8.3,-2.6),(9.5,.8),(10.5,4),(11.5,6.5),(12.7,7),(13.6,8.2),(14.5,11.5),(16,17),(18,24),(20,24)],
 [(0,-18.7),(5,-18.7),(6,-17),(7,-13.8),(8,-10.1),(9,-8),(10,-5.8),(11.3,-3),(12.5,-.5),(13.4,2.2),(14.5,6),(15.5,10.5),(17,15.8),(19.5,20),(20,20)],
 [(0,-21.9),(20,-21.9)],[(0,-25.1),(20,-25.1)]
]
# Extend the end gaps into useful hinged approach plates while preserving outer road limits.
for name,sign in [('入口路基',-1),('出口路基',1)]:
    o=bpy.data.objects[name]; o.location.x=sign*20.75; o.dimensions.x=13.5
for o in s.objects:
    if o.name.startswith('道路边线'): o.location.x=20.75 if o.location.x>0 else -20.75; o.dimensions.x=13.4
col=bpy.data.collections.new('05_活动接坡_动画联动'); s.collection.children.link(col)
ramps=[]
for sign in (-1,1):
    mesh=bpy.data.meshes.new('活动接坡网格')
    vertices=[(x,y,z) for x in (-.5,.5) for y in (-1,1) for z in (-.075,0)]
    faces=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
    mesh.from_pydata(vertices,[],faces); mesh.update()
    o=bpy.data.objects.new('入口活动接坡' if sign<0 else '出口活动接坡',mesh); col.objects.link(o)
    o.data.materials.append(bpy.data.materials['板面_浅灰']); ramps.append((sign,o))
def surface(x,a):
    # Surface plane uses board top, including its thickness, not the central axis.
    co,si=math.cos(a),math.sin(a)
    left=-10*co+.075*si; right=10*co+.075*si
    zl=2+10*si+.075*co; zr=2-10*si+.075*co
    if x < -14 or x > 14: return 2.075
    if x < left: return 2.075+(zl-2.075)*(x+14)/(left+14)
    if x > right: return zr+(2.075-zr)*(x-right)/(14-right)
    return 2+.075/co-x*math.tan(a)
def pose(x,a):
    pitch=-math.atan2(surface(x+.8,a)-surface(x-.8,a),1.6)
    # Lift only enough to keep the flat rectangular proxy above the road at grade changes.
    z=max(surface(x+math.cos(pitch)*u,a)+math.sin(pitch)*u for u in (-1.05,-.8,-.4,0,.4,.8,1.05))+.008
    return z,pitch
def ramp_pose(sign,o,a):
    co,si=math.cos(a),math.sin(a)
    endpoint=Vector((sign*10*co+.075*si,0,2-sign*10*si+.075*co))
    bank=Vector((sign*14,0,2.075))
    d=endpoint-bank
    o.location=(bank+endpoint)/2; o.scale.x=d.length
    o.rotation_euler=(0,-math.atan2(d.z,abs(d.x))*(1 if d.x>0 else -1),0)
for i,root in enumerate(roots,1):
    label=bpy.data.objects.get(f'摩托{i:02d}_编号')
    if label:
        label.matrix_parent_inverse=Matrix.Identity(4); label.location=(0,0,1.115)
    root['动画说明']='烘焙逐帧位置与坡面俯仰；不使用物理仿真'
s.render.fps=24; s.frame_start=1; s.frame_end=481
for frame in range(1,482):
    t=(frame-1)/fps; a=math.radians(curve(angles,t))
    rig['倾角_度']=math.degrees(a); rig.keyframe_insert(data_path='["倾角_度"]',frame=frame,group='跷跷板倾斜')
    for i,root in enumerate(roots):
        x=curve(paths[i],t); z,pitch=pose(x,a)
        root.location=(x,0,z); root.rotation_euler=(0,pitch,0)
        root.keyframe_insert(data_path='location',frame=frame,group='沿道路连续运动')
        root.keyframe_insert(data_path='rotation_euler',frame=frame,group='跟随坡面俯仰')
    for sign,o in ramps:
        ramp_pose(sign,o,a)
        for prop in ('location','rotation_euler','scale'): o.keyframe_insert(data_path=prop,frame=frame,group='连接固定道路与板端')
events=[(1,'【动作】初始平衡_1号准备'),(49,'【动作】1号上板_入口端下压'),(97,'【动作】1号失去抓地'),(145,'【动作】1号后溜_2号跟进'),(193,'【动作】2号上板_1号重新冲坡'),(229,'【动作】1号越过支点_配重趋于平衡'),(301,'【动作】2号接近支点'),(349,'【动作】两车依次通过'),(481,'【待补】3号4号配合待用户说明')]
for frame,name in events: s.timeline_markers.new(name,frame=frame)
s['本轮范围']='1号2号连续动作；3号4号待用户补充；无摄影机；同原工程保存'
s['动画方法']='受控关键帧表演，不是车辆动力学或摩擦仿真。第二辆跟进后，第一辆加油越过支点，前后配重使板面趋平。'
s.sync_mode='FRAME_DROP'
s.frame_set(1); bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'frames':[1,481],'fps':24,'cameras':len([o for o in s.objects if o.type=='CAMERA']),'phase':'first_pair'},ensure_ascii=True))
