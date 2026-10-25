import bpy,json,math,wave,io,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent
filename=sys.argv[sys.argv.index('--file')+1] if '--file' in sys.argv else '第03集_3-3_Seedance参考预演_完整_v04.blend'
bpy.ops.wm.open_mainfile(filepath=str(P/filename));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
human=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪'];pets=['粉桃','紫珞','冰果']
roots={n:bpy.data.objects[n+'_整体移动'] for n in human+pets};heads={n:bpy.data.objects[n+'_头部朝向'] for n in human+pets}
report=dict(file=filename,scope='技术与连续帧核验，不等同于Seedance实际生成或人类观众认可',frames=N,fps=s.render.fps,seconds=N/s.render.fps,camera_markers=sum(m.camera is not None for m in s.timeline_markers),libraries=[l.filepath for l in bpy.data.libraries])
report['sounds']=[]
for q in s.sequence_editor.strips:
    if q.type!='SOUND':continue
    parsed=False
    if q.sound.packed_file:
        with wave.open(io.BytesIO(q.sound.packed_file.data),'rb') as w:parsed=w.getnframes()>0
    report['sounds'].append(dict(name=q.name,start=q.frame_final_start,end=q.frame_final_end,packed=bool(q.sound.packed_file),wave_parsed=parsed,relative=q.sound.filepath.startswith('//'),external_exists=Path(bpy.path.abspath(q.sound.filepath)).exists(),mute=q.mute,inside=q.frame_final_start>=1 and q.frame_final_end<=N+1))
