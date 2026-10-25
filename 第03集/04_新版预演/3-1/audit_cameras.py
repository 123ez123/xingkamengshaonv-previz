import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
version=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'v01'
bpy.ops.wm.open_mainfile(filepath=str(P/('第03集_3-1_摄影机与临时对白_'+version+'.blend')))
s=bpy.context.scene
rows=json.loads((P/('新版摄影机_'+version+'_镜头清单.json')).read_text(encoding='utf-8'))
subjects={1:['桃子'],3:['男生A','男生B','男生C'],5:['粉桃'],6:['桃子'],7:['水仙花精灵'],8:['桃子'],9:['桃子'],10:['风铃草精灵'],11:['男生C'],12:['桃子'],13:['粉桃'],14:['粉桃'],16:['男生A','男生B','男生C'],17:['桃子'],18:['水仙花精灵'],19:['桃子'],20:['水仙花精灵'],21:['桃子'],23:['男生C'],24:['男生A','男生B'],25:['男生C'],26:['男生A'],27:['桃子'],28:['男生A','男生B'],29:['男生C'],30:['男生C'],32:['男生C'],33:['男生C'],34:['桃子']}
# Actual shot numbers are assigned in the final table, kept explicit below.
subjects={1:['桃子'],3:['男生A','男生B','男生C'],4:['男生A','男生B','男生C'],5:['粉桃'],6:['桃子'],7:['水仙花精灵'],8:['桃子'],9:['桃子'],10:['风铃草精灵'],11:['男生C'],12:['桃子'],13:['粉桃'],14:['粉桃'],15:['粉桃'],16:['男生A','男生B','男生C'],17:['桃子'],18:['水仙花精灵'],19:['桃子'],20:['水仙花精灵'],21:['桃子'],23:['男生C'],24:['男生A','男生B'],25:['男生C'],26:['男生A'],27:['桃子'],28:['男生A','男生B'],29:['男生C'],30:['男生C'],32:['男生C'],33:['男生C'],34:['桃子']}
issues=[]
for sh in rows:
    cam=bpy.data.objects[sh['camera']]
    for f in range(sh['start'],sh['end']+1):
        s.frame_set(f);s.camera=cam;dg=bpy.context.evaluated_depsgraph_get()
        p=cam.matrix_world.translation
        if not(0<p.x<8.2 and 0<p.y<7.0 and .15<p.z<3.35):
            if len(issues)<500:issues.append({'shot':sh['number'],'frame':f,'issue':'camera_outside_room','position':list(p)})
        for n in subjects.get(sh['number'],[]):
            if n=='粉桃':t=bpy.data.objects['粉桃_整体移动'].matrix_world@Vector((0,.025,.14))
            else:t=bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
            uv=world_to_camera_view(s,cam,t)
            if not(0.04<uv.x<.96 and .04<uv.y<.96 and uv.z>0):
                if len(issues)<500:issues.append({'shot':sh['number'],'frame':f,'actor':n,'issue':'head_center_offscreen','uv':list(uv)})
            d=t-p
            hit,loc,normal,idx,obj,m=s.ray_cast(dg,p,d.normalized(),distance=d.length)
            if hit and obj and not obj.name.startswith(n) and (t-loc).length>.045:
                if len(issues)<500:issues.append({'shot':sh['number'],'frame':f,'actor':n,'issue':'head_center_occlusion','occluder':obj.name})
    if '--render' in sys.argv:
        folder=P/('审核帧_'+version);folder.mkdir(exist_ok=True)
        for tag,f in [('a',sh['start']),('b',(sh['start']+sh['end'])//2),('c',sh['end'])]:
            s.frame_set(f);s.camera=cam;s.render.resolution_x=640;s.render.resolution_y=360
            s.render.filepath=str(folder/('%02d_%s_%d.png'%(sh['number'],tag,f)));bpy.ops.render.render(write_still=True)
audio=[{'name':st.name,'start':st.frame_start,'end':st.frame_final_end,'mute':st.mute,'packed':bool(st.sound.packed_file)} for st in s.sequence_editor.strips if st.type=='SOUND']
report={'version':version,'shot_count':len(rows),'frames':s.frame_end,'reopened':True,'issues':issues,'audio':audio,'limits':'逐帧主脸中心投影和中心射线只是筛查，须结合起中末及关键动作图判断。'}
(P/('摄影机_'+version+'_筛查.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
from collections import Counter
print(json.dumps({'shots':len(rows),'issue_counts':dict(Counter((str(x['shot'])+'_'+x['issue']) for x in issues)),'audio':audio},ensure_ascii=False))
