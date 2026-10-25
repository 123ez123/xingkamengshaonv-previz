import bpy,json,shutil,math
from pathlib import Path
R=Path(__file__).resolve().parents[1];E=R.parents[1];A=E/'02_资产/Astra重做_20261025';O=E/'06_输出/Astra重做_20261025';s=bpy.context.scene
assert (O/'完整预演_无声.mp4').exists()
assert (R/'审核/连续回放记录.json').exists(), 'Complete actual playback review before final save'
mix=A/'声音/本轮审核混音_308秒.wav';shutil.copy2(R/'审核/临时审核混音.wav',mix)
# Keep dialogue tracks independently editable. Replace only the temporary beat source
# with the fully looped and faded version used by the review mix.
seq=s.sequence_editor
for st in seq.strips:
 if st.type=='SOUND' and st.name.startswith('临时120BPM'):st.mute=True
beat=seq.strips.new_sound('本轮连续节拍_218秒',str(A/'声音/本轮节拍_218秒.wav'),channel=4,frame_start=2161);beat.volume=.16
star=seq.strips.new_sound('结尾星光临时声音',str(A/'声音/临时星光.wav'),channel=3,frame_start=7129);star.volume=.25
audit=bpy.data.scenes.new('审核_完整24fps_含叠化')
audit.frame_start=1;audit.frame_end=7392;audit.render.fps=24;audit.render.resolution_x=1280;audit.render.resolution_y=720;audit.render.resolution_percentage=100
audit.render.use_sequencer=True;ed=audit.sequence_editor_create()
movie=ed.strips.new_movie('完整审核画面_含165秒叠化',str(O/'完整预演_无声.mp4'),channel=1,frame_start=1)
sound=ed.strips.new_sound('本轮完整临时混音',str(mix),channel=2,frame_start=1)
audit['用途']='真实24fps完整画面；正式歌声未提供。主场景负责编辑，审核场景保留后期叠化。'
audit['原始素材帧段']='主场景165—167秒为幕墙源；完整画面165—165.5秒叠化舞台。'
for cam in bpy.data.cameras:cam.passepartout_alpha=1
for sh in json.loads((R/'镜头表_交付.json').read_text(encoding='utf8')):bpy.data.objects[sh['相机']]['运动停留动机']=sh['视角与动机']
for im in bpy.data.images:
 if im.name!='Render Result':im.use_fake_user=True;im.pack()
for snd in bpy.data.sounds:snd.pack()
for font in bpy.data.fonts:
 if font.filepath and font.filepath!='<builtin>':font.pack()
s.render.resolution_percentage=100;s.render.fps=24;s.render.resolution_x=1280;s.render.resolution_y=720;s.frame_start=1;s.frame_end=7392;s.render.use_sequencer=False
s['状态']='本轮自主自审完成的白模预演交付；未获得用户验收；正式歌曲/身份候选待补'
s['最终版本']='v10/v09防线关系镜 + v08/v07接触修正 + v06摄影基底 + 165秒后期叠化；制作证据见审核目录'
s['审核标记使用']='时间轴新建普通【修改】标记，保留CAM相机切镜标记；修改前另存版本，不重跑旧制作脚本'
doc=bpy.data.texts.get('交付_从这里开始') or bpy.data.texts.new('交付_从这里开始')
doc.clear();doc.write('第29集 Astra 重做\n308秒，88镜，14个自然分段，最长28秒。\n主场景：第29集_Astra_连续场面；审核场景：审核_完整24fps_含叠化。\n完整视频和逐段提示词/实际资产在 ../../06_输出/Astra重做_20261025。\n28份图片已打包；冰鉴/冰箭与贺岁花/炮仗花仍为候选，不作正式绑定。\n正式歌曲、自然表情与精细舞蹈不在本次白模验收范围。\n普通【修改】标记用于意见；相机切镜标记请保留。\n不要运行制作脚本覆盖手改。\n')
s.frame_set(1)
if bpy.context.window:bpy.context.window.scene=s
bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_最终白模镜头预演.blend'))
bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=str(R/'第29集_最终白模镜头预演.blend'))
print('FINAL_SAVED',len(bpy.data.images),len(bpy.data.sounds),len(bpy.data.libraries),flush=True)
