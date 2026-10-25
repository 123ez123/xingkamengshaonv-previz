import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_02_18_'));c.data.lens=42
c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_02_11_'));c.animation_data_clear();c.data.lens=43;c.data.dof.use_dof=False
h=s.objects['桃子_目光']
for f in range(263,283,2):
 s.frame_set(f);bpy.context.view_layer.update();q=h.matrix_world.translation+Vector((0,0,.03));p=q+Vector((-.54,1.7172,.65));c.location=p;c.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler();c.keyframe_insert(data_path='location',frame=f);c.keyframe_insert(data_path='rotation_euler',frame=f)
for s in bpy.data.scenes:s.frame_set(1);s['版本']='v014 悬浮动态、萌宠位移与带声预演'
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜'];bpy.data.texts['v012_悬浮萌宠与声音'].write('\n当前交付v014。修正夹击近景的双眼遮挡、粉桃回应跳动的画框余量。对白21条、26个打包音源，临时声音非正式配音；无词旋律仅为歌声位置提示。\n');bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v014.blend'))
shots=json.loads((R/'00_项目交接/镜头清单_v013.json').read_text(encoding='utf-8'))
for sh in shots:
 if sh['镜号']=='02_18':sh['焦段']=42
 if sh['镜号']=='02_11':sh['焦段']=43;sh['运镜动机']='从黑雾侧方贴住桃子的退无可退反应，留出肩宠空间'
(R/'00_项目交接/镜头清单_v014.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')

