import bpy,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_摄影机与临时对白_v04.blend'
if OUT.exists():raise RuntimeError('Preserve existing output')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v03.blend'))
s=bpy.context.scene;rows=json.loads((P/'新版摄影机_v03_镜头清单.json').read_text(encoding='utf-8'))
r=rows[13];cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object;fox=bpy.data.objects['粉桃_整体移动']
for f in range(r['start'],r['end']+1):
    s.frame_set(f);t=fox.matrix_world@Vector((0,.025,.14));p=t+Vector((-.45,-.9,.1))
    cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');fo.location=t
    cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
for st in s.sequence_editor.strips:
    if st.type=='SOUND':st.sound.filepath=bpy.path.relpath(st.sound.filepath)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
s['当前交付']='摄影机与临时对白v04；34镜/62秒'
bpy.data.texts['分镜与临时对白说明'].write('\nv04：14镜从粉桃侧后跟随，避免求援启动帧被桃子挡住；声音采用打包数据及本项目相对路径。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
(P/'新版摄影机_v04_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
for tag,f in [('a',433),('b',442),('c',451)]:
    s.frame_set(f);s.camera=cam;s.render.resolution_x=640;s.render.resolution_y=360
    folder=P/'审核帧_v04';folder.mkdir(exist_ok=True)
    s.render.filepath=str(folder/('14_'+tag+'_'+str(f)+'.png'));bpy.ops.render.render(write_still=True)
print('FINAL_V04_SAVED')
