"""3-1 fresh blocking and editorial. Reuse saved architecture, never old camera logic."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector

P=Path(__file__).resolve().parent
SOURCE=P.parent/'第03集_3-1_电影化关系运镜与对白_v13.blend'
REV=3 if '--revision3' in sys.argv else 2 if '--revision2' in sys.argv else 1
OUT=P/('第03集_3-1_重新导演_工作_v%02d.blend'%REV)
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
s=bpy.context.scene; s.frame_set(1)
N=1344; FPS=24
s.frame_start=1;s.frame_end=N;s.render.fps=FPS
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
# Preserve saved user furniture and architecture; discard rejected proxy/camera animation.
for c in list(bpy.data.collections):
    if c.name[:2].isdigit() and int(c.name[:2])>=11:
        for o in list(c.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
oldnotes=[{'name':m.name,'frame':m.frame} for m in s.timeline_markers]
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
if s.sequence_editor:
    for q in list(s.sequence_editor.strips):s.sequence_editor.strips.remove(q)
s.camera=None

def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
actors=collection('11_重做_极简连体代理');props=collection('12_重做_道具与攻击路径')
cams=collection('13_重做_摄影覆盖');focuses=collection('14_重做_焦点_不渲染')
def empty(name,col,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);col.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.07;return o
def material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    nd=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    nd.inputs['Base Color'].default_value=(*color,1);nd.inputs['Roughness'].default_value=.8
    return m
colors={'桃子':(.8,.18,.40),'水仙花精灵':(.18,.61,.26),'风铃草精灵':(.43,.20,.73),'男生A':(.10,.32,.75),'男生B':(.89,.56,.10),'男生C':(.08,.61,.67),'粉桃':(.95,.37,.07)}
mat={n:material('重做_身份_'+n,c) for n,c in colors.items()}
front={n:material('重做_脸向_'+n,tuple(min(1,v*.45+.48) for v in c)) for n,c in colors.items()}
eye=material('重做_目光方向标识',(.045,.045,.055));neutral=material('重做_道具中性灰',(.48,.50,.53))
bulbmat=material('重做_水仙球茎',(.85,.78,.57))
def meshmove(o,name,col,parent,loc,scale,ma):
    o.name=name
    for c in list(o.users_collection):c.objects.unlink(o)
    col.objects.link(o);o.parent=parent;o.location=loc;o.scale=scale
    o.data.materials.clear();o.data.materials.append(ma)
    for p in o.data.polygons:p.use_smooth=True
    return o
def ell(name,parent,loc,scale,ma,col=actors):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8)
    return meshmove(bpy.context.object,name,col,parent,loc,scale,ma)
def box(name,parent,loc,scale,ma,col=props):
    bpy.ops.mesh.primitive_cube_add(size=1)
    return meshmove(bpy.context.object,name,col,parent,loc,scale,ma)
def profile(name,parent,ma):
    # One solid, flat-bottom lower mass. No fingers, limbs, clothes or deformation performance.
    rings=[(.015,.105,.09),(.10,.14,.115),(.45,.15,.12),(.73,.135,.11),(.84,.10,.08)]
    verts=[];faces=[];K=16
    for z,x,y in rings:
        verts.extend((x*math.cos(2*math.pi*i/K),y*math.sin(2*math.pi*i/K),z) for i in range(K))
    faces.append(tuple(reversed(range(K))))
    for j in range(len(rings)-1):
        for i in range(K):faces.append((j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i))
    faces.append(tuple((len(rings)-1)*K+i for i in range(K)))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(ma)
    o=bpy.data.objects.new(name,me);actors.objects.link(o);o.parent=parent
    for p in me.polygons:p.use_smooth=len(p.vertices)==4
    return o
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def way(f,pts,smooth=True):
    if f<=pts[0][0]:return Vector(pts[0][1])
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if f<=b:return Vector(p).lerp(Vector(q),ease((f-a)/(b-a)) if smooth else (f-a)/(b-a))
    return Vector(pts[-1][1])
def scalar(f,pts):return way(f,[(a,(v,0,0)) for a,v in pts]).x
def yaw(pos,target):return -math.atan2(target[0]-pos[0],target[1]-pos[1])
def key(o,f,paths=('location','rotation_euler')):
    for path in paths:o.keyframe_insert(data_path=path,frame=f)
def linear(o):
    ad=o.animation_data
    if not ad or not ad.action:return
    for layer in ad.action.layers:
        for st in layer.strips:
            bag=st.channelbag(ad.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
roots={};hips={};heads={};lowers={}
base={'桃子':(4.45,3.5,0),'水仙花精灵':(3.519071,3.551688,.25),'风铃草精灵':(4.61008,2.581482,.25),'男生A':(6.32,6.22,0),'男生B':(6.83,6.57,0),'男生C':(7.42,6.19,0)}
for n,pos in base.items():
    root=empty(n+'_整体移动',actors,loc=pos);root.rotation_euler.z=yaw(pos,(6.9,6.2)) if n in ['桃子','水仙花精灵','风铃草精灵'] else yaw(pos,base['桃子'])
    root['生成绑定']=n+'正式资产；形状颜色仅占位，生成完整身体';roots[n]=root
    hi=1.70 if n.startswith('男') else 1.60 if n=='桃子' else 1.55
    fac=hi/1.6
    lower=profile(n+'_整体下肢_无关节表演',root,mat[n]);lower.scale.z=fac;lowers[n]=lower
    hip=empty(n+'_腰部整体倾身',actors,root,(0,0,.78*fac));hips[n]=hip
    ell(n+'_躯干',hip,(0,0,.28*fac),(.20,.135,.34*fac),mat[n])
    ell(n+'_颈部连接',hip,(0,0,.54*fac),(.068,.068,.10*fac),mat[n])
    hd=empty(n+'_头部朝向',actors,hip,(0,0,.675*fac));heads[n]=hd
    ell(n+'_头',hd,(0,0,0),(.14,.12,.145*fac),mat[n])
    ell(n+'_脸向面',hd,(0,.101,0),(.096,.034,.093),front[n])
    for i,x in enumerate([-.034,.034]):ell(n+'_目光标'+str(i),hd,(x,.131,.020),(.008,.008,.008),eye)
    if '精灵' in n:
        for side in [-1,1]:
            w=ell(n+'_翼占位'+str(side),hip,(side*.22,-.11,.33),(.12,.025,.26),front[n]);w.rotation_euler.y=side*.35
    root['尺寸米']=hi;root['脚离地米']=.25 if '精灵' in n else 0

P0=Vector(base['桃子']);fw=Vector((math.sin(-roots['桃子'].rotation_euler.z),math.cos(roots['桃子'].rotation_euler.z),0));ri=Vector((fw.y,-fw.x,0))
peach=roots['桃子']
mic=empty('魔法麦克风_右手动作占位',props,peach,(.27,.29,1.08))
ell('魔法麦克风_柄',mic,(0,0,.105),(.023,.023,.11),neutral,props)
ell('魔法麦克风_顶',mic,(0,0,.235),(.043,.043,.05),front['桃子'],props)
book=box('答案之书_左手占位',peach,(-.255,.16,.93),(.19,.065,.27),neutral)
book.rotation_euler=(.14,-.10,.05)
tabmesh=bpy.data.meshes.new('左肩衣服_接触形');tabmesh.from_pydata([(0,-.018,-.020),(0,.018,-.020),(0,-.018,.020),(0,.018,.020),(-1,0,0)],[],[(0,1,4),(1,3,4),(3,2,4),(2,0,4)]);tabmesh.materials.append(mat['桃子'])
tab=bpy.data.objects.new('桃子_左肩衣服牵拉_接触占位',tabmesh);props.objects.link(tab);tab.parent=peach;tab.location=(-.17,-.025,1.24)
tab['生成说明']='粉桃衔住衣服向后拉动的极简接触证据；生成自然衣料褶皱，不生成绳索或新增器物'
fox=empty('粉桃_整体移动',actors);roots['粉桃']=fox
ell('粉桃_身体',fox,(0,-.012,.065),(.066,.052,.068),mat['粉桃'])
fh=empty('粉桃_头部朝向',actors,fox,(0,.012,.14));heads['粉桃']=fh
ell('粉桃_头',fh,(0,0,0),(.057,.051,.049),mat['粉桃'])
ell('粉桃_脸向',fh,(0,.043,0),(.038,.020,.034),front['粉桃'])
for i,x in enumerate([-.019,.019]):ell('粉桃_目光标'+str(i),fh,(x,.059,.01),(.004,.004,.004),eye)
for side in [-1,1]:
    ear=ell('粉桃_耳'+str(side),fh,(side*.036,-.001,.048),(.018,.016,.032),mat['粉桃']);ear.rotation_euler.y=side*.35
tail=ell('粉桃_尾占位',fox,(0,-.075,.065),(.033,.065,.036),mat['粉桃']);tail.rotation_euler.x=.4
handle=box('后门把手_接触位置',None,(7.39,6.963,1.04),(.15,.033,.025),neutral)

boypaths={
'男生A':[(1,base['男生A']),(792,base['男生A']),(807,(6.13,5.88,0)),(835,(5.94,5.32,0)),(860,(5.91,4.93,0)),(1344,(5.91,4.93,0))],
'男生B':[(1,base['男生B']),(798,base['男生B']),(820,(6.9,6.10,0)),(852,(7.05,5.45,0)),(984,(7.05,5.45,0)),(1037,(6.65,5.21,0)),(1058,(6.55,5.20,0)),(1144,(6.55,5.20,0)),(1344,(6.64,5.30,0))],
'男生C':[(1,base['男生C']),(795,base['男生C']),(816,(7.43,5.66,0)),(848,(7.38,5.59,0)),(1177,(7.38,5.59,0)),(1195,(7.25,6.1,0)),(1217,(7.06,6.57,0)),(1344,(7.06,6.57,0))]}
leans={
'男生A':[(1,(9,-8,0)),(250,(11,-7,0)),(285,(2,-2,0)),(312,(2,-2,0)),(366,(13,-9,0)),(792,(14,-8,0)),(805,(27,-16,-.08)),(830,(12,13,-.04)),(860,(17,-5,-.02)),(901,(14,-7,-.01)),(1037,(11,-9,-.01)),(1344,(14,-9,-.02))],
'男生B':[(1,(14,12,-.03)),(285,(5,5,0)),(312,(5,5,0)),(366,(17,13,-.04)),(798,(16,12,-.04)),(820,(31,-14,-.24)),(850,(25,13,-.21)),(880,(17,9,-.08)),(1037,(17,9,-.05)),(1060,(-10,8,-.025)),(1125,(-9,8,-.025)),(1150,(17,10,-.05)),(1344,(16,11,-.04))],
'男生C':[(1,(7,-12,-.01)),(312,(8,-10,-.01)),(366,(14,-15,-.03)),(795,(14,-12,-.03)),(810,(23,-24,-.11)),(835,(15,16,-.06)),(865,(12,-9,-.03)),(1145,(12,-10,-.03)),(1183,(-18,-7,-.05)),(1217,(-10,4,-.02)),(1227,(-23,7,-.04)),(1238,(10,-5,-.02)),(1252,(-25,6,-.045)),(1264,(12,-4,-.02)),(1284,(13,-8,-.02)),(1344,(14,-9,-.02))]}
for f in range(1,N+1):
    for n in base:
        rt=roots[n];hp=hips[n];hd=heads[n]
        if n.startswith('男'):
            rt.location=way(f,boypaths[n],False)
            to=Vector(base['桃子'])
            if n=='男生B' and 1037<=f<=1136:to=way(f,[(1037,base['桃子']),(1060,(5.91,4.93,1)),(1120,(5.91,4.93,1)),(1136,base['桃子'])])
            if n=='男生C':
                to=way(f,[(1,base['桃子']),(1138,base['桃子']),(1155,(7.12,7.0,0)),(1265,(7.12,7.0,0)),(1284,base['桃子']),(1344,base['桃子'])])
            rt.rotation_euler.z=yaw(rt.location,to)
            v=way(f,leans[n]);hp.rotation_euler=(math.radians(v.x),math.radians(v.y),0);hp.location.z=.78*(1.7/1.6)+v.z
            lowers[n].scale.z=(1.7/1.6)*(hp.location.z/(.78*(1.7/1.6)))
            key(lowers[n],f,('scale',));key(rt,f);key(hp,f)
        elif '精灵' in n:
            rt.location.z=.25+.04*math.sin(2*math.pi*(f-1)/96+(0 if n.startswith('水') else math.pi))
            desired=yaw(Vector(base[n]),P0)-rt.rotation_euler.z
            weight=scalar(f,[(1,.65),(313,.75),(457,1),(765,1),(786,0),(1344,0)]) if n.startswith('水') else scalar(f,[(1,.45),(313,.9),(384,.9),(430,.6),(1344,.6)])
            hd.rotation_euler.z=desired*weight
            hd.rotation_euler.x=-.04*weight
            key(rt,f);key(hd,f)
    hp=hips['桃子'];hd=heads['桃子']
    hp.rotation_euler.x=math.radians(scalar(f,[(1,0),(132,2),(185,-2),(276,-2),(313,-2),(360,0),(661,-4),(720,0),(1344,0)]))
    glance=scalar(f,[(1,0),(146,0),(172,1),(223,1),(254,.6),(276,.4),(313,.2),(337,0),(1344,0)])
    hd.rotation_euler=(-.46*glance,0,.76*glance)
    # Coarse stop/re-aim, no simulated wrist/arm performance.
    down=scalar(f,[(1,0),(181,0),(216,1),(313,1),(354,0),(1344,0)])
    mic.location.z=1.08-.12*down;mic.rotation_euler.x=-math.pi/2-.85*down
    key(hp,f);key(hd,f);key(mic,f)
    s.frame_set(f);bpy.context.view_layer.update()
    if f<=420:
        local=way(f,[(1,(-.25,.025,1.29)),(133,(-.25,.025,1.29)),(156,(-.245,-.025,1.10)),(168,(-.245,-.025,1.10)),(183,(-.36,-.025,1.10)),(195,(-.245,-.025,1.10)),(210,(-.36,-.025,1.10)),(225,(-.245,-.025,1.10)),(250,(-.30,.06,1.16)),(384,(-.30,.06,1.16)),(402,(-.34,.18,1.16)),(420,(-.34,.18,1.16))])
        fox.location=peach.matrix_world@local
        target=peach.matrix_world@Vector((-.12,-.025,1.24)) if 145<=f<=236 else peach.matrix_world@Vector((-.12,.07,1.25)) if f<397 else Vector((1.3,7.0,1.3))
        tab.scale=(max(.008,-local.x-.064-.17),1,1) if 156<=f<=225 else (0,0,0);key(tab,f,('scale',))
    else:
        start=peach.matrix_world@Vector((-.34,.18,1.16))
        fox.location=way(f,[(420,start),(429,(3.90,4.12,1.40)),(438,(2.55,5.40,1.45)),(447,(1.42,6.65,1.45)),(451,(1.42,7.15,1.45)),(456,(1.42,8.30,1.45)),(1344,(1.42,8.30,1.45))],False)
        target=Vector((1.42,8.8,1.45))
    fox.rotation_euler.z=yaw(fox.location,target);fox.scale=(1,1,1) if f<=456 else (0,0,0);key(fox,f);key(fox,f,('scale',))

# Fast, readable paths: no hit on a pupil, clear impacts on walls/desks.
projectiles=[]
shots_bulb=[(793,(7.85,6.965,1.90)),(799,(6.15,6.965,1.17)),(805,(7.48,6.965,.65)),(811,(6.95,6.965,1.38)),(817,(7.8,6.965,1.05)),(823,(5.50,5.98,.82)),(829,(7.60,6.965,1.70)),(835,(6.08,6.965,.70)),(841,(7.35,6.965,1.93)),(847,(5.60,5.90,.87))]
origin=Vector((3.9,3.94,1.46))
for i,(start,end) in enumerate(shots_bulb,1):
    b=ell('球茎_%02d_路径占位'%i,None,origin,(.075,.075,.075),bulbmat,props);projectiles.append(b)
    for f,loc,scale in [(1,origin,0),(start-1,origin,0),(start,origin,1),(start+9,Vector(end),1),(start+10,Vector(end),0),(N,Vector(end),0)]:
        b.location=loc;b.scale=(.075*scale,)*3;key(b,f,('location','scale'))
    b['生成说明']='参考球茎高速路径，成片增为几十颗；击周围墙桌，不添加人物命中'
for o in list(actors.objects)+list(props.objects):linear(o)

def h(n):return heads[n].matrix_world.translation.copy()
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
def camrow(i,a,b,title,lens,fstop,view,motive):return dict(id=i,start=a,end=b,name='CAM_%02d_'%i+title,title=title,lens=lens,fstop=fstop,view=view,motive=motive)
rows=[
camrow(1,1,72,'被瞄准的处境',32,8,'男生C肩侧','前景男生与远处桃子、精灵，先读威胁距离'),
camrow(2,73,132,'桃子挣扎',75,4,'桃子','短推贴近挣扎；暂时不换焦点'),
camrow(3,133,276,'劝阻确实让她收手',42,5.6,'粉桃与桃子','下摇发现扯衣，停清接触；上摇回桃子，麦克风确实降低'),
camrow(4,277,312,'男生一瞬希望',55,5.6,'男生A与B','停看姿态松动，收手的结果'),
camrow(5,313,384,'报复重新占上风',60,4,'桃子与风铃草','桃子前景重抬麦克风，风铃草在后景见证'),
camrow(6,385,456,'粉桃决定求援',28,8,'粉桃','短停判断，然后循飞行方向小幅摇移，前门为明确落点'),
camrow(7,457,660,'命令与水仙拒绝',50,3.2,'桃子到水仙','前景桃子下令；听到水仙拒绝后拉焦，关系留在同一画面'),
camrow(8,661,720,'桃子强令',75,4,'桃子','逼近半步的短推随厉声停住，形成权力升级'),
camrow(9,721,792,'水仙被迫服从',60,4,'水仙','先看桃子停顿，说是后转向目标，镜头留出发射方向'),
camrow(10,793,900,'抱团被打散',28,8,'受威胁的男生','侧跟避闪与擦过的弹丸，保留三个不同去向'),
camrow(11,901,984,'惊恐发问',55,5.6,'男生A','A前B后在同一关系框，保留缩退'),
camrow(12,985,1036,'失控中的回嘴',75,4,'桃子','短促正面回应；笑点仍从失控里发生'),
camrow(13,1037,1144,'恐惧中的低语',50,5.6,'男生B与A','B靠近A说话，两人保持清楚，不拆成台词单人镜'),
camrow(14,1145,1216,'看见出口并逃跑',35,8,'男生C','循出口目光，跟C奔后门，接下镜连续动作'),
camrow(15,1217,1344,'出口失败仍被盯住',24,8,'男生C','先读身体拉门和门不动，再循回头摇向桃子，最后停住')]

def pose(i,f):
    if i==1:
        p=way(f,[(1,(7.88,6.74,1.80)),(72,(7.96,6.78,1.78))]);t=Vector((4.95,4.0,1.37));fo=h('桃子')
    elif i==2:
        p=P0+fw*scalar(f,[(73,1.72),(132,1.64)])+ri*.28+Vector((0,0,1.47));t=h('桃子')-Vector((0,0,.015));fo=h('桃子')
    elif i==3:
        p=P0+fw*1.65-ri*.65+Vector((0,0,1.43))
        w=scalar(f,[(133,.23),(157,.64),(213,.64),(255,.30),(276,.26)])
        t=h('桃子').lerp(h('粉桃'),w)-Vector((0,0,.055));fo=h('桃子').lerp(h('粉桃'),.45)
    elif i==4:
        p=Vector((5.83,4.48,1.48));t=group(['男生A','男生B'])-Vector((0,0,.09));fo=t
    elif i==5:
        p=P0+fw*1.75+ri*.24+Vector((0,0,1.49));t=h('桃子').lerp(h('风铃草精灵'),.12)-Vector((0,0,.02));fo=h('桃子')
    elif i==6:
        p=way(f,[(385,(5.25,4.38,1.55)),(420,(5.25,4.38,1.55)),(456,(4.8,4.63,1.57))])
        t=way(f,[(385,h('粉桃')),(415,h('粉桃')),(448,(1.42,7.05,1.48)),(456,(1.42,7.3,1.48))]);fo=t
    elif i==7:
        p=way(f,[(457,(5.43,4.85,1.56)),(660,(5.38,4.89,1.56))]);t=h('桃子').lerp(h('水仙花精灵'),.40)-Vector((0,0,.02))
        fo=h('桃子').lerp(h('水仙花精灵'),scalar(f,[(457,0),(546,0),(569,1),(660,1)]))
    elif i==8:
        p=P0+fw*scalar(f,[(661,1.73),(682,1.61),(720,1.61)])+ri*.35+Vector((0,0,1.43));t=h('桃子');fo=t
    elif i==9:
        p=Vector((4.80,4.65,1.68));t=h('水仙花精灵')-Vector((0,0,.065));fo=h('水仙花精灵')
    elif i==10:
        p=way(f,[(793,(7.45,3.93,1.59)),(822,(7.55,4.10,1.51)),(865,(7.43,3.72,1.59)),(900,(7.32,3.62,1.61))])
        t=group(['男生A','男生B','男生C'])-Vector((0,0,.32));fo=t
    elif i==11:
        p=Vector((5.17,3.36,1.50));t=h('男生A').lerp(h('男生B'),.25)-Vector((0,0,.07));fo=h('男生A')
    elif i==12:
        p=P0+fw*1.62+ri*.26+Vector((0,0,1.48));t=h('桃子');fo=t
    elif i==13:
        p=way(f,[(1037,(6.25,3.30,1.47)),(1065,(6.25,3.36,1.47)),(1144,(6.25,3.36,1.47))]);t=group(['男生A','男生B'])-Vector((0,0,.09));fo=t
    elif i==14:
        p=way(f,[(1145,(7.88,4.43,1.53)),(1177,(7.88,4.43,1.53)),(1216,(7.89,5.66,1.54))]);t=h('男生C')-Vector((0,0,.18));fo=h('男生C')
    else:
        p=way(f,[(1217,(8.05,5.65,1.50)),(1278,(8.05,5.65,1.50)),(1320,(7.90,6.20,1.53)),(1344,(7.90,6.20,1.53))])
        t=Vector((7.23,6.74,1.25)).lerp(Vector((4.45,3.5,1.12)),scalar(f,[(1217,0),(1278,0),(1320,1),(1344,1)]));fo=t
    return Vector(p),Vector(t),Vector(fo)

# Separate wide master gives editable complete blocking before photographed coverage.
master_data=bpy.data.cameras.new('连续调度_参考');master=bpy.data.objects.new('MASTER_连续调度_非剪辑镜头',master_data);cams.objects.link(master)
master.location=(7.9,1.0,2.85);master.rotation_euler=(Vector((4.5,4.6,1.0))-master.location).to_track_quat('-Z','Y').to_euler();master_data.lens=20;master_data.clip_start=.035
for row in rows:
    data=bpy.data.cameras.new(row['name']);cam=bpy.data.objects.new(row['name'],data);cams.objects.link(cam)
    data.lens=row['lens'];data.sensor_width=36;data.clip_start=.035;data.clip_end=100;data.passepartout_alpha=1
    foc=empty('FOCUS_%02d'%row['id'],focuses);data.dof.use_dof=True;data.dof.focus_object=foc;data.dof.aperture_fstop=row['fstop'];data.dof.aperture_blades=8
    cam['视角']=row['view'];cam['镜头意图']=row['motive'];cam['帧段']=str(row['start'])+'—'+str(row['end'])
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update();p,t,fo=pose(row['id'],f)
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();foc.location=fo;key(cam,f);key(foc,f,('location',))
    linear(cam);linear(foc)
    marker=s.timeline_markers.new('%02d_'%row['id']+row['title'],frame=row['start']);marker.camera=cam
    row['seconds']=(row['end']-row['start']+1)/24

s.camera=bpy.data.objects[rows[0]['name']]
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32;s.eevee.taa_samples=16
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.render.use_file_extension=True;s.render.fps=24
s.view_settings.view_transform='AgX';s.view_settings.exposure=0;s.view_settings.gamma=1
s.sync_mode='AUDIO_SYNC';s.use_audio_scrub=True
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL';area.spaces.active.overlay.show_overlays=False
s['制作状态']='整体重做，待连续粗剪复查，未获用户认可'
s['参考用途']='Seedance空间/运镜/因果/时机参考；所有代理替换完整角色，表情自然肢体由提示词完成'
s['版本来源']='仅复用v13已保存场景与用户家具删改；未继承其相机或人物关键帧'
s['旧批注保留说明']=json.dumps(oldnotes,ensure_ascii=False)
for row in rows:
    text=bpy.data.texts.new('镜头_%02d_生成意图'%row['id']);text.write(row['view']+'\n'+row['motive']+'\n极简代理非正式外观；完整身体、自然肢体和表情以正式资产与提示词生成。')
(P/'新版镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
audiofile=P/'声音/音轨表.json'
if audiofile.exists():
    audio=json.loads(audiofile.read_text(encoding='utf-8'));seq=s.sequence_editor_create()
    for j,r in enumerate(audio):
        q=seq.strips.new_sound(r['name'],r['file'],channel=1+j%12,frame_start=r['start_frame'])
        q.volume=r['volume'];q.mute=False;q.sound.filepath=bpy.path.relpath(r['file'],start=str(P))
        try:q.sound.pack()
        except RuntimeError:pass
    s['临时声音说明']='原9条临时对白+合成低音量节奏效果；粉桃为人声拟声。全部为节奏占位。'
(P/'来源与保留.json').write_text(json.dumps({'source':str(SOURCE),'saved_furniture_instances':[o.name for o in s.objects if o.instance_type=='COLLECTION'],'old_notes':oldnotes,'source_camera_actions_reused':False},ensure_ascii=False,indent=2),encoding='utf-8')
s.frame_set(1);bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT))
print('REBUILD_SAVED',str(OUT))
if '--boards' in sys.argv:
    dst=P/('构图复查_v03' if REV==3 else '构图复查' if REV==2 else '构图初审');dst.mkdir(exist_ok=True)
    s.render.resolution_percentage=50
    for row in rows:
        f=(row['start']+row['end'])//2;s.frame_set(f);s.camera=bpy.data.objects[row['name']]
        s.render.filepath=str(dst/('%02d_%04d.png'%(row['id'],f)));bpy.ops.render.render(write_still=True)
    print('BOARDS_DONE')
