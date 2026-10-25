import bpy,json,math,shutil
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v10.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v10.json').read_text(encoding='utf-8'))
def ob(n):return bpy.data.objects[n]
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def curves(o):return [fc for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for fc in b.fcurves] if o.animation_data and o.animation_data.action else []
a=next(r for r in rows if r['source_shot']==17);b=next(r for r in rows if r['source_shot']==18);c=next(r for r in rows if r['source_shot']==19)
hh=ob('桃子_头部朝向')
for fc in curves(hh):
    for i in range(len(fc.keyframe_points)-1,-1,-1):
        if a['start']<=fc.keyframe_points[i].co.x<=c['start']+12:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
for f in sorted(set(range(a['start'],c['start']+13,3))|{a['end'],b['start'],b['end'],c['start']}):
    if f<=a['end']:globalyaw=4.1
    elif f<=b['start']+10:globalyaw=4.1-2*smooth((f-b['start'])/10)
    elif f<b['end']-18:globalyaw=2.1
    else:globalyaw=2.1+2*smooth((f-(b['end']-18))/19)
    s.frame_set(f);key(hh,'rotation_euler',(0,0,globalyaw-ob('桃子_整体移动').rotation_euler.z-ob('桃子_重心').rotation_euler.z),f)
for r in rows:
    if r['id']!=12 and r['source_shot']!=51:continue
    cam=ob(r['camera']);cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear()
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update()
        if r['id']==12:
            target=ob('欧阳雪_头部朝向').matrix_world.translation+Vector((0,0,-.15));pos=target+Vector((2.6,1,.2));cam.data.lens=50
        else:
            target=sum((ob(w+'_头部朝向').matrix_world.translation for w in ['桃子','欧阳雪','严诺一']),Vector())/3-Vector((0,0,.25));pos=ob('AI精灵_整体移动').location+Vector((-.05,-1.2,1.55));cam.data.lens=28
        key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(focus,'location',target,f)
    r['lens']=cam.data.lens
for o in bpy.data.objects:
    for fc in curves(o):
        for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v11_最终预演_待最终画面及连续审片';s.frame_set(1);s.camera=ob(rows[0]['camera'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v11.blend'))
(OUT/'镜头表_v11.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v10.wav',EP/'06_输出/审核材料/全片临时混音_v11.wav')
print('V11_POLISHED',flush=True)
