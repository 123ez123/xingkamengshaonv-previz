import bpy,math,json,os
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
data=json.load(open(os.path.join(out,'动态惊险_求解结果.json'),encoding='utf-8'))
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
body=bpy.data.objects['摩托01_长方体_车头朝+X']; label=bpy.data.objects.get('摩托01_编号')
assert not body.animation_data or not body.animation_data.action,'Preserve user body animation; review before replacing'
assert data['report']['seconds']<30 and abs(data['report']['final_angle'])<.001
assert data['report']['convoy_empty_frames']==0
for o in [rig,*roots]:
    if o.animation_data: o.animation_data.action=None
rig['机械限位_度']=26; rig.id_properties_ui('倾角_度').update(min=-26,max=26)
rig['中央回正弹簧_Nm每弧度']=data['parameters']['spring_Nm_per_rad']
rig['受重阻尼_Nms']=data['parameters']['damping_loaded_Nms']; rig['空载回正阻尼_Nms']=data['parameters']['damping_empty_Nms']
rig['倾角求解']='载荷与惯性 + 中央弹性回正 + 限位回弹 + 油门脉冲；空载阻尼收稳，不在受重时强行归零'
beam=bpy.data.objects.get('限位承托横梁')
if beam: beam.location.z=1.0
for o in s.objects:
    if o.name.startswith('铰链限位块_'):
        side=1 if o.location.x>0 else -1
        o.location.z=2-math.tan(math.radians(26))-.075/math.cos(math.radians(26))-.15
        o.scale.z=.30; o.rotation_euler.y=math.radians(26*side)
        o['用途']='26度弹性止挡；回弹而非长期卡死'
col=bpy.data.collections.get('06_中央铰链限位')
for y in (-1.52,1.52):
    name=f'中央回正机构_扭簧座_{y}'
    if bpy.data.objects.get(name): continue
    mesh=bpy.data.meshes.new(name); verts=[]
    for yy in (-.09,.09):
        for j in range(32):
            a=j*math.tau/32; verts.append((.32*math.cos(a),yy,.32*math.sin(a)))
    faces=[tuple(range(31,-1,-1)),tuple(range(32,64))]+[(j,(j+1)%32,(j+1)%32+32,j+32) for j in range(32)]
    mesh.from_pydata(verts,[],faces); mesh.update(); o=bpy.data.objects.new(name,mesh); col.objects.link(o); o.location=(0,y,2)
    mesh.materials.append(bpy.data.materials['支座_深灰']); o['用途']='中央弹性回正机构简模，解释空板恢复水平的回正力'
base_z=body.location.z
body['动态类型']='持续加油：前冲/后滑的主控运动 + 车身悬架轻微起伏，不是随机整体悬浮'
for f,row in enumerate(data['frames'],1):
    t=row['t']; rig['倾角_度']=row['angle']; rig.keyframe_insert(data_path='["倾角_度"]',frame=f,group='弹性动态跷跷板')
    for root,p in zip(roots,row['poses']):
        root.location=(p['x'],p['y'],p['z']); root.rotation_euler=(0,p['pitch'],0)
        root.keyframe_insert(data_path='location',frame=f,group='惊险动作_保持原后段节拍')
        root.keyframe_insert(data_path='rotation_euler',frame=f,group='车身俯仰')
    engine_on=row['poses'][0]['mode']=='board'
    bob=(.035+.012*math.sin(math.tau*3*t)) if engine_on else 0
    pitch=(.013*math.sin(math.tau*1.5*t)+.006*math.sin(math.tau*3*t)) if engine_on else 0
    body.location.z=base_z+bob; body.rotation_euler.y=pitch
    body.keyframe_insert(data_path='location',frame=f,group='持续油门_悬架轻动'); body.keyframe_insert(data_path='rotation_euler',frame=f,group='持续油门_车头起伏')
    if label:
        label.location.z=1.115+bob; label.keyframe_insert(data_path='location',frame=f,group='编号随车身')
s.frame_start=1; s.frame_end=len(data['frames']); s.render.fps=24
for m in list(s.timeline_markers):
    if m.camera is None and m.name.startswith('【表演】'): s.timeline_markers.remove(m)
def compressed(t): return t*.88 if t<=15 else t-1.8
beats=[(0,'平衡起步'),(compressed(1.8),'上板受重_大幅摇摆'),(compressed(3.5),'1号打滑_持续加油'),(5.33,'紧凑车队接续'),(compressed(12.3),'4号犹豫'),(compressed(14),'1号让4号先走'),(14,'4号离板_1号尾端回落'),(15,'第一次艰难爬升'),(16.55,'第一次滑回'),(17.55,'第二次爬升'),(19.2,'再次滑回_逼近尾端'),(20.5,'最后发力'),(22.46,'加速飞过_保持快速节奏'),(23.08,'1号落地安全'),(25.3,'车辆收稳_空板回正'),(29.5,'全员通过_板面平衡')]
for t,name in beats: s.timeline_markers.new('【表演】'+name,frame=round(t*24)+1)
plan=bpy.data.texts['动画节拍与控制计划.json']; plan.clear(); plan.write(json.dumps({'duration':29.5,'fps':24,'angles':[[r['t'],r['angle']] for r in data['frames']],'physics':data['parameters'],'method':'load_inertia_elastic_centering'},ensure_ascii=False,indent=2))
notes=bpy.data.texts['物理求解说明与核验.json']; notes.clear(); notes.write(json.dumps({'parameters':data['parameters'],'report':data['report'],'limits':'中央回正机构为本次新设定；车辆牵引和飞跃为预演控制，非完整轮胎仿真。'},ensure_ascii=False,indent=2))
s['本轮范围']='29.5秒；大倾角持续回摆；1号持续油门轻动；两次失败后爆发；最终空板平衡；无相机'
s['动画方法']='载荷/惯性驱动 + 弹性回正/限位回弹。空板平衡由中央回正机构实现；车辆动力为预演控制。'
s.frame_set(1); bpy.context.view_layer.update()
for screen in bpy.data.screens:
    for area in screen.areas: area.tag_redraw()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps({'saved':bpy.data.filepath,'frames':s.frame_end,'duration':29.5,'max_tilt':data['report']['max_angle_degrees'],'final_tilt':data['report']['final_angle'],'last_flight_duration':data['report']['flights'][0]['duration']},ensure_ascii=True))
