import bpy,json,hashlib,wave,io
from pathlib import Path
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料';movie=REV/'第29集_最终预演_带声.mp4';assert movie.exists()
media=json.loads((REV/'最终视频核验.json').read_text(encoding='utf-8'));assert media['full_decode_ok'] and media['output_frames']==7455
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v16.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s;rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'))
review=bpy.data.scenes['审核剪辑_带声粗剪'];ed=review.sequence_editor_create()
for strip in list(ed.strips):ed.strips.remove(strip)
v=ed.strips.new_movie('最终预演_逐帧24fps',str(movie),1,1);a=ed.strips.new_sound('最终预演_临时对白与节拍',str(movie),2,1)
v.filepath=bpy.path.relpath(str(movie),start=str(OUT));a.sound.filepath=bpy.path.relpath(str(movie),start=str(OUT));review.frame_start=1;review.frame_end=7455;review.render.fps=24;review.render.fps_base=1;review.render.resolution_x=480;review.render.resolution_y=270;review.render.use_sequencer=True
for m in list(review.timeline_markers):review.timeline_markers.remove(m)
for r in rows:
    review.timeline_markers.new('%03d_%s'%(r['id'],r['title']),frame=r['start']);cam=bpy.data.objects[r['camera']];cam['角色视角']=r['view'];cam['运动动机']=r['motive'];cam['帧段']=[r['start'],r['end']];cam.data.passepartout_alpha=1
review['采样说明']='7455帧独立渲染/合成，24fps，480×270；Workbench预览不显示实际Eevee景深与投光。'
review['剪辑说明']='51镜以主场景第36镜相机在3891—3914帧的舞台覆盖源保持0.5秒，再叠化0.5秒到幕墙；三维主场景保留幕墙源机位。'
text=bpy.data.texts.get('00_先读我_第29集') or bpy.data.texts.new('00_先读我_第29集');text.clear();text.write('第29集白模预演最终版\n97镜，7455帧，24fps，310.625秒。主场景：第29集_连续预演；审核剪辑场景：审核剪辑_带声粗剪。\n本轮按用户“调度和镜头呆板”的反馈重排，并按blockout-previz自审、修正、交付。\n三人不同受击/起身/躲闪，实际身体与目光交接；说明对白跨听者反应；数字精灵接令抵达执行位；防线退让与补位；萌宠接触及星光结束。\n角色纯色为身份代理。人形精灵1.55m、悬浮约0.30m；冰麒麟为人形；萌宠约0.20m。\n24条原文对白、35轨临时声音、6份同剧身份参考及中文字体打包。审核MP4用本集相对路径，请保留第29集目录结构。\n正式歌曲、自然表演与精细舞蹈、正式造型成片、Seedance还原未在本预演中验收。临时节拍不代表正式歌曲。\n51镜叠化见审核VSE；主3D相机保留幕墙源，舞台源可由36镜相机取本段全局帧，独立帧存审核材料。\n粉桃在想出办法后先闭眼进入专注，另两只在靠近中闭眼；相抵后保持，以便先让观众读到闭眼动作。\n用户时间轴普通【修改】标记仍可使用，请勿移动原切镜标记。当前交付状态与检查证据见本集README和三重自审报告。\n')
s['当前版本']='第29集_白模预演最终版_20261022';s['交付状态']='本轮自主导演重排与预演交付完成；不等同正式成片或Seedance商业效果验收';s['最后修改']='导演修订v08—v15后封装；97镜、310.625秒；完整24fps预览和三重自审记录';s.render.use_sequencer=False;s.render.engine='BLENDER_EEVEE';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100;s.sync_mode='AUDIO_SYNC'
for o in bpy.data.objects:o.select_set(False)
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
file=OUT/'第29集_电影白模预演_最终版.blend';bpy.ops.wm.save_as_mainfile(filepath=str(file))
# Read the saved file back, then verify the actual delivery rather than only the working scene.
bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
assert s.frame_end==7455 and s.render.fps==24 and s.frame_current==1 and len([m for m in s.timeline_markers if m.camera])==97
assert not list(bpy.data.libraries)
sounds=[]
for q in s.sequence_editor.strips:
    if q.type!='SOUND':continue
    assert q.sound.packed_file and not q.mute
    with wave.open(io.BytesIO(bytes(q.sound.packed_file.data)),'rb') as w:assert w.getnframes()>0
    sounds.append(dict(name=q.name,start=q.frame_final_start,end=q.frame_final_end,packed=True))
assert len(sounds)==35 and sum(x['name'].startswith('临时对白_') for x in sounds)==24
assert len([x for x in bpy.data.images if x.packed_file])==6
for f in bpy.data.fonts:
    if f.filepath!='<builtin>':assert f.packed_file,(f.name,f.filepath)
rv=bpy.data.scenes['审核剪辑_带声粗剪'];strip=next(q for q in rv.sequence_editor.strips if q.type=='MOVIE');assert strip.filepath.startswith('//') and Path(bpy.path.abspath(strip.filepath)).exists()
record=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),reopened=True,active_scene=s.name,saved_frame=s.frame_current,frame_range=[s.frame_start,s.frame_end],fps=24,seconds=310.625,camera_markers=97,ordinary_notes=[dict(name=m.name,frame=m.frame) for m in s.timeline_markers if not m.camera],packed_sound_count=35,dialogue_count=24,packed_images=6,fonts_packed=True,libraries=0,sounds=sounds,review_movie_relative=strip.filepath,review_movie_exists=True,review_movie_sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),render_source_file='第29集_电影白模预演_v16.blend',render_source_sha256=hashlib.sha256((OUT/'第29集_电影白模预演_v16.blend').read_bytes()).hexdigest(),scope='重开、打包、媒体路径、时间轴及音频解码核验；创作判断与播放条件另见三重自审报告')
(OUT/'最终交付重开核验_终版.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print('DELIVERY_REOPEN_OK',file.name,flush=True)
