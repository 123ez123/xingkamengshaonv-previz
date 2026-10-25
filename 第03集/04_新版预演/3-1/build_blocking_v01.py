"""Build a new local blocking version; never rebuild a user-edited output."""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
EP=P.parents[1]
SOURCE=EP/'03_场景母版/角色代理与初始站位/第03集_3-1_人物站位审核_v01.blend'
OUTPUT=P/'第03集_3-1_极简站位走位_v01.blend'
if OUTPUT.exists(): raise RuntimeError('Output already exists; preserve edits and choose a new version.')
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
s=bpy.context.scene
s.frame_start=1; s.frame_end=1680; s.render.fps=24
# Keep the saved local furniture state, including saved removals and adjustments.
before={o.name:list(o.matrix_world) for o in bpy.data.objects if any(c.name in ['01_ARCHITECTURE','02_OPENINGS','03_STUDENTS','04_FRONT_WALL','05_REAR_WALL'] for c in o.users_collection)}
furniture=[o.name for o in bpy.data.objects if o.type=='EMPTY' and o.name.startswith(('Desk_R','Chair_R'))]
for cname in ['11_第03集_3-1_人物简模','12_站位与手臂控制','13_站位审核相机_无动画']:
    c=bpy.data.collections.get(cname)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
for marker in list(s.timeline_markers): s.timeline_markers.remove(marker)
if s.sequence_editor: s.sequence_editor_clear()
for o in bpy.data.objects:
    if o.type=='CAMERA': o.hide_viewport=True; o.hide_render=True
actors=bpy.data.collections.new('11_新版_极简角色');s.collection.children.link(actors)
props=bpy.data.collections.new('12_新版_道具与弹丸');s.collection.children.link(props)
review=bpy.data.collections.new('13_新版_站位审核相机');s.collection.children.link(review)
def link(o,c):
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o)
def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
white=mat('新版_朝向白',(0.92,0.92,0.92))
colors={'桃子':(.94,.20,.46),'水仙花精灵':(.24,.72,.26),'风铃草精灵':(.52,.17,.73),'男生A':(.10,.28,.80),'男生B':(.91,.60,.08),'男生C':(.04,.65,.70),'粉桃':(1,.32,.055)}
mats={k:mat('新版_色标_'+k,v) for k,v in colors.items()}
def empty(name,c):
    o=bpy.data.objects.new(name,None);c.objects.link(o);o.empty_display_size=.13;return o
def sphere(name,loc,scale,m,parent=None,c=actors):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1)
    o=bpy.context.object;o.name=name;link(o,c);o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m)
    for poly in o.data.polygons:poly.use_smooth=True
    return o
def cube(name,loc,scale,m,parent=None,c=props):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o=bpy.context.object;o.name=name;link(o,c);o.parent=parent;o.location=loc;o.scale=scale;o.data.materials.append(m);return o
def face_angle(a,b):return -math.atan2(b[0]-a[0],b[1]-a[1])
roots={};heads={}
def human(name,h,xy,z,target):
    r=empty(name+'_整体移动',actors);r.location=(*xy,z);r.rotation_euler.z=face_angle(xy,target)
    r['身份']=name;r['身高米']=h;r['表演方式']='极简占位；完整人体、面部、肢体表演由提示词生成'
    sphere(name+'_整体下部',(0,0,h*.245),(h*.105,h*.085,h*.245),mats[name],r)
    sphere(name+'_身体',(0,0,h*.635),(h*.14,h*.095,h*.17),mats[name],r)
    hd=empty(name+'_头部朝向',actors);hd.parent=r;hd.location=(0,0,h-.15)
    sphere(name+'_头',(0,0,0),(.15,.13,.15),mats[name],hd)
    sphere(name+'_朝向标识',(0,.126,0),(.07,.014,.06),white,hd)
    roots[name]=r;heads[name]=hd
    return r
