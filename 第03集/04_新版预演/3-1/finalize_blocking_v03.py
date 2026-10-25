import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent
out=P/'第03集_3-1_极简站位走位_v03.blend'
if out.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_极简站位走位_v02.blend'))
s=bpy.context.scene
o=bpy.data.objects['男生C_整体移动']
for layer in o.animation_data.action.layers:
    for strip in layer.strips:
        bag=strip.channelbag(o.animation_data.action_slot)
        if not bag:continue
        for fc in bag.fcurves:
            if fc.data_path=='location' and fc.array_index==0:
                for k in fc.keyframe_points:
                    if round(k.co.x) in [1153,1513,1537]:k.co.y=7.55
                fc.update()
readme=bpy.data.texts['阅读我_新版3-1'];readme.write('\nv03：错开男B/C散开路径，避免加速后交叉过近。\n')
s.frame_set(1);s.camera=bpy.data.objects['审核_空间关系_非剧情相机']
bpy.ops.wm.save_as_mainfile(filepath=str(out))
data=json.loads((P/'站位走位_v02_状态.json').read_text(encoding='utf-8'));data['output']=out.name;data['version']='v03';data['revision']+='；错开男B/C路径'
(P/'站位走位_v03_状态.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for name,cam,f in [('v03_空间关系','审核_空间关系_非剧情相机',1),('v03_散开路径','审核_俯视_非剧情相机',1153),('v03_结尾位置','审核_俯视_非剧情相机',1645)]:
    s.camera=bpy.data.objects[cam];s.frame_set(f)
    if '俯视' in cam:s.render.resolution_x=1280;s.render.resolution_y=1000
    s.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
print('FINALIZED')
