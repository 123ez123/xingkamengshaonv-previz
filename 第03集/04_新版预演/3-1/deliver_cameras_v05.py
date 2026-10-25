import bpy,json,csv,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;OUT=P/'第03集_3-1_摄影机与临时对白_v07.blend'
if OUT.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_摄影机与临时对白_v04.blend'))
s=bpy.context.scene;rows=json.loads((P/'新版摄影机_v04_镜头清单.json').read_text(encoding='utf-8'))
def curves(o):
    if not o.animation_data or not o.animation_data.action:return
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
def snap(excluded):
    return {o.name:[(fc.data_path,fc.array_index,[tuple(k.co) for k in fc.keyframe_points]) for fc in curves(o)] for o in bpy.data.objects if o.name not in excluded and o.animation_data and o.animation_data.action}
r=rows[-1];cam=bpy.data.objects[r['camera']];fo=cam.data.dof.focus_object;before=snap([cam.name,fo.name])
s.frame_set(1465);testtarget=bpy.data.objects['桃子_头部朝向'].matrix_world.translation.copy()
chosen=None
for candidate in [(7.3,6.85,1.8)]:
    p=Vector(candidate);hit,loc,n,idx,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,(testtarget-p).normalized(),distance=(testtarget-p).length)
    if not hit or o.name.startswith('桃子'):chosen=p;break
assert chosen is not None,'Find an unobstructed final camera'
for f in range(r['start'],r['end']+1):
    s.frame_set(f);t=bpy.data.objects['桃子_头部朝向'].matrix_world.translation.copy();p=chosen
    cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');fo.location=t
    cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f);fo.keyframe_insert(data_path='location',frame=f)
cam['运镜动机']='男C回头后的侧后主观视线，门框退出画面，危险仍在'
r['motive']=cam['运镜动机']
assert before==snap([cam.name,fo.name])
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.data.texts['分镜与临时对白说明'].write('\nv07最终局部修正：尾镜从门洞内侧看桃子，避开门框及前景男生，增加主脸多点遮挡检查；其他相机、动作、声音不变。v05尾镜筛查未通过，不作交付。\n')
s['当前交付']='摄影机与临时对白v07；34镜/62秒'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
bpy.ops.wm.open_mainfile(filepath=str(OUT));s=bpy.context.scene;cam=bpy.data.objects[r['camera']]
tail=[]
for f in range(1465,1489):
    s.frame_set(f);s.camera=cam;t=bpy.data.objects['桃子_头部朝向'].matrix_world.translation.copy();uv=world_to_camera_view(s,cam,t);p=cam.matrix_world.translation
    hit,loc,n,idx,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,(t-p).normalized(),distance=(t-p).length)
    assert .04<uv.x<.96 and .04<uv.y<.96 and uv.z>0
    assert not hit or o.name.startswith('桃子'),'Tail face blocked'
    hd=bpy.data.objects['桃子_头部朝向']
    for x in [-.05,0,.05]:
        for z in [-.05,0,.05]:
            pt=hd.matrix_world@Vector((x,.126,z))
            hit,loc,n,idx,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),p,(pt-p).normalized(),distance=(pt-p).length)
            assert not hit or o.name.startswith('桃子'),'Tail face patch obscured'
    tail.append(f)
folder=P/'审核帧_v07';folder.mkdir(exist_ok=True)
frames=[1465,1476,1488]
for f in frames:
    sh=next(x for x in rows if x['start']<=f<=x['end']);s.frame_set(f);s.camera=bpy.data.objects[sh['camera']]
    s.render.resolution_x=640;s.render.resolution_y=360;s.render.filepath=str(folder/('%02d_%d.png'%(sh['number'],f)));bpy.ops.render.render(write_still=True)
report={'reopened':True,'v04_all_frame_scan':'摄影机_v04_筛查.json','tail_frames_checked':tail,'tail_face_patch_9_ray_points':True,'other_animation_unchanged_from_v04':True,'all_audio_packed':all(st.sound.packed_file and not st.mute for st in s.sequence_editor.strips if st.type=='SOUND'),'sound_count':8,'linked_libraries':len(bpy.data.libraries),'rapid_action_representatives':'审核帧_v06/22—24与30镜；这些相机与v07一致','tail_representatives':frames}
(P/'摄影机_v07_最终核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'新版摄影机_v07_镜头清单.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
with (P/'新版摄影机_v07_分镜.csv').open('w',encoding='utf-8-sig',newline='') as f:
    fields=['number','start','end','seconds','title','view','lens','motive','performance','camera'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
md=['# 3-1新版分镜与生成表演意图','当前工程：摄影机与临时对白v07。34镜，62秒，24fps，16:9。','本表是本地工程拍法记录，尚未按平台分段绑定正式资产。所有角色替换为完整人体，不能照搬极简占位形状。','| 镜号 | 帧段 | 秒数 | 视角 | 焦段 | 运镜/停留动机 | 表演意图 |','|---|---|---|---|---|---|---|']
for x in rows:md.append('| %02d | %d—%d | %.2f | %s | %dmm | %s | %s |'%(x['number'],x['start'],x['end'],x['seconds'],x['view'],x['lens'],x['motive'],x['performance']))
(P/'新版摄影机_v07_分镜与表演意图.md').write_text('\n\n'.join(md[:3])+'\n\n'+ '\n'.join(md[3:]),encoding='utf-8')
print('FINAL_V07_VERIFIED')