human('桃子',1.60,(4.45,3.5),0,(7,6.4))
human('水仙花精灵',1.55,(3.519071,3.551688),.25,(4.45,3.5))
human('风铃草精灵',1.55,(4.610080,2.581482),.25,(4.45,3.5))
human('男生A',1.70,(6.4,6.45),0,(4.45,3.5))
human('男生B',1.70,(7.02,6.39),0,(4.45,3.5))
human('男生C',1.70,(7.64,6.33),0,(4.45,3.5))
fox=empty('粉桃_整体移动',actors);roots['粉桃']=fox;fox['身份']='粉桃';fox['表演方式']='极简萌宠占位；表情与肢体由提示词完成'
sphere('粉桃_身体',(0,0,.07),(.075,.055,.065),mats['粉桃'],fox)
sphere('粉桃_头',(0,.025,.14),(.06,.05,.05),mats['粉桃'],fox)
sphere('粉桃_朝向标识',(0,.073,.14),(.028,.008,.024),white,fox)
for x in [-.035,.035]:
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.023,radius2=0,depth=.055)
    o=bpy.context.object;o.name='粉桃_识别耳';link(o,actors);o.parent=fox;o.location=(x,.017,.1825);o.data.materials.append(mats['粉桃'])
micmat=mat('新版_麦克风',(.55,.55,.58));bookmat=mat('新版_答案之书',(.75,.75,.78));ballmat=mat('新版_球茎',(.43,.54,.16))
peach=roots['桃子']
mic=empty('麦克风_指向占位_非手腕表演',props);mic.parent=peach;mic.location=(.27,.34,1.04)
cube('麦克风_杆',(0,0,0),(.055,.055,.28),micmat,mic)
sphere('麦克风_顶',(0,0,.17),(.075,.075,.07),micmat,mic,props)
book=cube('答案之书_左侧占位',(-.28,.18,.95),(.23,.07,.30),bookmat,peach)
cue=[(1,'开始_桃子挣扎_特写与旁人反应'),(145,'粉桃阻止_桃子看见粉桃'),(265,'短暂恢复_麦克风下压'),(337,'水仙看见桃子动摇'),(385,'失控回返_桃子特写'),(457,'风铃草与男生看到变化'),(553,'粉桃决定求援'),(601,'粉桃快速飞向前门'),(673,'男生看出口再看桃子'),(745,'桃子_水仙花精灵发动技能'),(865,'水仙_花语力量不能拿来报复'),(985,'桃子_听我的命令'),(1033,'水仙迟疑后服从'),(1129,'球茎高速发射_男生散开'),(1273,'男A_你你是什么东西'),(1345,'桃子_我不是东西'),(1393,'男B_这是个狠人连自己都骂'),(1513,'男C_快跑'),(1537,'男C奔向后门'),(1573,'后门拉不开_提示词表演'),(1633,'男C回头_结尾反应余量')]
for f,n in cue:s.timeline_markers.new('节拍_'+n,frame=f)
def key(o,f,loc=None,ang=None):
    if loc is not None:o.location=loc;o.keyframe_insert(data_path='location',frame=f)
    if ang is not None:o.rotation_euler.z=ang;o.keyframe_insert(data_path='rotation_euler',frame=f)
def motion(name,points):
    o=roots[name]
    for i,(f,p,target) in enumerate(points):
        key(o,f,p,face_angle(p,target))
    # Piecewise linear paths prevent Bezier overshoot through furniture.
    if o.animation_data:
        for slot in o.animation_data.action.slots:
            for layer in o.animation_data.action.layers:
                for strip in layer.strips:
                    bag=strip.channelbag(slot)
                    if bag:
                        for fc in bag.fcurves:
                            for k in fc.keyframe_points:k.interpolation='LINEAR'
petstart=tuple(peach.matrix_world @ Vector((-.25,.015,1.29)))
# Update matrix after parenting and root rotation before computing world shoulder.
bpy.context.view_layer.update();petstart=tuple(peach.matrix_world @ Vector((-.25,.015,1.29)))
motion('粉桃',[(1,petstart,(4.45,3.5)),(145,petstart,(4.45,3.5)),(193,(4.6,3.9,1.34),(4.45,3.5)),(265,(4.75,3.7,1.38),(4.45,3.5)),(553,(4.75,3.7,1.38),(4.45,3.5)),(589,(4.75,3.7,1.38),(1.26,6.9)),(601,(4.75,3.7,1.38),(1.26,6.9)),(625,(2.4,5.95,1.38),(1.26,6.9)),(643,(1.26,6.9,1.38),(1.3,7.8)),(655,(1.3,7.8,1.38),(1.3,8.8)),(673,(1.3,9,1.38),(1.3,10)),(1680,(1.3,9,1.38),(1.3,10))])
# The pet begins beside the left shoulder, rather than over the face.
for name in ['男生A','男生B','男生C']:
    p=tuple(roots[name].location)
    key(roots[name],1,p,face_angle(p,(4.45,3.5)))
