import bpy,ast,json,math,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v01.blend'));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
human=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪'];pets=['粉桃','紫珞','冰果']
roots={n:bpy.data.objects[n+'_整体移动'] for n in human+pets};heads={n:bpy.data.objects[n+'_头部朝向'] for n in human+pets}
hips={n:bpy.data.objects[n+'_腰部整体倾身'] for n in human};lower={n:bpy.data.objects[n+'_整体下肢_无关节表演'] for n in human}
P0=Vector((4.45,3.5,0));NP=Vector((2.25,5.2,0));hugdir=(NP-P0).normalized();hugside=Vector((hugdir.y,-hugdir.x,0));phone=bpy.data.objects['男C_手机_持握目标']
names=['st','en','mid','ease','way','val','yaw','key','linear','h','fw','close','group','between','camera_pose']
tree=ast.parse((P/'build_previs.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'<shared new-shot functions>','exec'))
oldhug=P0+hugdir*.42+hugside*.13;newhug=P0+hugdir*.31-hugside*.16
for f in range(1,N+1):
    s.frame_set(f);bpy.context.view_layer.update()
    change=val(f,[(1,0),(en(49)-2,0),(en(52),1),(en(59),1),(en(60),0),(en(61),1),(en(64),1),(st(65)+18,0),(N,0)])
    roots['严诺一'].location+=(newhug-oldhug)*change
    extra=val(f,[(1,0),(en(52),1),(en(59),1),(en(60),0),(en(61),1),(en(64),1),(en(65),0),(N,0)])*.06
    hips['严诺一'].location.z-=extra;lower['严诺一'].scale.z=hips['严诺一'].location.z/.78
    for n in ['严诺一','桃子']:
        if n=='严诺一':roots[n].rotation_euler.z=yaw(roots[n].location,roots['桃子'].location)
        elif st(16)<=f<st(70):roots[n].rotation_euler.z=yaw(roots[n].location,roots['严诺一'].location)
        key(roots[n],f)
    key(hips['严诺一'],f,('location',));key(lower['严诺一'],f,('scale',))
    for n in pets:
        rt=roots[n]
        if n=='粉桃' and f>=en(17):
            rt.location=roots['桃子'].matrix_world@Vector((-.28,.04,1.27)) if f<st(65)+16 else roots['桃子'].location+Vector((-.13,.04,1.61))
        elif n=='紫珞':
            if f<en(17):
                rt.location=Vector((1.42,roots['严诺一'].location.y+.28,1.56)) if roots['严诺一'].location.y>6.5 else roots['严诺一'].location+Vector((-.32,.15,1.65))
            elif not st(47)<=f<=en(47):rt.location=roots['严诺一'].location+Vector((-.33,.13,1.65)) if f<st(65) else roots['严诺一'].location+Vector((.12,-.02,1.61))
        elif n=='冰果' and roots['欧阳雪'].location.y>6.5:rt.location=Vector((1.42,roots['欧阳雪'].location.y+.18,1.55))
        rt.location.z+=.008*math.sin(2*math.pi*f/48);key(rt,f,('location',))
    for obj,basey,sign in [(bpy.data.objects['护花铜铃_C_边界'],6.35,-1),(bpy.data.objects['护花铜铃_AB_边界'],5.18,1)]:
        obj.location.y=basey
        if st(9)<=f<=en(12) or st(15)<=f<=en(15):obj.location.y+=sign*.030*max(0,math.sin(2*math.pi*f/4))
        key(obj,f,('location',))
for n in ['严诺一','桃子']+pets:linear(roots[n])
for o in bpy.data.objects:
    if o.type=='CURVE' and ('护花铜铃_' in o.name):o.data.bevel_depth=.0045 if '_环' in o.name else .0035
# Use verified actual head visibility to choose one consistent correction per portrait shot.
def visible_from(campos,n):
    deps=bpy.context.evaluated_depsgraph_get();hd=heads[n]
    ok=0
    for p in [Vector((0,.127,.01)),Vector((-.05,.12,.01)),Vector((.05,.12,.01))]:
        target=hd.matrix_world@p;v=target-campos
        hit,loc,normal,index,obj,ma=s.ray_cast(deps,campos,v.normalized(),distance=v.length+.03)
        if hit and (obj.name.startswith(n+'_头') or obj.name.startswith(n+'_脸向') or obj.name.startswith(n+'_目光') or (n=='严诺一' and '脸部轻微伤痕' in obj.name)):ok+=1
    return ok
portrait={'wind_close':'风铃草精灵','P_boys_close':'桃子','C_close':'男生C','P_perception':'桃子','P_N_close':'桃子','water_close':'水仙花精灵','water_release':'水仙花精灵','N_close':'严诺一','N_transform':'严诺一','N_decision':'严诺一','N_discovery':'桃子','P_hug':'桃子','P_tear':'桃子','P_guilt':'桃子','N_hug':'严诺一','N_soft':'严诺一','A_end':'男生A','B_end':'男生B'}
corrections=[]
for row in rows:
    cam=bpy.data.objects[row['camera']];fo=cam.data.dof.focus_object;chosen=None
    if row['setup'] in portrait:
        n=portrait[row['setup']];samples=[row['start'],(row['start']+row['end'])//2,row['end']]
        candidates=[None]+[(a,d) for a in [35,-35,50,-50,65,-65,20,-20,0] for d in [1.65,1.95,2.2]]
        bestscore=-1
        for cand in candidates:
            total=0
            for f in samples:
                s.frame_set(f);bpy.context.view_layer.update();p,t,focus,lens,ap=camera_pose(row,f)
                if cand:
                    a,d=cand;front=heads[n].matrix_world.to_quaternion()@Vector((0,1,0));front.z=0;front.normalize();right=Vector((front.y,-front.x,0));p=h(n)+(front*math.cos(math.radians(a))+right*math.sin(math.radians(a)))*d+Vector((0,0,.04));t=h(n)-Vector((0,0,.02))
                total+=visible_from(p,n)
            if total>bestscore:bestscore=total;chosen=cand
            if total==len(samples)*3:break
        corrections.append(dict(shot=row['id'],subject=n,adjustment=chosen,visible_samples=bestscore,total_samples=len(samples)*3))
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update();p,t,focus,lens,ap=camera_pose(row,f)
        if row['setup'] in portrait and chosen:
            n=portrait[row['setup']];a,d=chosen;front=heads[n].matrix_world.to_quaternion()@Vector((0,1,0));front.z=0;front.normalize();right=Vector((front.y,-front.x,0));p=h(n)+(front*math.cos(math.radians(a))+right*math.sin(math.radians(a)))*d+Vector((0,0,.04));t=h(n)-Vector((0,0,.02))
        if row['setup']=='AB_close':p=Vector((6.86,3.35,1.15));t=group(['男生A','男生B'])-Vector((0,0,.03));focus=t;lens=55
        if row['setup']=='tear_floor':p=Vector((4.80,3.18,.18));t=Vector((4.43,3.58,.03));focus=t;lens=50
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
        if row['subjective']:cam.rotation_euler.rotate_axis('Z',math.radians(-2.4))
        cam.data.lens=lens;cam.data.dof.aperture_fstop=ap;fo.location=focus;key(cam,f);key(fo,f,('location',))
    linear(cam);linear(fo);row['lens']=cam.data.lens
# Recreate the verified project-local packed sound tracks, with distinct subjective echoes.
for q in list(s.sequence_editor.strips):s.sequence_editor.strips.remove(q)
for j,c in enumerate(json.loads((P/'声音总表.json').read_text(encoding='utf-8'))):
    q=s.sequence_editor.strips.new_sound(str(c['id'])+'_'+c['speaker'],str(P/'声音'/c['file']),channel=1+j%12,frame_start=c['start_frame']);q.volume=c['volume'];q.sound.pack();q.sound.filepath='//声音/'+c['file']
s.view_settings.exposure=.65
for f,e in [(1,.65),(st(21)-1,.65),(st(21),.20),(en(23),.20),(en(23)+1,.65),(N,.65)]:s.view_settings.exposure=e;s.view_settings.keyframe_insert(data_path='exposure',frame=f)
s.frame_start=1;s.frame_end=N;s.render.fps=24;s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
(P/'摄影修正记录_v02.json').write_text(json.dumps(corrections,ensure_ascii=False,indent=2),encoding='utf-8');(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
s['制作状态']='摄影与接触复核v02，尚待连续帧与空间核验'
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v02.blend'),relative_remap=False)
dst=P/'复查构图_v02';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for row in rows:
    f=mid(row['id']);s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(row['id'],f)));bpy.ops.render.render(write_still=True)
print('REVIEW_V02_DONE')
