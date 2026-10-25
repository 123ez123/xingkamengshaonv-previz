import bpy,json,shutil
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v15.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v15.json').read_text(encoding='utf-8'));report=[]
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def head(w):return bpy.data.objects[w+'_头部朝向'].matrix_world.translation.copy()
def failures(r,cam,who):
    bad=[]
    for w in who:
        h=head(w);q=world_to_camera_view(s,cam,h);d=h-cam.location;hit,p,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),cam.location,d.normalized(),distance=d.length+.03)
        if not(.06<q.x<.94 and .08<q.y<.92 and q.z>0) or (hit and not o.name.startswith(w+'_')):bad.append([s.frame_current,w,list(q),o.name if hit else None])
    return bad
for ident,who,candidates in [(47,['欧阳雪','严诺一'],[((0,-5.6,.7),45),((-.8,-5.6,.3),45),((-1.2,-5.6,.3),42),((.5,-5.6,.7),42)]),(68,['桃子','欧阳雪','严诺一'],[((2,-7.5,.3),35),((3,-8,.4),35)])]:
    r=next(r for r in rows if r['id']==ident);cam=bpy.data.objects[r['camera']];cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear();trials=[];chosen=None
    for offset,lens in candidates:
        bad=[];cam.data.lens=lens
        for f in sorted(set(range(r['start'],r['end']+1,6))|{r['end']}):
            s.frame_set(f);bpy.context.view_layer.update();t=sum((head(w) for w in who),Vector())/len(who)-Vector((0,0,.35));cam.location=t+Vector(offset);cam.rotation_quaternion=(t-cam.location).to_track_quat('-Z','Y');bpy.context.view_layer.update();bad+=failures(r,cam,who)
        trials.append(dict(offset=offset,lens=lens,failures=bad))
        if not bad:chosen=(offset,lens);break
    assert chosen,trials
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update();t=sum((head(w) for w in who),Vector())/len(who)-Vector((0,0,.35));p=t+Vector(chosen[0]);key(cam,'location',p,f);key(cam,'rotation_quaternion',(t-p).to_track_quat('-Z','Y'),f);key(focus,'location',t,f)
    cam.data.lens=chosen[1];r['lens']=chosen[1];r['motive']='回到表演配合；让操作者位于画边，保留表演者的脸与动作关系';report.append(dict(shot=ident,trials=trials,chosen=chosen))
for ident,who in [(34,['桃子','欧阳雪','严诺一']),(36,['桃子','欧阳雪','严诺一']),(41,['桃子','欧阳雪','严诺一']),(47,['欧阳雪','严诺一']),(61,['桃子','欧阳雪','严诺一']),(68,['桃子','欧阳雪','严诺一'])]:
    r=next(r for r in rows if r['id']==ident);cam=bpy.data.objects[r['camera']];bad=[]
    for f in sorted(set(range(r['start'],r['end']+1,6))|{r['end']}):s.frame_set(f);bpy.context.view_layer.update();bad+=failures(r,cam,who)
    report.append(dict(shot=ident,group_check=bad))
    assert not bad,(ident,bad)
s['当前版本']='v16_最终预演_媒体封装';s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v16.blend'));(OUT/'镜头表_v16.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'v16表演群像核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v15.wav',EP/'06_输出/审核材料/全片临时混音_v16.wav');print('V16_GROUPS_CLEAR',flush=True)
