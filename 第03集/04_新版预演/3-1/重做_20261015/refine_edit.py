"""Apply review findings to the new edit, including real audio packing."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-1_重新导演_工作_v03.blend'))
s=bpy.context.scene;N=1344
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def way(f,pts,smooth=True):
    if f<=pts[0][0]:return Vector(pts[0][1])
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if f<=b:return Vector(p).lerp(Vector(q),ease((f-a)/(b-a)) if smooth else (f-a)/(b-a))
    return Vector(pts[-1][1])
def key(o,f,paths=('location','rotation_euler')):
    for p in paths:o.keyframe_insert(data_path=p,frame=f)
def linear(o):
    if not o.animation_data:return
    ad=o.animation_data
    for l in ad.action.layers:
        for st in l.strips:
            bag=st.channelbag(ad.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def yaw(p,t):return -math.atan2(t[0]-p[0],t[1]-p[1])
peach=bpy.data.objects['桃子_整体移动'];P0=Vector((4.45,3.5,0))
fw=peach.matrix_world.to_quaternion()@Vector((0,1,0));ri=Vector((fw.y,-fw.x,0))
paths={
'男生A':[(1,(6.32,6.22,0)),(792,(6.32,6.22,0)),(807,(6.13,5.88,0)),(826,(5.91,4.93,0)),(1344,(5.91,4.93,0))],
'男生B':[(1,(6.83,6.57,0)),(798,(6.83,6.57,0)),(810,(6.9,6.10,0)),(826,(7.05,5.45,0)),(984,(7.05,5.45,0)),(1037,(6.65,5.21,0)),(1058,(6.55,5.20,0)),(1144,(6.55,5.20,0)),(1344,(6.64,5.30,0))],
'男生C':[(1,(7.42,6.19,0)),(795,(7.42,6.19,0)),(810,(7.62,5.75,0)),(821,(7.60,5.85,0)),(1185,(7.60,5.85,0)),(1195,(7.35,6.29,0)),(1205,(7.06,6.57,0)),(1344,(7.06,6.57,0))]}
for f in range(1,N+1):
    for n,pts in paths.items():
        o=bpy.data.objects[n+'_整体移动'];o.location=way(f,pts,False);to=P0
        if n=='男生B' and 1037<=f<=1136:to=way(f,[(1037,P0),(1060,(5.91,4.93,1)),(1120,(5.91,4.93,1)),(1136,P0)])
        if n=='男生C':to=way(f,[(1,P0),(1138,P0),(1155,(7.12,7,0)),(1265,(7.12,7,0)),(1284,P0),(1344,P0)])
        o.rotation_euler.z=yaw(o.location,to);key(o,f)
for n in paths:linear(bpy.data.objects[n+'_整体移动'])
rows=json.loads((P/'新版镜头表.json').read_text(encoding='utf-8'))
def h(n):return bpy.data.objects[n+'_头部朝向'].matrix_world.translation.copy()
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
for row in rows:
    i=row['id']
    if i not in [3,5,10,11,14,15]:continue
    cam=bpy.data.objects[row['name']];foc=cam.data.dof.focus_object
    if i==3:cam.data.lens=35;row['lens']=35
    if i==5:cam.data.lens=50;row['lens']=50
    if i==10:cam.data.lens=24;row['lens']=24
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update()
        if i==3:
            p=P0+fw*2.0-ri*.55+Vector((0,0,1.47))
            z=way(f,[(133,(1.39,0,0)),(157,(1.23,0,0)),(232,(1.23,0,0)),(266,(1.39,0,0))]).x
            t=peach.matrix_world@Vector((-.015,.075,z));fo=h('桃子').lerp(h('粉桃'),.45)
        elif i==5:
            p=P0+fw*1.95+ri*.24+Vector((0,0,1.49));t=h('桃子').lerp(h('风铃草精灵'),.08)-Vector((0,0,.15));fo=h('桃子')
        elif i==10:
            p=way(f,[(793,(7.60,3.25,1.65)),(815,(7.65,3.34,1.56)),(850,(7.57,3.18,1.62)),(900,(7.48,3.15,1.65))]);t=group(['男生A','男生B','男生C'])-Vector((.15,0,.40));fo=t
        elif i==11:
            p=Vector((5.17,3.36,1.50));t=h('男生A').lerp(h('男生B'),.25)-Vector((0,0,.07));fo=h('男生A')
        elif i==14:
            p=way(f,[(1145,(7.88,4.43,1.53)),(1185,(7.88,4.43,1.53)),(1207,(7.89,5.66,1.54)),(1216,(7.89,5.66,1.54))]);t=h('男生C')-Vector((0,0,.18));fo=h('男生C')
        else:
            p=Vector((8.05,5.65,1.50));t=Vector((7.23,6.74,1.25)).lerp(Vector((4.45,3.5,1.12)),ease((f-1278)/42));fo=t
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();foc.location=fo;key(cam,f);key(foc,f,('location',))
    linear(cam);linear(foc)

# Choose short attack paths that clear simplified people, at quarter-frame samples.
# Testing in world coordinates is stricter than checking only endpoints.
parts=[bpy.data.objects[n+'_'+part] for n in ['男生A','男生B','男生C'] for part in ['头','躯干']]
origin=Vector((3.9,3.94,1.46));ballreport=[]
for j in range(1,11):
    b=bpy.data.objects['球茎_%02d_路径占位'%j];start=793+6*(j-1);end=start+9
    s.frame_set(end);old=b.location.copy()
    poses=[]
    for k in range(37):
        f=start+k*.25;s.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
        poses.append([(p.matrix_world.inverted().copy(),min(p.matrix_world.to_3x3().col[q].length for q in range(3))) for p in parts])
    candidates=[old]+[Vector((old.x,6.965,z)) for z in [2.10,2.25,2.40,2.55]]
    selected=None
    for target in candidates:
        safe=True
        for k,posed in enumerate(poses):
            p=origin.lerp(target,k/36)
            for inv,axis in posed:
                if (inv@p).length<1+.075/axis+.025:
                    safe=False;break
            if not safe:break
        if safe:selected=target;break
    if selected is None:raise RuntimeError('No safe attack path for '+b.name)
    for f,loc in [(1,origin),(start-1,origin),(start,origin),(end,selected),(end+1,selected),(N,selected)]:
        b.location=loc;key(b,f,('location',))
    linear(b);ballreport.append({'name':b.name,'start':start,'end':end,'old_target':list(old),'target':list(selected),'quarter_frame_clearance':True})
(P/'球茎路径复查.json').write_text(json.dumps(ballreport,ensure_ascii=False,indent=2),encoding='utf-8')

for strip in s.sequence_editor.strips:
    if strip.type=='SOUND':
        name=Path(strip.sound.filepath.replace('\\','/')).name
        strip.sound.filepath=str(P/'声音'/name)
        if not Path(strip.sound.filepath).exists():raise RuntimeError('Missing sound '+name)
        strip.sound.pack()
        strip.sound.filepath='//声音/'+name
        if not strip.sound.packed_file:raise RuntimeError('Unpacked sound '+name)
s['制作状态']='2026-10-15整体重做审核版；接触/道具/群体投影/结尾遮挡已按独立复核修正；尚未Seedance生成验证'
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['name']]
# Saving with relative_remap=False keeps the verified project-local audio paths.
out=P/'第03集_3-1_Seedance参考预演_重做_v04.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
(P/'新版镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
dst=P/'构图复查_v04';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for i,fs in [(3,[156,183,210,232,266]),(5,[313,337,360]),(10,[793,811,835,860,900]),(13,[1060,1090]),(15,[1217,1227,1252,1280,1300,1320,1344])]:
    for f in fs:
        s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(i,f)));bpy.ops.render.render(write_still=True)
print('REFINED',out)
