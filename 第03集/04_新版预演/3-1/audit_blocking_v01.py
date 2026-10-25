import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
version=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'v01'
bpy.ops.wm.open_mainfile(filepath=str(P/('第03集_3-1_极简站位走位_'+version+'.blend')))
s=bpy.context.scene;s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
boxes={}
for inst in dg.object_instances:
    if not inst.is_instance or not inst.parent or inst.object.type!='MESH':continue
    name=inst.parent.original.name
    if not name.startswith(('Desk_R','Chair_R')):continue
    pts=[inst.matrix_world @ Vector(c) for c in inst.object.bound_box]
    if not pts:continue
    if name not in boxes:boxes[name]=[float('inf')]*3+[float('-inf')]*3
    b=boxes[name]
    for v in pts:
        for i in range(3):b[i]=min(b[i],v[i]);b[i+3]=max(b[i+3],v[i])
roots={n:bpy.data.objects[n+'_整体移动'] for n in ['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','粉桃']}
issues=[];mindist=99;near=[];previous={};speeds={n:0 for n in roots}
door=bpy.data.objects['Open door leaf 2'];door0=door.matrix_world.copy()
for f in range(1,1681):
    s.frame_set(f)
    for n,o in roots.items():
        p=o.matrix_world.translation.copy()
        if n in previous:speeds[n]=max(speeds[n],(p-previous[n]).length*24)
        previous[n]=p
        if n=='粉桃':continue
        rad=.238 if n.startswith('男') else .224
        for name,b in boxes.items():
            dx=max(b[0]-p.x,0,p.x-b[3]);dy=max(b[1]-p.y,0,p.y-b[4]);dist=math.hypot(dx,dy)-rad
            mindist=min(mindist,dist)
            if dist<0 and len(issues)<30:issues.append({'frame':f,'actor':n,'furniture':name,'overlap_m':round(-dist,3)})
    names=[n for n in roots if n!='粉桃']
    for i,n in enumerate(names):
        for m in names[i+1:]:
            a=roots[n].matrix_world.translation;b=roots[m].matrix_world.translation
            if math.hypot(a.x-b.x,a.y-b.y)<.46 and len(near)<20:near.append({'frame':f,'actors':[n,m]})
    assert all(abs(door.matrix_world[i][j]-door0[i][j])<1e-6 for i in range(4) for j in range(4))
assert boxes,'No furniture footprints discovered'
data={'reopened':True,'furniture_footprint_count':len(boxes),'furniture_min_clearance_m':round(mindist,3),'furniture_collision_samples':issues,'actor_overlap_samples':near,'root_peak_speed_mps':{k:round(v,3) for k,v in speeds.items()},'rear_door_static':True,'linked_libraries':len(bpy.data.libraries),'unpacked_images':[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'frames_checked':1680,'footprints':boxes,'limitations':'轴对齐家具包围盒+主体水平半径保守筛查，不替代摄影机遮脸/表演审核。'}
(P/('站位走位_'+version+'_审核.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k!='footprints'},ensure_ascii=False))
