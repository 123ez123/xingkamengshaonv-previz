import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_02_18_'));c.animation_data_clear();c.data.lens=45;c.data.dof.use_dof=False
for f in [559,582]:
 c.location=(1.2,-.8,1.85);c.rotation_euler=(Vector((0,-5,1.43))-c.location).to_track_quat('-Z','Y').to_euler();c.keyframe_insert(data_path='location',frame=f);c.keyframe_insert(data_path='rotation_euler',frame=f)
for s in bpy.data.scenes:s.frame_set(1)
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜'];bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v013.blend'))
shots=json.loads((R/'00_项目交接/镜头清单_v012.json').read_text(encoding='utf-8'))
for sh in shots:
 if sh['镜号']=='02_18':sh['焦段']=45;sh['运镜动机']='给三宠各自肩外弧跳留出空间，三张主脸和三宠同时可读'
(R/'00_项目交接/镜头清单_v013.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')
d=R/'05_内部审核/v013_代表帧';d.mkdir(exist_ok=True)
for sh in shots:
 ss=bpy.data.scenes[sh['场']];bpy.context.window.scene=ss;ss.render.resolution_percentage=67;ss.render.use_sequencer=False
 for label,f in [('a',sh['起帧']+1),('m',(sh['起帧']+sh['止帧'])//2),('z',sh['止帧']-1)]:
  ss.frame_set(f);ss.render.filepath=str(d/(sh['镜号']+'_'+label+'.png'));bpy.ops.render.render(write_still=True)
print('MOTION_SAMPLES_DONE')
