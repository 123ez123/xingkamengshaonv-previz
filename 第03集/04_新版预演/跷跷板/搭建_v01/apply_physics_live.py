import bpy,math,json,os
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
data=json.load(open(os.path.join(out,'物理求解结果.json'),encoding='utf-8'))
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
assert data['report']['new_false_level_frames']==0
assert data['report']['convoy_contact_gaps']==0
for name in ('入口路基','出口路基'):
    o=bpy.data.objects[name]; size=max(v.co.y for v in o.data.vertices)-min(v.co.y for v in o.data.vertices)
    o.scale.y=12/size; o['地面宽度_米']=12.0
for o in s.objects:
    if o.name.startswith('道路边线'): o.location.y=5.6 if o.location.y>0 else -5.6
# Visible hinge travel stops make the +/-12-degree contact limit explicit.
collection=bpy.data.collections.get('06_中央铰链限位')
if collection is None:
    collection=bpy.data.collections.new('06_中央铰链限位'); s.collection.children.link(collection)
def block(name,loc,dims):
    o=bpy.data.objects.get(name)
    if o is None:
        mesh=bpy.data.meshes.new(name)
        vertices=[(x,y,z) for x in (-.5,.5) for y in (-.5,.5) for z in (-.5,.5)]
        faces=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
        mesh.from_pydata(vertices,[],faces); mesh.update(); o=bpy.data.objects.new(name,mesh); collection.objects.link(o)
        o.data.materials.append(bpy.data.materials['支座_深灰'])
    o.location=loc; o.scale=dims; return o
block('限位承托横梁',(0,0,1.37),(2.7,2.7,.22))
for side in (-1,1):
    for y in (-.87,.87):
        top=2-math.tan(math.radians(12))-.075/math.cos(math.radians(12))
        o=block(f'铰链限位块_{side}_{y}',(side,y,top-.09),(.28,.22,.18))
        o.rotation_euler.y=math.radians(12*side)
        o['用途']='中央铰链机械止挡，限制板端行程；不连接两岸'
for o in [rig,*roots]:
    if o.animation_data: o.animation_data.action=None
rig['板体质量_kg']=data['parameters']['board_mass_kg']; rig['每车含骑手质量_kg']=data['parameters']['bike_mass_kg']
rig['转动惯量_kg_m2']=data['parameters']['inertia_kg_m2']; rig['转轴阻尼_Nms']=data['parameters']['damping_Nms']
rig['机械限位_度']=12.0; rig.id_properties_ui('倾角_度').update(min=-12,max=12)
rig['倾角求解']='车重力矩 + 板车转动惯量 + 移动质量项 + 牵引反作用 + 着陆/离板角动量；576Hz积分后烘焙；无回正弹簧'
for frame,row in enumerate(data['frames'],1):
    rig['倾角_度']=row['angle']; rig.keyframe_insert(data_path='["倾角_度"]',frame=frame,group='载荷与惯性求解')
    for root,pose in zip(roots,row['poses']):
        root.location=(pose['x'],pose['y'],pose['z']); root.rotation_euler=(0,pose['pitch'],0)
        root.keyframe_insert(data_path='location',frame=frame,group='紧凑车队_贴板与弹道')
        root.keyframe_insert(data_path='rotation_euler',frame=frame,group='车身俯仰')
s.frame_start=1; s.frame_end=len(data['frames']); s.render.fps=24
for m in list(s.timeline_markers):
    if m.camera is None and m.name.startswith('【表演】'): s.timeline_markers.remove(m)
beats=[(0,'平衡起步'),(1.8,'1号上板_单侧受重下沉'),(3.5,'1号打滑后溜'),(5.5,'2号跟进_3号4号紧接'),(8.5,'四车同时受重_力矩连续变化'),(10,'前方载荷增大_惯性回摆'),(12.3,'4号犹豫留在对侧'),(14,'1号示意4号先走'),(15.3,'4号离板_只剩1号'),(16.8,'板面倒向1号_第一次爬升'),(18.35,'第一次爬升失败'),(19.35,'第二次爬升'),(21,'再次后溜'),(22.3,'最后发力'),(24,'1号越过支点'),(25.5,'1号冲出并落地'),(29,'空板按惯性停稳_不强制回平')]
for t,name in beats: s.timeline_markers.new('【表演】'+name,frame=round(t*24)+1)
plan=bpy.data.texts['动画节拍与控制计划.json']; plan.clear()
plan.write(json.dumps({'duration':31,'fps':24,'paths':data['paths'],'lanes':data['lanes'],'angles':[[r['t'],r['angle']] for r in data['frames']],'method':'load_driven_hinge','physics':data['parameters']},ensure_ascii=False,indent=2))
notes=bpy.data.texts.get('物理求解说明与核验.json') or bpy.data.texts.new('物理求解说明与核验.json')
notes.clear(); notes.write(json.dumps({'parameters':data['parameters'],'report':data['report'],'limits':'车重与板体重量为预演暂定参数；车辆加速/打滑/跳缝为编排控制，不是完整轮胎/发动机动力学。板面倾角来自载荷积分。'},ensure_ascii=False,indent=2))
s['本轮范围']='地面加宽到12米；2/3/4连续接续；载荷力矩与转动惯性驱动板面；原工程保存，无摄影机'
s['动画方法']='板面为载荷驱动铰链积分烘焙；车辆行驶和动力跳缝为预演控制；不再强制过缝归零或空板自动回正'
s.frame_set(1); bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'frames':s.frame_end,'fps':24,'ground_width':12,'no_false_level':True,'convoy_gaps':0},ensure_ascii=True))
