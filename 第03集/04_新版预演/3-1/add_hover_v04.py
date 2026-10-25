import bpy,json,math
from pathlib import Path
P=Path(__file__).resolve().parent
out=P/'第03集_3-1_极简站位走位_v04.blend'
if out.exists():raise RuntimeError('Preserve existing version')
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_极简站位走位_v03.blend'))
s=bpy.context.scene
def fcurves(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:yield fc
for name,phase in [('水仙花精灵',0),('风铃草精灵',math.pi)]:
    o=bpy.data.objects[name+'_整体移动']
    fc=next(c for c in fcurves(o) if c.data_path=='location' and c.array_index==2)
    fc.keyframe_points.clear()
    # Sample the gentle 4-second hover every frame, retaining all XY/yaw keys.
    fc.keyframe_points.add(1680)
    for f,k in enumerate(fc.keyframe_points,1):
        k.co=(f,.25+.025*math.sin(2*math.pi*(f-1)/96+phase));k.interpolation='LINEAR'
    fc.update()
    o['悬浮动态']='脚底0.225—0.275米；4秒周期；两精灵反相'
s.frame_set(1)
s['站位确认']='用户已确认v03其他内容；v04仅增加两精灵上下悬浮'
bpy.data.texts['阅读我_新版3-1'].write('\nv04：按用户要求增加两精灵轻微上下悬浮，脚底22.5—27.5cm，4秒周期、相位错开；其他站位走位不变。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out))
# Reopen both versions and compare every animation channel except authorized Z.
def snapshot():
    result={}
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            result[o.name]=[(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in fcurves(o) if not(o.name in ['水仙花精灵_整体移动','风铃草精灵_整体移动'] and fc.data_path=='location' and fc.array_index==2)]
    return result
after=snapshot()
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_极简站位走位_v03.blend'))
assert snapshot()==after,'Unrelated animation changed'
bpy.ops.wm.open_mainfile(filepath=str(out))
ranges={}
for name in ['水仙花精灵','风铃草精灵']:
    vals=[]
    for f in range(1,1681):
        bpy.context.scene.frame_set(f);vals.append(bpy.data.objects[name+'_整体移动'].location.z)
    ranges[name]=[round(min(vals),4),round(max(vals),4)]
assert all(v==[.225,.275] for v in ranges.values())
report={'reopened':True,'unchanged_other_animation':True,'hover_foot_height_m':ranges,'period_frames':96,'fps':24,'opposite_phase':True,'frames_checked':1680}
(P/'悬浮修改_v04_审核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
data=json.loads((P/'站位走位_v03_状态.json').read_text(encoding='utf-8'));data['output']=out.name;data['version']='v04';data['user_confirmation']='其他没问题，仅补两精灵上下悬浮';data['hover']=report
(P/'站位走位_v04_状态.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
