import bpy,math,json,os
from mathutils import Vector
s=bpy.context.scene;out=os.path.dirname(bpy.data.filepath)
assert s.frame_end==980
shots=json.load(open(os.path.join(out,'摄影机清单_23镜.json'),encoding='utf-8'))
def curves(a):return [fc for l in a.layers for st in l.strips for bag in st.channelbags for fc in bag.fcurves]
def linear(o):
    for fc in curves(o.animation_data.action):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def remap(f):
    if f<=428:return f
    if f<=480:return 428+(f-428)*88/52
    return f+36
refs={sh['camera']:bpy.data.objects[sh['camera']] for sh in shots}
for o in s.objects:
    if not o.animation_data or not o.animation_data.action:continue
    old=o.animation_data.action;old.use_fake_user=True;a=old.copy();a.name=old.name+'_关系镜修订';o.animation_data.action=a
    for fc in curves(a):
        for k in fc.keyframe_points:
            for v in (k.co,k.handle_left,k.handle_right):v.x=remap(v.x)
        fc.update()
for m in s.timeline_markers:m.frame=round(remap(m.frame))
s.frame_end+=36
# First relation shot: foreground rider 1 turns back and gives a clear nod to the incoming queue.
body=bpy.data.objects['RIDER_01_坐姿上身'];head=bpy.data.objects['RIDER_01_头部朝向'];root=bpy.data.objects['CTRL_摩托01_整体移动']
def smooth(a):a=max(0,min(1,a));return a*a*(3-2*a)
poses=[]
for f in range(186,227):
    s.frame_set(f);w=smooth((f-186)/9)*(1-smooth((f-209)/17))
    poses.append((f,body.rotation_euler.copy(),head.rotation_euler.copy(),w))
for f,br,hr,w in poses:
    body.rotation_euler=br;body.rotation_euler.z-=.65*w
    head.rotation_euler=hr;head.rotation_euler.z-=1.95*w
    head.rotation_euler.y+=.24*math.sin(math.pi*max(0,min(1,(f-201)/11)))**2
    body.keyframe_insert('rotation_euler',frame=f);head.keyframe_insert('rotation_euler',frame=f)
linear(body);linear(head)
relation=refs[shots[3]['camera']];relation.data.lens=28
perspective=refs[shots[15]['camera']];perspective.data.lens=18
board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
def key(c,f,p,target):
    c.location=p;c.rotation_quaternion=(target-p).to_track_quat('-Z','Y');c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
for f in range(186,219):
    s.frame_set(f);bpy.context.view_layer.update();b=root.matrix_world.translation
    key(relation,f,b+Vector((3.5,-4.5,3.1)),b+Vector((-5,0,2.0)))
for f in range(660,720):
    s.frame_set(f);bpy.context.view_layer.update();m=board.matrix_world;h=head.matrix_world@Vector((0,0,.12))
    key(perspective,f,m@Vector((7,-1.7,1.25)),h+Vector((.2,0,-.2)))
linear(relation);linear(perspective)
d=bpy.data.cameras.new('双人摇晃全景_光学');d.lens=28;d.sensor_width=36;d.clip_start=.05;d.clip_end=250;d.passepartout_alpha=1
wide=bpy.data.objects.new('新增_双人摇晃全景',d);relation.users_collection[0].objects.link(wide);wide.rotation_mode='QUATERNION'
for f in range(481,517):
    u=(f-481)/35
    key(wide,f,Vector((2-.5*u,-16,9)),Vector((-.3,0,.8)))
linear(wide)
shots[3].update(content='1号前景_示意同伴先过',viewpoint='1号与后方车队的关系',lens=28)
shots[15].update(content='贴近板端广角_再次后溜',viewpoint='从板面近处感受陡坡与后溜',lens=18)
for i,sh in enumerate(shots):
    if i>=9:sh['start']+=36;sh['end']+=36
    # Shot 9 keeps its existing cut duration; its remaining action continues into the inserted wide.
shots.insert(9,dict(camera=wide.name,start=481,end=516,lens=28,viewpoint='1号与4号_互相制衡',content='全景_两人随板摇晃'))
refs[wide.name]=wide
for i,sh in enumerate(shots):
    cam=refs[sh['camera']];cam.name=f'CAM_{i+1:02d}_{sh["content"]}'
    sh.update(shot=i+1,camera=cam.name,time_start=(sh['start']-1)/24,time_end=sh['end']/24)
    cam['帧段']=f'{sh["start"]}—{sh["end"]}';cam['视角']=sh['viewpoint'];cam['内容']=sh['content']
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
for sh in shots:
    m=s.timeline_markers.new(f'{sh["shot"]:02d}｜{sh["content"]}',frame=sh['start']);m.camera=bpy.data.objects[sh['camera']]
text=json.dumps(shots,ensure_ascii=False,indent=2);open(os.path.join(out,'摄影机清单_24镜.json'),'w',encoding='utf-8').write(text)
t=bpy.data.texts.new('摄影机清单_24镜.json');t.write(text)
json.dump({'original_208_now':208,'inserted_wide':[481,516],'original_674_now':710,'frame_end':s.frame_end,'time_mapping':{'through_428':'unchanged','428_to_480':'stretch_to_428_to_516','after_480':'+36'},'user_live_edits_preserved':True},open(os.path.join(out,'三处镜头修改记录.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
s.frame_set(208);s.camera=relation
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('THREE_CAMERA_REVISIONS_SAVED',s.frame_end)