motion('男生A',[(1,(6.4,6.45,0),(4.45,3.5)),(673,(6.4,6.45,0),(1.26,7)),(697,(6.4,6.45,0),(4.45,3.5)),(1129,(6.4,6.45,0),(4.45,3.5)),(1141,(6.4,6.45,0),(6.05,5.6)),(1165,(6.05,5.6,0),(5.8,4.7)),(1195,(5.8,4.7,0),(4.45,3.5)),(1273,(5.8,4.7,0),(4.45,3.5)),(1393,(5.8,4.7,0),(6.35,5.2)),(1513,(5.8,4.7,0),(4.45,3.5)),(1680,(5.8,4.7,0),(4.45,3.5))])
motion('男生B',[(1,(7.02,6.39,0),(4.45,3.5)),(673,(7.02,6.39,0),(1.26,7)),(697,(7.02,6.39,0),(4.45,3.5)),(1129,(7.02,6.39,0),(4.45,3.5)),(1141,(7.02,6.39,0),(6.9,5.6)),(1165,(6.9,5.6,0),(6.75,4.8)),(1195,(6.75,4.8,0),(4.45,3.5)),(1333,(6.75,4.8,0),(6.35,5.2)),(1375,(6.35,5.2,0),(5.8,4.7)),(1513,(6.35,5.2,0),(4.45,3.5)),(1680,(6.35,5.2,0),(4.45,3.5))])
motion('男生C',[(1,(7.64,6.33,0),(4.45,3.5)),(673,(7.64,6.33,0),(1.26,7)),(697,(7.64,6.33,0),(4.45,3.5)),(1129,(7.64,6.33,0),(4.45,3.5)),(1141,(7.64,6.33,0),(7.6,5.8)),(1165,(7.6,5.8,0),(7.15,5.65)),(1195,(7.15,5.65,0),(4.45,3.5)),(1513,(7.15,5.65,0),(7.06,6.7)),(1537,(7.15,5.65,0),(7.06,6.7)),(1573,(7.06,6.65,0),(7.06,7)),(1633,(7.06,6.65,0),(7.06,7)),(1645,(7.06,6.65,0),(4.45,3.5)),(1680,(7.06,6.65,0),(4.45,3.5))])
# Heads retain a readable orientation, without emoting or bobbing.
for name in ['水仙花精灵','风铃草精灵']:
    o=roots[name];p=tuple(o.location)
    key(o,1,p,face_angle(p,(4.45,3.5)))
    key(o,1081,p,face_angle(p,(4.45,3.5)))
    key(o,1105,p,face_angle(p,(7.0,6.3)))
    key(o,1680,p,face_angle(p,(7.0,6.3)))
for f,a in [(1,-math.pi/2),(241,-math.pi/2),(265,-.3),(361,-.3),(385,-math.pi/2),(1680,-math.pi/2)]:
    mic.rotation_euler.x=a;mic.keyframe_insert(data_path='rotation_euler',frame=f)
