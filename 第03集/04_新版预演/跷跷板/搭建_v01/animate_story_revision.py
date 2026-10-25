import bpy, math, json, os, ast
from mathutils import Vector
s=bpy.context.scene; OUT=os.path.dirname(bpy.data.filepath)
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
# Continuous monotone Hermite interpolation: preserve speed through ordinary waypoints,
# stop at holds and reversals, and prevent overshooting the authored travel distance.
def curve(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    if t>=keys[-1][0]: return keys[-1][1]
    ds=[(b[1]-a[1])/(b[0]-a[0]) for a,b in zip(keys,keys[1:])]
    slopes=[ds[0]]
    for i in range(1,len(keys)-1):
        d0,d1=ds[i-1:i+1]
        if d0*d1<=0: slopes.append(0)
        else:
            h0=keys[i][0]-keys[i-1][0]; h1=keys[i+1][0]-keys[i][0]
            w0=2*h1+h0; w1=h1+2*h0
            slopes.append((w0+w1)/(w0/d0+w1/d1))
    slopes.append(ds[-1])
    for i,((ta,a),(tb,b)) in enumerate(zip(keys,keys[1:])):
        if ta<=t<=tb:
            h=tb-ta; u=(t-ta)/h
            return (2*u**3-3*u*u+1)*a+(u**3-2*u*u+u)*h*slopes[i]+(-2*u**3+3*u*u)*b+(u**3-u*u)*h*slopes[i+1]
angles=[(0,0),(1.5,0),(2.5,-4),(3.7,-8.8),(5.5,-9.5),(7,-9.5),(8.5,-7.5),(10,-4),(11.5,-1),(12.7,.4),(14,-5),(15.5,-6),(17.5,-3),(19,-.3),(20.5,1),(22.5,-5.5),(24,-6),(26,-3),(28,0),(30.7,-.3),(31.7,.8),(32.6,1),(33.15,-1),(33.65,-7.5),(34.15,-10.4),(35,-10),(36.8,-10),(38.6,-9),(39.6,-7),(40.3,-2),(41.1,4.5),(42,7),(43,2),(44,-1),(45,.3),(46,0)]
paths=[
[(0,-15.5),(1,-13.8),(2,-9.4),(3,-6),(4,-4.2),(4.5,-4.35),(6,-6.5),(6.5,-6.7),(8,-7.2),(10,-7.4),(28,-7.4),(30,-7.4),(30.6,-7.05),(31.4,-7.05),(32.5,-7.05),(33.3,-7.1),(34.1,-8.1),(34.7,-8.3),(35.5,-7.95),(36.5,-7.2),(37.6,-6.2),(38.6,-4.9),(39.4,-3.3),(40,-.6),(40.7,3.7),(41.4,8.6),(42.1,11.6),(43.2,14.9),(46,14.9)],
[(0,-18.7),(5,-18.7),(6,-17),(7,-13.8),(8,-10.1),(9,-7.5),(10,-3.5),(11,-.5),(12,3.8),(13,7.8),(14,11.5),(15.5,17),(18,25.5),(46,25.5)],
[(0,-21.9),(9,-21.9),(11,-17.5),(12.5,-13.5),(14,-9.5),(15.5,-6.2),(17,-1.4),(18,2.2),(19.5,7.2),(21,11.2),(23,18),(25,22),(46,22)],
[(0,-25.1),(16,-25.1),(18,-20),(20,-15),(22,-9.7),(24,-5.3),(26,.1),(27.5,4.8),(28.6,6.8),(30.6,6.8),(31.1,7.15),(31.6,7.15),(32.3,8.3),(33.2,11.6),(34.4,16),(35.7,18.5),(46,18.5)]
]
lanes=[[(0,0),(2.5,0),(4,-.48),(38.6,-.48),(40.2,0),(46,0)],[(0,0),(6,0),(8,.48),(15,.48),(17,0),(46,0)],[(0,0),(11,0),(14,.48),(22,.48),(24,0),(46,0)],[(0,0),(19,0),(22,.48),(34,.48),(35.7,0),(46,0)]]
def surface(x,a):
    co,si=math.cos(a),math.sin(a)
    left=-10*co+.075*si; right=10*co+.075*si
    zl=2+10*si+.075*co; zr=2-10*si+.075*co
    if x < -14 or x > 14: return 2.075
    if x < left: return 2.075+(zl-2.075)*(x+14)/(left+14)
    if x > right: return zr+(2.075-zr)*(x-right)/(14-right)
    return 2+.075/co-x*math.tan(a)
def pose(x,a):
    pitch=-math.atan2(surface(x+.8,a)-surface(x-.8,a),1.6)
    z=max(surface(x+math.cos(pitch)*u,a)+math.sin(pitch)*u for u in (-1.05,-.8,-.4,0,.4,.8,1.05))+.008
    return z,pitch
ramps=[(-1,bpy.data.objects['入口活动接坡']),(1,bpy.data.objects['出口活动接坡'])]
def ramp_pose(sign,o,a):
    co,si=math.cos(a),math.sin(a)
    endpoint=Vector((sign*10*co+.075*si,0,2-sign*10*si+.075*co))
    bank=Vector((sign*14,0,2.075)); d=endpoint-bank
    o.location=(bank+endpoint)/2; o.scale.x=d.length
    o.rotation_euler=(0,-math.atan2(d.z,abs(d.x))*(1 if d.x>0 else -1),0)
# Remove only the previous assistant-authored actions on these six animated controls.
for o in [rig,*roots,*[o for _,o in ramps]]:
    if o.animation_data: o.animation_data.action=None
s.frame_end=1105; s.frame_start=1; s.render.fps=24
for f in range(1,1106):
    t=(f-1)/24; a=math.radians(curve(angles,t))
    rig['倾角_度']=math.degrees(a); rig.keyframe_insert(data_path='["倾角_度"]',frame=f,group='跷跷板剧情倾斜')
    for i,root in enumerate(roots):
        x=curve(paths[i],t); z,p=pose(x,a); y=curve(lanes[i],t)
        root.location=(x,y,z); root.rotation_euler=(0,p,0)
        root.keyframe_insert(data_path='location',frame=f,group='连续动作表演')
        root.keyframe_insert(data_path='rotation_euler',frame=f,group='跟随路面')
    for sign,o in ramps:
        ramp_pose(sign,o,a)
        for prop in ('location','rotation_euler','scale'): o.keyframe_insert(data_path=prop,frame=f,group='板端联动')
for marker in list(s.timeline_markers):
    if marker.camera is None and marker.name.startswith(('【动作】','【待补】')): s.timeline_markers.remove(marker)
beats=[(0,'平衡起步'),(2,'1号上板_受重倾斜'),(4,'1号打滑后溜'),(6,'2号跟进'),(8,'1号留守尾端_2号从侧边通过'),(14,'2号离板_3号接续上板'),(21,'3号通过'),(26,'4号越过支点'),(28.6,'4号犹豫_担心1号'),(30,'1号催促_让4号先走'),(31.6,'4号下定决心加速'),(33.2,'4号离板_1号一侧急速下沉'),(34.7,'1号后溜止住_加油艰难爬升'),(39.4,'1号蓄力后爆发'),(40.7,'1号冲过支点'),(43.2,'四车全部通过'),(46,'空板恢复平衡')]
for t,name in beats: s.timeline_markers.new('【表演】'+name,frame=round(t*24)+1)
s['本轮范围']='四车完整连续动作；1号最后通过；原路径保存；无摄影机'
s['剧情确认']='用户2026-10-23修正：4号犹豫，1号让其先走。4号离开后1号尾端下沉；加油艰难前行，最后爆发冲过。1号留守入口端，2/3/4沿另一侧通过。'
s['动画方法']='导演可控逐帧关键帧，非摩擦动力学仿真；长方体停顿/微动表达选择，对白意图见时间轴标记。'
s.sync_mode='FRAME_DROP'
# Store the reproducible control plan in the project, without callbacks or external runtime dependencies.
plan={'angles':angles,'paths':paths,'lanes':lanes,'fps':24,'duration':46}
text=bpy.data.texts.get('动画节拍与控制计划.json') or bpy.data.texts.new('动画节拍与控制计划.json')
text.clear(); text.write(json.dumps(plan,ensure_ascii=False,indent=2))
s.frame_set(1); bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'frames':[1,1105],'duration_seconds':46,'fps':24,'camera_count':sum(o.type=='CAMERA' for o in s.objects)},ensure_ascii=True))
