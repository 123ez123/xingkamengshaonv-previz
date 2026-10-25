import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v05.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def frame(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def key(o,prop,val,f):setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
o=bpy.data.objects['桃子_头部朝向']
for f,yaw in [(frame(16,.8),math.pi),(frame(16,1),0),(frame(17),0)]:o.rotation_euler.z=yaw;o.keyframe_insert('rotation_euler',frame=f)
for idx,who in enumerate(['粉桃','冰果','紫珞']):
    o=bpy.data.objects[who+'_整体移动'];theta=math.atan2(-math.cos(idx*math.tau/3),math.sin(idx*math.tau/3))
    for f,yaw in [(1,math.pi),(frame(26,1),math.pi),(frame(27),0),(frame(80),0),(frame(81),theta),(s.frame_end,theta)]:key(o,'rotation_euler',(0,0,yaw),f)
for i,who,distance in [(17,'桃子',1.95),(78,'粉桃',.58),(79,'粉桃',.58)]:
    r=R[i];cam=bpy.data.objects[r['camera']];cam.rotation_mode='QUATERNION'
    s.frame_set(r['start']);bpy.context.view_layer.update();head=bpy.data.objects[who+'_头部朝向'];q=head.matrix_world.to_quaternion();offset=(q@Vector((0,-1,0)))*distance+(q@Vector((1,0,0)))*(.34 if i==17 else .15)+Vector((0,0,.12 if i==17 else .09))
    for f in sorted(set([r['start'],r['end']]+list(range(r['start'],r['end']+1,6)))):
        s.frame_set(f);bpy.context.view_layer.update();target=head.matrix_world.translation.copy();key(cam,'location',target+offset,f);key(cam,'rotation_quaternion',(-offset).to_track_quat('-Z','Y'),f);key(cam.data.dof.focus_object,'location',target,f)
bg=s.world.node_tree.nodes['Background'].inputs['Strength']
for f,v in [(1,.36),(frame(26),0),(frame(26,1),0),(frame(27),.36)]:bg.default_value=v;bg.keyframe_insert('default_value',frame=f)
for o in bpy.data.objects:
    for fc in curves(o):
        for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v06_可审工程';s['内部粗剪说明']='低清节拍审核；无正式歌曲与歌舞表演；Workbench不呈现真实投光/景深'
s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v06.blend'))
try:
    bpy.ops.sound.mixdown(filepath=str(EP/'06_输出/审核材料/全片临时混音.wav'),container='WAV',codec='PCM',format='S16',mixrate=22050,channels='STEREO',accuracy=1024)
    print('MIXDOWN_OK',flush=True)
except Exception as e:print('MIXDOWN_ERROR',repr(e),flush=True)
(OUT/'v06修正记录.json').write_text(json.dumps(['桃子发现网络精灵后在下镜前转回，避免整镜背脸','萌宠战斗/表演/聚拢三个方向各有保持键','17/78/79镜依实际脸向重定位','黑场环境亮度归零'],ensure_ascii=False,indent=2),encoding='utf-8')
print('V06_SAVED',flush=True)
