import bpy,math,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_Seedance参考预演_重做_v04.blend'))
s=bpy.context.scene
cam=bpy.data.objects['CAM_05_报复重新占上风'];cam.data.lens=35;foc=cam.data.dof.focus_object
p0=Vector((4.45,3.5,0));root=bpy.data.objects['桃子_整体移动'];fw=root.matrix_world.to_quaternion()@Vector((0,1,0));ri=Vector((fw.y,-fw.x,0))
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
report=[]
for f in range(313,385):
    s.frame_set(f);bpy.context.view_layer.update();u=ease((f-354)/30)
    head=bpy.data.objects['桃子_头部朝向'].matrix_world.translation.copy();mic=bpy.data.objects['魔法麦克风_顶'].matrix_world.translation.copy()
    p=p0+fw*(2.35-.45*u)+ri*.45+Vector((0,0,1.47))
    t=head.lerp(mic,.50*(1-u)+.20*u)
    cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();foc.location=head
    for prop in ['location','rotation_euler']:cam.keyframe_insert(data_path=prop,frame=f)
    foc.keyframe_insert(data_path='location',frame=f);bpy.context.view_layer.update()
    coords={n:list(world_to_camera_view(s,cam,v)) for n,v in [('head',head),('microphone',mic)]}
    if any(not(.06<v[0]<.94 and .08<v[1]<.92 and v[2]>0) for v in coords.values()):raise RuntimeError('05 missing causal evidence '+str((f,coords)))
    report.append({'frame':f,'projection':coords})
cam['镜头意图']='先同框看见麦克风从低位重新抬起，354帧后才推近失控的桃子；运动服务于再次失控'
rows=json.loads((P/'新版镜头表.json').read_text(encoding='utf-8'));rows[4]['lens']=35;rows[4]['motive']=cam['镜头意图']
(P/'新版镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'05镜因果构图逐帧核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
s['制作状态']='2026-10-15重做可审版；不是Seedance已生成结果；情绪与自然肢体由正式资产与提示词完成'
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['name']]
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-1_Seedance参考预演_重做_v05.blend'),relative_remap=False)
dst=P/'构图终查_v05';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for f in [313,337,354,370,384]:
    s.frame_set(f);s.render.filepath=str(dst/('05_%04d.png'%f));bpy.ops.render.render(write_still=True)
print('FINAL_REFERENCE_SAVED')
