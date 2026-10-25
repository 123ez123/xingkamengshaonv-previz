import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v14.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v14.json').read_text(encoding='utf-8'));ack=next(r for r in rows if r['source_shot']==33);dance=next(r for r in rows if r['source_shot']==34);rr=bpy.data.objects['AI精灵_整体移动']
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
for l in rr.animation_data.action.layers:
    for st in l.strips:
        for bag in st.channelbags:
            for fc in bag.fcurves:
                if fc.data_path!='location':continue
                for i in range(len(fc.keyframe_points)-1,-1,-1):
                    if ack['start']<=fc.keyframe_points[i].co.x<=dance['end']:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
for f in sorted(set(range(ack['start'],dance['end']+1,3))|{ack['end'],dance['end']}):
    t=max(0,min(1,(f-ack['start'])/(ack['end']-ack['start'])));t=t*t*(3-2*t);key(rr,'location',Vector((-.8,-2.2,.3)).lerp(Vector((-3.2,-3,.3)),t),f)
cam=bpy.data.objects[ack['camera']];focus=cam.data.dof.focus_object;s.frame_set(ack['start']);bpy.context.view_layer.update();offset=cam.location-(bpy.data.objects['AI精灵_头部朝向'].matrix_world.translation-Vector((0,0,.12)));cam.animation_data_clear();focus.animation_data_clear()
for f in sorted(set(range(ack['start'],ack['end']+1,3))|{ack['end']}):
    s.frame_set(f);bpy.context.view_layer.update();target=bpy.data.objects['AI精灵_头部朝向'].matrix_world.translation-Vector((0,0,.12));pos=target+offset;key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(focus,'location',target,f)
ack['motive']='AI接令后带着手机滑向侧边拍摄位，镜头随它抵达；下一镜开始前让出表演者视线'
for o in [rr,cam,focus]:
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v15_最终预演_交付检查';s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v15.blend'));(OUT/'镜头表_v15.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v14.wav',EP/'06_输出/审核材料/全片临时混音_v15.wav');print('V15_OPERATOR_CLEAR',ack['start'],dance['end'],flush=True)