# Fast simple trajectory proxies. Appearance/emission and reactions are prompt work.
paths=[((3.75,3.85,1.45),(6.45,6.75,1.25)),((3.75,3.85,1.45),(6.6,6.98,1.6)),((3.75,3.85,1.45),(7.35,5.4,1.1)),((3.75,3.85,1.45),(6.8,5.0,.8)),((3.75,3.85,1.45),(6.1,6.95,1.0)),((3.75,3.85,1.45),(7.8,5.8,1.3)),((3.75,3.85,1.45),(5.9,4.4,.65)),((3.75,3.85,1.45),(7.2,6.95,1.8))]
for i,(a,b) in enumerate(paths):
    start=1129+i*7;end=start+7
    o=sphere('球茎_%02d_高速路径占位'%(i+1),a,(.09,.09,.09),ballmat,None,props)
    for f,p,scale in [(1,a,(0,0,0)),(start-1,a,(0,0,0)),(start,a,(.09,)*3),(end,b,(.09,)*3),(end+2,b,(0,0,0)),(1680,b,(0,0,0))]:
        o.location=p;o.scale=scale;o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='scale',frame=f)
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(o.animation_data.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def camera(name,loc,target,ortho=None):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);review.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();d.lens=36;d.passepartout_alpha=1
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    o['用途']='站位审核，不是剧情切镜';return o
top=camera('审核_俯视_非剧情相机',(4.1,3.5,13),(4.1,3.5,0),10.2)
wide=camera('审核_空间关系_非剧情相机',(1.4,1.6,3.05),(5.35,4.7,1.0))
front=camera('审核_桃子与双精灵_非剧情相机',(6.6,6.1,2.3),(4.1,3.1,1.2))
s.camera=wide;s.frame_set(1)
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1280;s.render.resolution_y=900;s.render.resolution_percentage=100
s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.background_type='WORLD';s.world.color=(.75,.75,.75)
# Cutaway visibility for convenient blocking review; geometry is retained.
cut=[o for o in bpy.data.objects if o.name=='Ceiling removable for plans' or any(c.name=='06_CEILING' for c in o.users_collection)]
for o in cut:o.hide_render=True;o.hide_set(True)
for c in ['08_CAMERAS','10_REFERENCE_GUIDES']:
    col=bpy.data.collections.get(c)
    if col:col.hide_render=True;col.hide_viewport=True
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.clip_end=200
s['当前阶段']='3-1极简站位走位审核；尚未搭剧情相机'
s['节奏']='70秒暂排，24fps；情绪反应为提示词预留，尚未配音估读'
s['模型约束']='所有角色包括桃子均无手臂与精细表情；白模仅锁位置朝向与路径'
s['场景来源']='本项目03_场景母版/角色代理与初始站位；复用本地已保存家具状态'
s['后门状态']='关闭且不做开门动画'
text=bpy.data.texts.new('阅读我_新版3-1')
text.write('本工程为极简站位/走位版，不是最终摄影机版。\n70秒为暂排。所有角色无四肢表演，完整人体由正式资产与提示词生成。\n时间轴节拍标记不绑定相机。按空格播放整体路径；反应段模型停住是给生成表演留时。\n前门供粉桃求援；后门保持关闭。天花仅为审核隐藏，建筑几何仍保留。\n保留本地起点工程当前17桌17椅，未从母版补回已删除家具。\n请另存用户修改版本，修改意见可用普通【修改】标记。\n')
try:bpy.ops.file.pack_all()
except Exception as e:print('PACK_NOTE',e)
# Structural invariants for this stage.
unchanged=all(name in bpy.data.objects and all(abs(bpy.data.objects[name].matrix_world[i][j]-matrix[i][j])<1e-5 for i in range(4) for j in range(4)) for name,matrix in before.items())
assert unchanged,'Saved environment transforms changed'
assert not any('臂' in o.name or '手指' in o.name for o in actors.objects)
assert not bpy.data.libraries
manifest={'source':str(SOURCE.relative_to(EP)),'output':OUTPUT.name,'stage':'blocking','fps':24,'frames':[1,1680],'seconds':70,'furniture':furniture,'environment_transforms_unchanged':unchanged,'actors':{k:{'height':o.get('身高米'),'color':colors[k]} for k,o in roots.items()},'cues':[{'frame':f,'seconds':(f-1)/24,'content':n} for f,n in cue],'limits':['无剧情摄影机','暂无临时对白，时长未锁定','球茎仅少量轨迹指示，正式密集攻击和家具损坏待生成/后续连续性处理','四肢和面部均由提示词完成']}
(P/'站位走位_v01_状态.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))
# Only necessary representative review frames, never a full animation render.
for name,cam,f in [('01_初始俯视',top,1),('02_初始人物关系',front,1),('03_攻击散开俯视',top,1195),('04_后门失败俯视',top,1645)]:
    s.frame_set(f);s.camera=cam;s.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True)
print('BLOCKING_BUILD_DONE',OUTPUT)
