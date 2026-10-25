import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v06.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
for i in [29,32,35,39]:
    r=R[i];cam=bpy.data.objects[r['camera']];cam.rotation_mode='QUATERNION'
    speaker={32:'桃子',35:'欧阳雪',39:'严诺一'}.get(i)
    if speaker:r['view']=speaker;r['style']='close';r['subject']=speaker;r['motive']='发令者近景→网络精灵回应，避免宽全景中寻找说话对象';r['lens']=65;cam.data.lens=65
    for f in sorted(set([r['start'],r['end']]+list(range(r['start'],r['end']+1,6)))):
        s.frame_set(f);bpy.context.view_layer.update()
        if i==29:
            target=sum((bpy.data.objects[w+'_头部朝向'].matrix_world.translation for w in ['桃子','欧阳雪','严诺一']),Vector())/3;pos=target+Vector((0,-7.2,.4));cam.data.lens=40;r['lens']=40
        else:target=bpy.data.objects[speaker+'_头部朝向'].matrix_world.translation.copy();pos=target+Vector((.34,-1.95,.12))
        key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(cam.data.dof.focus_object,'location',target,f)
    cam['角色视角']=r['view'];cam['运动动机']=r['motive']

newmovie=REVIEW/'第29集_内部带声粗剪_v07.mp4'
if not newmovie.exists():shutil.copy2(REVIEW/'第29集_内部带声粗剪_v06.mp4',newmovie)
review=bpy.data.scenes.new('审核剪辑_带声粗剪');review.render.fps=24;review.frame_start=1;review.frame_end=s.frame_end;review.render.resolution_x=384;review.render.resolution_y=216;review.render.resolution_percentage=100;review.view_settings.view_transform='Standard'
ed=review.sequence_editor_create();v=ed.strips.new_movie('内部Workbench粗剪_无正式歌曲',str(newmovie),1,1);v.filepath=bpy.path.relpath(str(newmovie),start=str(OUT));a=ed.strips.new_sound('粗剪已混音',str(newmovie),2,1);a.sound.filepath=bpy.path.relpath(str(newmovie),start=str(OUT));review.render.use_sequencer=True
for r in rows:review.timeline_markers.new('%02d_%s'%(r['id'],r['title']),frame=r['start'])
review['用途']='正常速度审看内部粗剪；原始3D和35轨声音在第29集_连续预演场景';review['采样说明']='常规段12fps源；攻击/接触等指定区间及切镜边界保留实际帧点，输出24fps';review['后期过渡']='41镜开头0.5秒歌舞叠化至幕墙，仅在审核片中体现'
text=bpy.data.texts.new('00_先读我_第29集');text.write('第29集可审工程v07\n84镜，7599帧，24fps，316.625秒\n主场景：第29集_连续预演。审核剪辑场景：审核剪辑_带声粗剪。\n人形精灵1.55m、悬浮约0.30m，冰麒麟为人形；三萌宠约0.20m。\n35条临时声音与6张正式身份参考、中文字体打包。审核MP4引用本集相对路径，请保留第29集文件夹结构。\n没有正式歌曲/歌词/精细舞蹈/最终角色表演。其他正式造型与场景参考缺项见02_资产清单。\n可在时间轴新建普通【修改】标记，勿移动原相机切镜标记。\n已做技术筛查与实际截图检查，不宣称人类整段实时看听验收或Seedance还原通过。\n')
s['当前版本']='v07_可审交付';s['最后修改']='29镜收全三人；32/35/39改发令者近景；附相对路径审核剪辑场景'
s.sync_mode='AUDIO_SYNC'
if hasattr(s,'use_audio_scrub'):s.use_audio_scrub=True
for o in bpy.data.objects:o.select_set(False)
bpy.context.window.scene=s;s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']]
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
    if area.type=='DOPESHEET_EDITOR':
        try:
            region=next(x for x in area.regions if x.type=='WINDOW')
            with bpy.context.temp_override(area=area,region=region):bpy.ops.action.view_all()
        except Exception:pass
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v07.blend'))
(OUT/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v07修正记录.json').write_text(json.dumps({'shots':[29,32,35,39],'changes':['29镜收全三人脸部','32/35/39由全景改发令者近景，接对应精灵回应','新增带声审核剪辑场景，引用本集相对路径MP4'],'unchanged':'演员/动作/声音时序及总长保持v06'},ensure_ascii=False,indent=2),encoding='utf-8')
print('V07_FINAL_SAVED',flush=True)
