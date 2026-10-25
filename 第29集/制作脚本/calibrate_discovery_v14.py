import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v13.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v13.json').read_text(encoding='utf-8'));r=next(r for r in rows if r['source_shot']==16);cam=bpy.data.objects[r['camera']];cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear();t=Vector((.1,-1.9,1.3));records=[];choice=None
for p,lens in [((0,6.5,2.7),20),((0,7.5,3.2),22),((0,8,3.5),20)]:
    failures=[];cam.data.lens=lens
    for f in sorted(set(range(r['start'],r['end']+1,6))|{r['end']}):
        s.frame_set(f);cam.location=p;cam.rotation_quaternion=(t-Vector(p)).to_track_quat('-Z','Y');bpy.context.view_layer.update()
        for w in ['AI精灵','信号精灵','热搜精灵']:
            head=bpy.data.objects[w+'_头部朝向'].matrix_world.translation;q=world_to_camera_view(s,cam,head);d=head-Vector(p);hit,pt,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),Vector(p),d.normalized(),distance=d.length+.03)
            blocked=hit and not o.name.startswith(w+'_')
            if not(.05<q.x<.95 and .08<q.y<.92 and q.z>0) or blocked:failures.append([f,w,list(q),o.name if hit else None])
    records.append(dict(position=p,lens=lens,failures=failures))
    if not failures:choice=(p,lens);break
assert choice,records
for f in [r['start'],r['end']]:
    cam.location=choice[0];cam.keyframe_insert('location',frame=f);cam.rotation_quaternion=(t-Vector(choice[0])).to_track_quat('-Z','Y');cam.keyframe_insert('rotation_quaternion',frame=f);focus.location=t;focus.keyframe_insert('location',frame=f)
cam.data.lens=choice[1];r['lens']=choice[1];r['motive']='沿桃子回望的视线确认三名网络精灵；三者头部均入画，避免近侧信号精灵被切掉';cam['运动动机']=r['motive']
s['当前版本']='v14_最终预演_合成与交付检查';s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v14.blend'))
(OUT/'镜头表_v14.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'v14发现镜头校准记录.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v13.wav',EP/'06_输出/审核材料/全片临时混音_v14.wav')
print('V14_SAVED',r['id'],choice,flush=True)
