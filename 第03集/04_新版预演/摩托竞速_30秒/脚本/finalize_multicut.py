import bpy,os,json
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene
shots=json.load(open(os.path.join(root,'审核','v04','镜头表.json'),encoding='utf-8'))
doc=bpy.data.texts['阅读我_30秒镜头设计'];doc.clear()
doc.write('当前交付：v04 多镜头竞速。30秒，24fps，1–720帧，14个相机切镜标记。\n红车主角、蓝车对手。世界+Y为行驶方向。\n用户最新要求：放弃一镜到底，增加穿越机、多角度与低角度，提高紧张感。\n新版连续调度：交替抢位、蓝车领先压迫、红车贴路肩摆动修正、寻找空隙、伏低蓄力、红车先冲线。\n普通【修改】标记用于意见，不修改相机绑定标记。\n旧v03文件独立保留。当前主场景里有14个有效摄影机和1台未绑定的旧相机；旧相机标记另存参考场景，不用于当前播放。\n低模代理、无声、无物理动力学仿真。\n\n'+'\n'.join(f"{q['shot']:02d} | {q['start_frame']}–{q['end_frame']} | {q['lens_mm']}mm | {q['name']} | {q['intent']}" for q in shots))
s.render.filepath='//输出/竞速_v04_';s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'摩托竞速_30秒_多镜头_v04.blend'))