instances=[o for o in s.objects if o.instance_type=='COLLECTION'];report['furniture']={k:sum(k in (o.name+' '+o.instance_collection.name).lower() for o in instances) for k in ['desk','chair']}
report['packed_images']=[dict(name=i.name,packed=bool(i.packed_file)) for i in bpy.data.images if i.type=='IMAGE']
door=bpy.data.objects['Open door leaf 2'];s.frame_set(1);door0=door.matrix_world.copy();door_delta=0
badbounds=[];hover={n:[99,-99] for n in ['水仙花精灵','风铃草精灵']};prev={};crossings=[];speed=[];portrait=[];unintended=[];charge=[]
primary={1:['男生C'],2:['桃子'],3:['风铃草精灵'],4:['桃子'],5:['男生C'],6:['男生A','男生B'],8:['桃子'],10:['男生C'],11:['男生A','男生B'],12:['男生C'],14:['桃子'],15:['桃子'],17:['桃子'],18:['严诺一'],19:['严诺一','欧阳雪'],20:['欧阳雪'],21:['桃子'],22:['严诺一'],23:['欧阳雪'],24:['桃子'],25:['严诺一'],26:['桃子'],27:['桃子'],28:['水仙花精灵'],29:['桃子'],30:['水仙花精灵'],31:['严诺一'],32:['严诺一'],33:['严诺一'],34:['严诺一'],35:['桃子'],39:['严诺一'],40:['严诺一'],41:['严诺一'],42:['桃子'],43:['严诺一'],44:['桃子'],45:['桃子'],46:['严诺一'],47:['紫珞'],48:['严诺一'],49:['严诺一'],50:['严诺一'],51:['严诺一'],52:['桃子'],53:['桃子','严诺一'],54:['桃子'],55:['严诺一'],56:['桃子'],57:['桃子'],59:['桃子'],60:['严诺一'],61:['桃子','严诺一'],62:['桃子'],63:['严诺一'],64:['桃子'],65:['桃子','严诺一'],66:['桃子','严诺一'],67:['严诺一'],68:['桃子','严诺一'],69:['桃子'],70:['男生A','男生C'],71:['桃子'],72:['男生A'],73:['男生B'],74:['男生C'],75:['桃子','严诺一']}
events=json.loads((P/'球茎事件.json').read_text(encoding='utf-8'));parts=[bpy.data.objects[n+'_'+part] for n in ['桃子','严诺一','男生A','男生B','男生C'] for part in ['头','躯干']]
def bvh(obj):
    me=obj.data;return BVHTree.FromPolygons([obj.matrix_world@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
ri=0
for f in range(1,N+1):
    s.frame_set(f);bpy.context.view_layer.update()
    while ri+1<len(rows) and rows[ri+1]['start']<=f:ri+=1
    row=rows[ri];cam=bpy.data.objects[row['camera']]
    door_delta=max(door_delta,max(abs(door.matrix_world[i][j]-door0[i][j]) for i in range(4) for j in range(4)))
    for n in ['男生A','男生B','男生C']:
        p=roots[n].matrix_world.translation
        if not(6.25<=p.x<=7.85 and 4.4<=p.y<=6.85 and abs(p.z)<.001):badbounds.append(dict(frame=f,actor=n,position=list(p)))
    for n in ['桃子','水仙花精灵','风铃草精灵']:
        p=roots[n].matrix_world.translation
        if not(2.3<=p.x<=6.55 and 2.4<=p.y<=5.0):badbounds.append(dict(frame=f,actor=n,position=list(p)))
    for n in hover:hov=roots[n].location.z;hover[n][0]=min(hover[n][0],hov);hover[n][1]=max(hover[n][1],hov)
    for n in ['严诺一','欧阳雪']+pets:
        p=roots[n].location.copy();visible=max(roots[n].scale)>.5
        if n in prev:
            p0,v0=prev[n]
            if visible and v0 and (p0.y-7)*(p.y-7)<=0 and abs(p.y-p0.y)>.001:crossings.append(dict(frame=f,actor=n,x=p.x,direction='enter' if p.y<p0.y else 'exit'))
            if n=='严诺一' and visible and v0:speed.append((f,(p-p0).length*24))
        prev[n]=(p,visible)
    for n in primary.get(row['id'],[]):
        if n in ['欧阳雪','严诺一'] and max(roots[n].scale)<.5:continue
        q=world_to_camera_view(s,cam,heads[n].matrix_world.translation)
        if not(.025<q.x<.975 and .025<q.y<.975 and q.z>.08):portrait.append(dict(frame=f,shot=row['id'],actor=n,projection=list(q)))
    for ev in events:
        if not ev['start']<=f<ev['end']:continue
        ball=bpy.data.objects[ev['name']];radius=max(ball.matrix_world.to_3x3().col[k].length for k in range(3));pos=ball.matrix_world.translation
        if radius<.001:continue
        for ob in parts:
            if ob.name.startswith('严诺一') and ev['kind'] in ['hit','graze']:continue
            axes=[ob.matrix_world.to_3x3().col[k].length for k in range(3)];q=ob.matrix_world.inverted()@pos
            if q.length<1+radius/min(axes):unintended.append(dict(frame=f,ball=ball.name,intent=ev['kind'],part=ob.name,normalized_distance=q.length,conservative=True))
    if R[49]['start']<=f<=R[53]['end']:
        # Exact mesh-surface overlaps for the fast approach and its neighbouring fairies.
        for a,b in [('严诺一_躯干','水仙花精灵_躯干'),('严诺一_头','水仙花精灵_头'),('严诺一_躯干','风铃草精灵_躯干'),('严诺一_头','桃子_头')]:
            oa=bpy.data.objects[a];ob=bpy.data.objects[b]
            if (oa.matrix_world.translation-ob.matrix_world.translation).length<1.0 and bvh(oa).overlap(bvh(ob)):charge.append(dict(frame=f,parts=[a,b]))
report['space']={'constraint_violations':badbounds,'rear_door_max_matrix_delta':door_delta,'fairy_root_hover':hover,'visible_door_crossings':crossings}
report['framing_candidates']=portrait;report['projectile_conservative_candidates']=unintended;report['charge_mesh_overlaps']=charge
report['nuo_peak_speed_m_s']=max(v for f,v in speed);report['charge_speed_m_s']=[(f,v) for f,v in speed if R[49]['start']<=f<=R[53]['end']]
report['findings']=[]
if badbounds:report['findings'].append('角色超出用户确认空间区域')
if door_delta>1e-7:report['findings'].append('后门发生变换')
if any(not(.77<=c['x']<=1.75) for c in crossings):report['findings'].append('可见出入未走前门')
if not all(q['packed'] and q['wave_parsed'] and q['relative'] and q['external_exists'] and not q['mute'] and q['inside'] for q in report['sounds']):report['findings'].append('声音打包/路径/时长问题')
if portrait:report['findings'].append('主要人物头部出框候选，需按镜头意图复核')
if unintended:report['findings'].append('非预定球茎碰撞保守候选')
if charge:report['findings'].append('冲入段角色mesh表面相交')
report['notes']=['射线/碰撞与构图阈值是技术证据，非剧情合格证明。','球茎检查以椭球膨胀作保守筛查，候选需判别误报；严诺一的三处命中及两处擦过是剧本有意事件。','正常速度播放材料另行生成；本脚本不声称人类已完整观看。']
out=P/('技术核验_'+Path(filename).stem.split('_')[-1]+'.json');out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(dict(file=filename,findings=report['findings'],framing=len(portrait),projectile_candidates=len(unintended),charge_overlaps=len(charge),sounds=len(report['sounds']),crossings=crossings),ensure_ascii=False))
