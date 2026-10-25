import bpy,json,math,sys,hashlib,wave
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
P=Path(__file__).resolve().parent
v=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'v10'
bpy.ops.wm.open_mainfile(filepath=str(P/('第03集_3-1_电影化关系运镜与对白_'+v+'.blend')))
s=bpy.context.scene;rows=json.loads((P/('电影化_'+v+'_镜头清单.json')).read_text(encoding='utf-8'))
def h(n):return bpy.data.objects['粉桃_整体移动'].matrix_world@Vector((0,.025,.14)) if n=='粉桃' else bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def primary(num,f):
    if num==1:return ['桃子','水仙花精灵']
    if num==2:return ['男生A','男生B','男生C']
    if num==3:return ['粉桃'] if 183<=f<=205 else ['桃子']
    if num==4:return ['桃子','风铃草精灵']
    if num==5:return ['男生A']
    if num==6:return ['粉桃']
    if num==7:
        if f<=487:return ['男生C']
        if f>=545:return ['桃子','水仙花精灵']
        return []
    if num==8:return ['水仙花精灵']
    if num==9:return []
    if num==10:
        if f<=952:return ['男生C']
        if 970<=f<=984:return ['男生A','男生B']
        if f>=1000:return ['男生A','男生B','男生C']
        return []
    if num==11:return ['男生A']
    if num==12:return ['桃子']
    if num==13:return ['男生B'] if f<=1281 else ['男生C'] if f>=1319 else []
    if num==14:
        if f<=1357 or 1415<=f<=1441:return ['男生C']
        if f>=1465:return ['桃子']
        return []
issues=[];head_near=[];lens={};movement=[];fg=[];previous={};speed={n:0 for n in ['男生A','男生B','男生C','粉桃']}
for r in rows:
    cam=bpy.data.objects[r['camera']];cam_start=None;angle_start=None;focusdist=[]
    for f in range(r['start'],r['end']+1):
        s.frame_set(f);s.camera=cam;dg=bpy.context.evaluated_depsgraph_get();p=cam.matrix_world.translation.copy()
        if cam_start is None:cam_start=p.copy();angle_start=cam.rotation_quaternion.copy()
        focusdist.append((cam.data.dof.focus_object.matrix_world.translation-p).length)
        if not(0<p.x<8.2 and 0<p.y<7 and .15<p.z<3.35):issues.append({'shot':r['number'],'frame':f,'type':'outside_room','pos':list(p)})
        for n in primary(r['number'],f):
            t=h(n);uv=world_to_camera_view(s,cam,t)
            if not(.025<uv.x<.975 and .025<uv.y<.975 and uv.z>0):issues.append({'shot':r['number'],'frame':f,'type':'main_head_offscreen','actor':n,'uv':list(uv)})
            d=t-p;hit,loc,norm,idx,obj,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
            if hit and obj and not obj.name.startswith(n) and (t-loc).length>.035:
                # Pet intentionally contacts the shirt edge; allow only this local contact.
                contact=(n=='粉桃' and r['number']==3 and obj.name.startswith('桃子') and (t-loc).length<.11)
                if not contact:issues.append({'shot':r['number'],'frame':f,'type':'main_head_occluded','actor':n,'by':obj.name})
        for n in speed:
            q=bpy.data.objects[n+'_整体移动'].matrix_world.translation.copy()
            if n in previous:speed[n]=max(speed[n],(q-previous[n]).length*24)
            previous[n]=q
        men=['男生A','男生B','男生C']
        for i,n in enumerate(men):
            for m in men[i+1:]:
                dist=(h(n)-h(m)).length
                if dist<.29:head_near.append({'frame':f,'actors':[n,m],'distance':dist})
    movement.append({'shot':r['number'],'camera_net_move_m':round((p-cam_start).length,3),'camera_net_turn_degrees':round(math.degrees(angle_start.rotation_difference(cam.rotation_quaternion).angle),2),'focus_distance_range_m':[round(min(focusdist),3),round(max(focusdist),3)]})
    # Necessary first/middle/last Eevee checks, not a full video render.
    folder=P/('电影化起中末_'+v);folder.mkdir(exist_ok=True)
    for tag,f in [('a',r['start']),('b',(r['start']+r['end'])//2),('c',r['end'])]:
        s.frame_set(f);s.camera=cam;s.render.resolution_x=640;s.render.resolution_y=360
        s.render.filepath=str(folder/('%02d_%s_%d.png'%(r['number'],tag,f)));bpy.ops.render.render(write_still=True)
sound=[]
for st in s.sequence_editor.strips:
    if st.type=='SOUND':sound.append({'name':st.name,'frame':st.frame_start,'end':st.frame_final_end,'packed':bool(st.sound.packed_file),'mute':st.mute,'volume':st.volume})
report={'reopened':True,'engine':s.render.engine,'shot_count':len(rows),'frame_count':1488,'issues':issues,'head_near':head_near,'camera_motion':movement,'root_peak_speed_mps':speed,'sounds':sound,'libraries':len(bpy.data.libraries),'limits':'主脸中心投影/射线是筛查。接触、身体姿态及真实景深由Eevee起中末与关键帧补充判断。'}
(P/('电影化_'+v+'_审核.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'issue_counts':dict(Counter(str(x['shot'])+'_'+x['type'] for x in issues)),'head_near_count':len(head_near),'sounds':sound,'camera_motion':movement},ensure_ascii=False))
