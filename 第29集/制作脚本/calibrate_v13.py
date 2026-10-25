import bpy,json,math,hashlib,shutil
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v12.blend'));s=bpy.data.scenes['第29集_连续预演'];bpy.context.window.scene=s
rows=json.loads((OUT/'镜头表_v12.json').read_text(encoding='utf-8'));records=[]
def ob(n):return bpy.data.objects[n]
def key(o,p,v,f):setattr(o,p,v);o.keyframe_insert(p,frame=f)
def hd(w):return ob(w+'_头部朝向')
def blocked(w,origin):
    h=ob(w+'_整体移动')['身高米'];face=hd(w).matrix_world@Vector((0,-h*.106,h*.01));d=face-origin
    hit,p,n,i,o,m=s.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,d.normalized(),distance=d.length+.03)
    return o.name if hit and not any(o.name.startswith(w+x) for x in ['_头','_脸','_眼','_鼻']) else None
r=next(r for r in rows if r['source_shot']==75)
candidates=[(-2.2,1.5,.2),(-2.5,1.2,.25),(-2.8,.8,.2),(-1.6,2.2,.5),(-.25,2.8,.4)]
scores=[]
for off in candidates:
    failures=[]
    for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update();target=hd('君子兰精灵').matrix_world.translation-Vector((0,0,.15));hit=blocked('君子兰精灵',target+Vector(off))
        if hit:failures.append([f,hit])
    scores.append(dict(offset=off,blocked=failures))
offset=next(x['offset'] for x in scores if not x['blocked']);records.append(dict(shot=r['id'],candidates=scores,selected=offset))
cam=ob(r['camera']);cam.animation_data_clear();cam.rotation_mode='QUATERNION';focus=cam.data.dof.focus_object;focus.animation_data_clear()
for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
    s.frame_set(f);bpy.context.view_layer.update();t=hd('君子兰精灵').matrix_world.translation-Vector((0,0,.15));p=t+Vector(offset);key(cam,'location',p,f);key(cam,'rotation_quaternion',(t-p).to_track_quat('-Z','Y'),f);key(focus,'location',t,f)
r['motive']='退让后的君子兰重新撑住；机位避开剑刃和冰箭精灵，保留脸与持剑关系'

# Dynamic side-of-operator camera keeps the AI phone at the frame edge and all three performers readable.
r=next(r for r in rows if r['source_shot']==51);cam=ob(r['camera']);focus=cam.data.dof.focus_object
def pose(f,back,side):
    t=sum((hd(w).matrix_world.translation for w in ['桃子','欧阳雪','严诺一']),Vector())/3-Vector((0,0,.25));rr=ob('AI精灵_整体移动');d=t-rr.location;d.z=0;d.normalize();right=Vector((d.y,-d.x,0));p=rr.location-d*back+right*side+Vector((0,0,1.55));return t,p
scores=[];selected=None
for back,side,lens in [(.65,1.15,28),(.4,1.35,28),(.4,1.6,26),(.65,1.65,24)]:
    failures=[];cam.data.lens=lens
    for f in sorted(set(range(r['start'],r['end']+1,6))|{r['end']}):
        s.frame_set(f);bpy.context.view_layer.update();t,p=pose(f,back,side);cam.location=p;cam.rotation_quaternion=(t-p).to_track_quat('-Z','Y');bpy.context.view_layer.update()
        for w in ['桃子','欧阳雪','严诺一']:
            q=world_to_camera_view(s,cam,hd(w).matrix_world.translation);hit=blocked(w,p)
            if not(.05<q.x<.95 and .08<q.y<.92 and q.z>0) or hit:failures.append([f,w,list(q),hit])
    scores.append(dict(back=back,side=side,lens=lens,failures=failures))
    if not failures:selected=(back,side,lens);break
assert selected, scores
cam.animation_data_clear();focus.animation_data_clear();cam.data.lens=selected[2];r['lens']=selected[2]
for f in sorted(set(range(r['start'],r['end']+1,3))|{r['end']}):
    s.frame_set(f);bpy.context.view_layer.update();t,p=pose(f,*selected[:2]);key(cam,'location',p,f);key(cam,'rotation_quaternion',(t-p).to_track_quat('-Z','Y'),f);key(focus,'location',t,f)
records.append(dict(shot=r['id'],candidates=scores,selected=selected));r['motive']='从AI身旁越过手机看三人；操作者留在画边，三位表演者面部保持可读'

# Make the two light cues visibly distinct in the saved EEVEE scene.
left=next(r for r in rows if r['source_shot']==27);right=next(r for r in rows if r['source_shot']==28);together=next(r for r in rows if r['source_shot']==29);black=next(r for r in rows if r['source_shot']==26)
for name,initial,dim,restored in [('夜空大面补光',2300,65,1200),('后侧轮廓光',1800,80,1100)]:
    data=ob(name).data
    for f,v in [(1,initial),(black['start']-1,initial),(black['start'],0),(left['start'],dim),(right['end'],dim),(together['start']+12,restored),(s.frame_end,restored)]:data.energy=v;data.keyframe_insert('energy',frame=f)
bg=s.world.node_tree.nodes['Background'].inputs['Strength']
for f,v in [(1,.36),(black['start']-1,.36),(black['start'],0),(left['start'],.025),(right['end'],.025),(together['start']+12,.18),(s.frame_end,.18)]:bg.default_value=v;bg.keyframe_insert('default_value',frame=f)
for o in bpy.data.objects:
    if not o.animation_data or not o.animation_data.action:continue
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for b in st.channelbags:
                for fc in b.fcurves:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v13_最终预演_媒体合成前';s.frame_set(1);s.camera=ob(rows[0]['camera'])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v13.blend'))
(OUT/'镜头表_v13.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'v13机位校准记录.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copy2(EP/'06_输出/审核材料/全片临时混音_v12.wav',EP/'06_输出/审核材料/全片临时混音_v13.wav')
print('V13_SAVED',flush=True)
