import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v11.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v11.json').read_text(encoding='utf-8'))
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
r=next(r for r in rows if r['source_shot']==75);cam=bpy.data.objects[r['camera']];cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear()
for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
    s.frame_set(f);bpy.context.view_layer.update();target=bpy.data.objects['君子兰精灵_头部朝向'].matrix_world.translation-Vector((0,0,.15));pos=target+Vector((1.5,1.5,.12));key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(focus,'location',target,f)
cam.data.lens=55;r['lens']=55;r['motive']='从剑的另一侧读取受伤后仍然撑住的君子兰，避开剑刃遮脸'
idea=next(r for r in rows if r['source_shot']==79);gather=next(r for r in rows if r['source_shot']==80)
# Anticipate the shared concentration in a readable face shot before the inward-facing huddle hides the eyes.
for w in ['粉桃','冰果','紫珞']:
    a,b=(idea['end']-10,idea['end']) if w=='粉桃' else (gather['start']+12,gather['end'])
    for side in [-1,1]:
        eye=bpy.data.objects[w+'_眼'+str(side)];eye.animation_data_clear()
        for f,z in [(1,.009),(a,.009),(b,.00126),(s.frame_end,.00126)]:key(eye,'scale',(.007,.005,z),f)
for o in bpy.data.objects:
    if not o.animation_data or not o.animation_data.action:continue
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v12_最终预演_连续审片前';s['闭眼拍法']='粉桃在想到办法后的近景末尾先闭眼进入专注，冰果紫珞靠近中闭眼，抵额后保持；动作预备略提前以便镜头读到，三者相抵与星光结果不变。'
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v12.blend'))
(OUT/'镜头表_v12.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v11.wav',EP/'06_输出/审核材料/全片临时混音_v12.wav')
print('V12_SAVED',flush=True)
