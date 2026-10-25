"""Scene 3-3. Local S02 set + accepted minimal proxies; new performance and coverage."""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
EP=P.parents[2]
MOTHER=EP/'03_场景母版/S02_打斗之后/教室_S02_打斗后_后门关闭母版.blend'
PROXY=P.parents[1]/'3-1/重做_20261015/第03集_3-1_Seedance参考预演_重做_v05.blend'
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
def st(i):return R[i]['start']
def en(i):return R[i]['end']
def mid(i):return (st(i)+en(i))//2
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def way(f,pts,smooth=True):
    if f<=pts[0][0]:return Vector(pts[0][1])
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if f<=b:return Vector(p).lerp(Vector(q),ease((f-a)/(b-a)) if smooth else (f-a)/(b-a))
    return Vector(pts[-1][1])
def val(f,pts):return way(f,[(a,(v,0,0)) for a,v in pts]).x
def yaw(pos,target):return -math.atan2(target[0]-pos[0],target[1]-pos[1])
def key(o,f,paths=('location','rotation_euler')):
    for path in paths:o.keyframe_insert(data_path=path,frame=f)
def linear(o):
    ad=o.animation_data
    if not ad or not ad.action:return
    for layer in ad.action.layers:
        for strip in layer.strips:
            bag=strip.channelbag(ad.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
def col(name):
    c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def empty(name,c,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);c.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.05;return o
def mat(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.78
    return m
bpy.ops.wm.open_mainfile(filepath=str(MOTHER));s=bpy.context.scene;s.frame_set(1)
furniture=[o.name for o in s.objects if o.instance_type=='COLLECTION']
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
for o in list(bpy.data.objects):
    if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load(str(PROXY),link=False) as (src,dst):dst.collections=['11_重做_极简连体代理','12_重做_道具与攻击路径']
for c in dst.collections:s.collection.children.link(c)
actors,props=dst.collections;actors.name='20_3-3_极简角色';props.name='21_3-3_道具与接触'
for o in list(actors.objects)+list(props.objects):
    o.animation_data_clear()
    if o.name.startswith('球茎_') or '衣服牵拉' in o.name or '后门把手_接触' in o.name:bpy.data.objects.remove(o,do_unlink=True)
cameras=col('22_3-3_摄影机');focuscol=col('23_3-3_焦点');fxcol=col('24_3-3_魔法边界与命中');contact=col('25_3-3_接触占位')
def ell(name,par,loc,scale,ma,c=fxcol):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8);o=bpy.context.object;o.name=name
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o);o.parent=par;o.location=loc;o.scale=scale;o.data.materials.clear();o.data.materials.append(ma)
    for p in o.data.polygons:p.use_smooth=True
    return o
def box(name,par,loc,scale,ma,c=contact):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name
    for old in list(o.users_collection):old.objects.unlink(o)
    c.objects.link(o);o.parent=par;o.location=loc;o.scale=scale;o.data.materials.clear();o.data.materials.append(ma);return o
def curve(name,pts,ma,par=None,bevel=.008):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=bevel;data.bevel_resolution=1
    sp=data.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,co in zip(sp.points,pts):p.co=(*co,1)
    o=bpy.data.objects.new(name,data);fxcol.objects.link(o);o.parent=par;o.data.materials.append(ma);return o
def clone_proxy(old,new,color):
    rt=bpy.data.objects[old+'_整体移动'];source=[rt]+[o for o in rt.children_recursive if o.name in actors.objects]
    mapping={}
    for o in source:
        cp=o.copy();cp.animation_data_clear()
        if o.data:cp.data=o.data.copy()
        cp.name=o.name.replace(old,new);actors.objects.link(cp);mapping[o]=cp
    body=mat('3-3身份_'+new,color);face=mat('3-3脸向_'+new,tuple(min(1,v*.4+.5) for v in color))
    for o,cp in mapping.items():
        cp.parent=mapping.get(o.parent)
        if cp.type=='MESH':
            if '目光标' not in cp.name:
                cp.data.materials.clear();cp.data.materials.append(face if '脸向' in cp.name else body)
    mapping[rt]['生成绑定']=new+'正式资产，完整身体和自然四肢';return mapping[rt],body
nuo,nuomat=clone_proxy('桃子','严诺一',(.13,.20,.47))
xue,xuemat=clone_proxy('桃子','欧阳雪',(.32,.68,.86))
zi,zimat=clone_proxy('粉桃','紫珞',(.61,.35,.85));ice,icemat=clone_proxy('粉桃','冰果',(.23,.77,.96))
human=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪']
pets=['粉桃','紫珞','冰果'];roots={n:bpy.data.objects[n+'_整体移动'] for n in human+pets}
heads={n:bpy.data.objects[n+'_头部朝向'] for n in human+pets}
hips={n:bpy.data.objects[n+'_腰部整体倾身'] for n in human}
lower={n:bpy.data.objects[n+'_整体下肢_无关节表演'] for n in human}
for n in human:heads[n].rotation_euler=(0,0,0)
pink=bpy.data.materials['重做_身份_桃子'];grey=mat('3-3中性道具',(.38,.40,.44));gold=mat('3-3铃罩边界',(.68,.46,.12));magic=mat('3-3屏障与反弹边界',(.63,.82,.94));bulbmat=mat('3-3水仙球茎',(.78,.71,.49));dark=mat('3-3黑灵碎片占位',(.05,.035,.065));bruise=mat('3-3轻伤位置标识',(.40,.12,.16))
base={'桃子':(4.45,3.5,0),'水仙花精灵':(3.519071,3.551688,.25),'风铃草精灵':(4.61008,2.581482,.25),'男生A':(6.60,5.30,0),'男生B':(7.15,5.48,0),'男生C':(7.06,6.57,0)}
P0=Vector(base['桃子']);NP=Vector((2.25,5.2,0));hugdir=(NP-P0).normalized();hugside=Vector((hugdir.y,-hugdir.x,0));hugpos=P0+hugdir*.42+hugside*.13
peachpath=[(1,P0),(st(13)-18,P0),(st(13)+18,(5.75,4.55,0)),(en(14),(5.75,4.55,0)),(st(16)+15,P0),(N,P0)]
npath=[(1,(1.42,8.15,0)),(st(16),(1.42,8.15,0)),(st(16)+14,(1.42,6.65,0)),(en(16),NP),(en(29),NP),(en(31),(2.62,4.60,0)),(en(32),(2.62,4.60,0)),(en(33),(2.08,4.9,0)),(en(35),(2.08,4.9,0)),(en(36),(2.25,4.90,0)),(en(37),(2.05,5.0,0)),(en(38),(1.98,5.13,0)),(en(45),(1.98,5.13,0)),(en(46),(2.46,4.72,0)),(en(47),(2.46,4.72,0)),(st(48)+10,(1.98,5.13,0)),(en(49)-2,(1.98,5.13,0)),(en(50),(2.72,4.65,0)),(en(51),(3.33,4.24,0)),(en(52),hugpos),(en(59),hugpos),(en(60),P0+hugdir*.64+hugside*.10),(en(61),hugpos),(en(64),hugpos),(st(65)+18,P0+hugdir*.62),(en(68),P0+hugdir*.62),(en(69),P0+hugdir*.66),(N,P0+hugdir*.66)]
xpath=[(1,(1.42,8.90,0)),(st(16)+7,(1.42,8.90,0)),(en(16),(1.42,6.70,0)),(en(17),(1.72,5.91,0)),(st(23)+20,(1.72,5.91,0)),(en(23)-10,(1.42,7.10,0)),(en(23)+8,(1.42,8.5,0)),(N,(1.42,8.5,0))]
bellC=empty('护花铜铃_C_边界',fxcol);bellAB=empty('护花铜铃_AB_边界',fxcol)
def bell(root,rad,height):
    for z,r in [(0,rad),(.12,rad*.94),(height*.76,rad*.67),(height,rad*.25)]:
        curve(root.name+'_环'+str(z),[(r*math.cos(2*math.pi*k/48),r*math.sin(2*math.pi*k/48),z) for k in range(49)],gold,root,.009)
    for j in range(8):
        a=2*math.pi*(j+.32)/8;curve(root.name+'_肋'+str(j),[(r*math.cos(a),r*math.sin(a),z) for z,r in [(0,rad),(.12,rad*.94),(height*.55,rad*.82),(height*.76,rad*.67),(height,rad*.25)]],gold,root,.007)
    ell(root.name+'_铃钮',root,(0,0,height+.055),(.05,.05,.055),gold)
bell(bellC,.50,1.43);bell(bellAB,.66,1.52)
bellC['用途']='C在后门原地被罩，始终不运输到中央';bellAB['用途']='AB在后门区域原地被罩；线框仅魔法边界，正式铃罩以资产生成'
foot=box('桃子_踩铃低沿接触目标',None,(6.25,4.81,.16),(.22,.12,.07),pink)
foot['生成说明']='桃子留在中部净区边缘，完整右脚踩护花铜铃低沿，不生成独立粉色道具'
phone=box('男C_手机_持握目标',roots['男生C'],(.25,.20,.95),(.075,.018,.145),grey)
for dx in [-.019,.019]:ell('手机_镜头位置',phone,(dx,.011,.044),(.007,.004,.007),dark,contact)
for n,loc,scale in [('肩',(0,.133,1.23),(.05,.009,.032)),('腹',(0,.137,1.00),(.06,.009,.035)),('腿',(0,.115,.35),(.042,.009,.045))]:
    ell('诺一_命中位置_'+n,nuo,loc,scale,bruise,contact)
wound=ell('诺一_脸部轻微伤痕位置',heads['严诺一'],(.073,.127,-.014),(.026,.010,.010),bruise,contact)
for o in contact.objects:
    if '命中位置' in o.name or '轻微伤痕' in o.name:o['生成说明']='轻微擦伤/破衣的发生位置，不生成贴纸、流血特写或额外器物'
# Hug/cup contact is represented only when essential, with connected simple arcs.
armP=empty('桃子_拥抱接触弧_仅接触段',contact,roots['桃子']);armN=empty('诺一_拥抱接触弧_仅接触段',contact,nuo)
for ar,ma in [(armP,pink),(armN,nuomat)]:
    for side in [-1,1]:
        o=curve(ar.name+str(side),[(side*.17,0,1.22),(side*.24,.20,1.14),(side*.15,.38,1.16)],ma,ar,.025)
        for c in list(o.users_collection):c.objects.unlink(o)
        contact.objects.link(o)
        o['生成说明']='接触方位，不照搬机械弧；正式自然手臂包住对方背部'
cupL=ell('诺一_托脸_左接触',None,(0,0,0),(.035,.025,.045),nuomat,contact);cupR=ell('诺一_托脸_右接触',None,(0,0,0),(.035,.025,.045),nuomat,contact)
# Short transformation shield: sparse visible boundary, no opaque face-covering sphere.
shield=empty('诺一_短闪屏障边界',fxcol,nuo,(0,0,.88))
for axis in range(3):
    pts=[]
    for k in range(49):
        a=2*math.pi*k/48
        pts.append((.53*math.cos(a),.53*math.sin(a),0) if axis==0 else (.53*math.cos(a),0,.90*math.sin(a)) if axis==1 else (0,.53*math.cos(a),.90*math.sin(a)))
    curve('屏障环_'+str(axis),pts,magic,shield,.012)
stripe=box('诺一_变身身份识别条',nuo,(0,.142,1.04),(.05,.025,.40),mat('诺一_变身紫色识别',(.72,.22,.80)))
tear=ell('黑灵碎片_随泪落下_位置示意',None,(0,0,0),(.012,.012,.02),dark)

def pose_hip(n,f):
    if n.startswith('男生'):
        start=st(5) if n=='男生C' else st(6);end=en(5) if n=='男生C' else en(6)
        w=ease((f-start)/(end-start));dep=-.49*w if n=='男生C' else -.43*w
        roll=(-7 if n=='男生A' else 7 if n=='男生B' else -10)*w
        x=10+7*w
        if n=='男生C' and st(12)<=f<=en(12):x=val(f,[(st(12),15),(st(12)+10,-12),(st(12)+19,19),(st(12)+28,-10),(en(12),17)])
        return x,roll,dep
    if n=='严诺一':
        pts=[(1,(0,0,0)),(st(16),(-10,0,0)),(en(17),(0,0,0)),(en(29),(0,0,0)),(en(31),(13,-21,-.08)),(en(33),(10,16,-.06)),(en(35),(2,0,0)),(st(36)+5,(16,-13,-.06)),(en(36),(8,0,-.03)),(st(37)+5,(25,8,-.18)),(en(38),(20,-15,-.23)),(st(39)+10,(10,-7,-.10)),(en(39),(0,0,0)),(en(45),(0,0,0)),(en(46),(15,18,-.10)),(en(47),(3,0,0)),(en(48),(-9,0,-.02)),(en(49),(-15,0,-.04)),(en(52),(-3,0,-.08)),(en(59),(-3,0,-.08)),(en(60),(0,0,0)),(en(61),(-3,0,-.08)),(en(64),(-3,0,-.08)),(en(65),(0,0,0)),(N,(0,0,0))]
        v=way(f,pts);return v.x,v.y,v.z
    if n=='桃子':
        return val(f,[(1,0),(st(13),-6),(en(14),-6),(st(16),0),(st(44),7),(en(44),10),(st(53),0),(en(56),-2),(en(59),-2),(en(60),0),(en(61),-4),(en(64),-4),(en(65),0),(N,0)]),0,0
    return 0,0,0

for f in range(1,N+1):
    pp=way(f,peachpath);npos=way(f,npath,False);xpos=way(f,xpath,False)
    for n in human:
        rt=roots[n];hp=hips[n];hd=heads[n]
        if n=='桃子':rt.location=pp;to=Vector((6.9,5.8,1)) if f<st(15) else way(f,[(st(15),(6.9,5.8,1)),(en(16),npos),(en(69),npos),(st(70),(6.9,5.8,1)),(N,(6.9,5.8,1))])
        elif n=='严诺一':rt.location=npos;to=pp
        elif n=='欧阳雪':
            rt.location=xpos;to=pp if f<st(23)+20 else Vector((1.42,8.9,0))
        elif n=='男生A':rt.location=way(f,[(1,base[n]),(st(6),base[n]),(en(6),(6.60,5.04,0)),(N,(6.60,5.04,0))]);to=pp
        elif n=='男生B':rt.location=way(f,[(1,base[n]),(st(6),base[n]),(en(6),(7.10,5.34,0)),(N,(7.10,5.34,0))]);to=pp
        elif n=='男生C':rt.location=way(f,[(1,base[n]),(st(5),base[n]),(en(5),(7.06,6.35,0)),(N,(7.06,6.35,0))]);to=pp
        else:
            off=pp-P0;rt.location=Vector(base[n])+off;rt.location.z=.25+.04*math.sin(2*math.pi*(f-1)/96+(0 if n.startswith('水') else math.pi));to=Vector((6.9,5.8,1)) if f<st(27) else npos
        rt.rotation_euler=(0,0,yaw(rt.location,to))
        if n in ['水仙花精灵','风铃草精灵']:
            if n=='风铃草精灵':look=pp if f<=en(4) else to
            else:look=pp if st(27)<=f<=en(28) else to
            hd.rotation_euler.z=yaw(rt.location,look)-rt.rotation_euler.z
        else:hd.rotation_euler=(0,0,0)
        x,y,dep=pose_hip(n,f);fac=1.7/1.6 if n.startswith('男生') else 1.55/1.6 if '精灵' in n else 1
        hp.location=(0,0,.78*fac+dep);hp.rotation_euler=(math.radians(x),math.radians(y),0);lower[n].scale.z=fac*(hp.location.z/(.78*fac))
        if n=='桃子' and st(44)<=f<st(49):hd.rotation_euler.x=-.20
        key(rt,f);key(hp,f);key(hd,f,('rotation_euler',));key(lower[n],f,('scale',))
    xue.scale=(1,1,1) if f<=en(23)+8 else (0,0,0);key(xue,f,('scale',))
    s.frame_set(f);bpy.context.view_layer.update()
    # Persistently anchored rear-door cages; brief impact vibration never transports people.
    for obj,start,end,xy in [(bellC,st(5),en(5),(7.06,6.35)),(bellAB,st(6),en(6),(6.88,5.18))]:
        z=1.8*(1-ease((f-start)/(end-start))) if f>=start else 1.8
        obj.location=(xy[0],xy[1],z);visible=f>=start
        obj.scale=(1,1,1) if visible else (0,0,0)
        if st(9)<=f<=en(12) or st(15)<=f<=en(15):obj.location.x+=.012*math.sin(2*math.pi*f/3)
        key(obj,f);key(obj,f,('scale',))
    foot.scale=(.22,.12,.07) if st(13)+18<=f<=en(14) else (0,0,0);key(foot,f,('scale',))
    phone.scale=(.075,.018,.145) if f>=st(74)+5 else (0,0,0);key(phone,f,('scale',))
    for o in list(contact.objects):
        if '命中位置' in o.name or '轻微伤痕' in o.name:
            threshold=st(36)+5 if '肩' in o.name or '轻微' in o.name else st(37)+5 if '腹' in o.name else st(38)+5
            original={'肩':(.05,.009,.032),'腹':(.06,.009,.035),'腿':(.042,.009,.045)}
            size=(.026,.010,.010) if '轻微伤痕' in o.name else next(v for k,v in original.items() if k in o.name)
            o.scale=size if f>=threshold else (0,0,0);key(o,f,('scale',))
    hug=(st(53)<=f<=en(59)) or (st(61)+5<=f<=en(64))
    armN.scale=(1,1,1) if hug else (0,0,0);armP.scale=(1,1,1) if hug and f>=st(56) else (0,0,0);key(armN,f,('scale',));key(armP,f,('scale',))
    cupping=st(65)+14<=f<=en(68)
    ph=heads['桃子'].matrix_world
    for o,side in [(cupL,-1),(cupR,1)]:
        o.location=ph@Vector((side*.118,.035,-.045));o.scale=(.035,.025,.045) if cupping else (0,0,0);key(o,f,('location','scale'))
    shield.scale=(1,1,1) if en(39)-8<=f<=en(40) else (0,0,0);key(shield,f,('scale',))
    stripe.scale=(.05,.025,.40) if f>=en(39)-8 else (0,0,0);key(stripe,f,('scale',))
    mic=bpy.data.objects['魔法麦克风_右手动作占位'];mic.location=(.27,.29,1.08)
    lowered=ease((f-st(56))/(en(60)-st(56)))
    mic.rotation_euler.x=-math.pi/2-.85*lowered;mic.location.z=1.08-.14*lowered;key(mic,f)
    for n in pets:
        rt=roots[n]
        if n=='粉桃':
            pos=way(f,[(1,(1.42,8.0,1.40)),(st(16),(1.42,8.0,1.40)),(en(16)-4,(2.25,5.55,1.48)),(en(17),(3.25,4.70,1.50)),(en(52),(3.25,4.70,1.50)),(st(65)+16,tuple(pp+Vector((-.15,.04,1.64)))),(N,tuple(pp+Vector((-.15,.04,1.64))))],False)
        elif n=='冰果':pos=xpos+Vector((-.23,.05,1.47))
        else:
            pos=npos+Vector((-.20,.05,1.48))
            if st(47)<=f<=en(47):pos=way(f,[(st(47),tuple(npos+Vector((-.2,.05,1.48)))),(st(47)+7,(2.9,4.3,1.60)),(en(47),tuple(npos+Vector((-.2,.05,1.48))))],False)
            if f>=st(65):pos=npos+Vector((.12,-.02,1.64))
        pos.z+=.018*math.sin(2*math.pi*f/48)
        rt.location=pos;target=pp if n!='冰果' else xpos+Vector((0,-1,1))
        rt.rotation_euler=(0,0,yaw(pos,target));rt.scale=(0,0,0) if n=='冰果' and f>en(23)+8 else (1,1,1);key(rt,f);key(rt,f,('scale',))
    tear.location=way(f,[(1,tuple(P0+Vector((0,0,1.45)))),(st(58),tuple(P0+Vector((-.02,.08,1.43)))),(en(58),tuple(P0+Vector((-.02,.08,.02)))),(N,tuple(P0+Vector((-.02,.08,.02))))],False)
    tear.scale=(.012,.012,.02) if st(58)<=f<=en(58) else (0,0,0);key(tear,f,('location','scale'))
for o in list(actors.objects)+list(props.objects)+list(fxcol.objects)+list(contact.objects):linear(o)
# A short identity change rather than a prolonged transformation performance.
node=next(x for x in nuomat.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
for f,c in [(1,(.13,.20,.47,1)),(en(39)-9,(.13,.20,.47,1)),(en(39)-6,(.85,.80,1,1)),(en(39)-1,(.20,.09,.35,1)),(N,(.20,.09,.35,1))]:
    node.inputs['Base Color'].default_value=c;node.inputs['Base Color'].keyframe_insert(data_path='default_value',frame=f)

def h(n):return heads[n].matrix_world.translation.copy()
def fw(n):
    v=roots[n].matrix_world.to_quaternion()@Vector((0,1,0));v.z=0;return v.normalized()
def close(n,dist=1.6,side=.35,z=.02,lens=65,lookdown=.03):
    front=heads[n].matrix_world.to_quaternion()@Vector((0,1,0));front.z=0;front.normalize();right=Vector((front.y,-front.x,0));p=h(n)+front*dist+right*side+Vector((0,0,z));t=h(n)-Vector((0,0,lookdown));return p,t,h(n),lens,4
def group(ns):return sum((h(n) for n in ns),Vector())/len(ns)
def between(a,b,dist=2.2,side=.55,lens=42,blend=.45):
    front=fw(a);right=Vector((front.y,-front.x,0));p=h(a)+front*dist+right*side+Vector((0,0,.03));t=h(a).lerp(h(b),blend)-Vector((0,0,.05));return p,t,h(a),lens,5.6
def camera_pose(row,f):
    k=row['setup'];i=row['id'];u=ease((f-row['start'])/max(1,row['end']-row['start']))
    if k=='rear_relation':return Vector((8.05,5.65,1.50)),Vector((7.23,6.74,1.30)),h('男生C'),24,8
    if k=='P_wind':return between('桃子','风铃草精灵',2.1,.65,45,.38)
    if k=='wind_close':return close('风铃草精灵',1.65,.25,0,65)
    if k=='P_boys_close':return close('桃子',1.65,.3,-.03,65)
    if k=='C_capture':return Vector((7.95,5.25,.90)),h('男生C')+Vector((0,0,.23)),h('男生C'),32,8
    if k=='AB_capture':return Vector((6.0,3.7,1.45)),group(['男生A','男生B'])-Vector((0,0,.15)),group(['男生A','男生B']),32,8
    if k=='bell_low':return Vector((6.15,3.9,.25)),Vector((6.88,5.18,.30)),Vector((6.88,5.18,.30)),40,8
    if k=='bells_pressure':return Vector((7.91,4.95,1.04)),Vector((6.94,5.8,.95)),Vector((6.94,5.8,.95)),32,8
    if k=='C_close':return Vector((6.45,5.08,1.1)),h('男生C')-Vector((0,0,.03)),h('男生C'),60,5.6
    if k=='AB_close':return Vector((6.20,3.44,1.15)),group(['男生A','男生B'])-Vector((0,0,.04)),group(['男生A','男生B']),55,5.6
    if k=='P_step':
        p=Vector((7.45,4.20,1.10+u*.35));t=Vector((6.25,4.81,.35)).lerp(h('桃子'),min(1,u*2));return p,t,h('桃子'),40,5.6
    if k=='P_boys_relation':return Vector((6.12,6.72,1.55)),h('桃子').lerp(group(['男生A','男生B']),.15),h('桃子'),45,5.6
    if k=='P_turn':return close('桃子',1.9,.45,0,50)
    if k=='front_entry':return Vector((3.64,4.57,1.55)),group(['严诺一','欧阳雪'])-Vector((0,0,.28)),group(['严诺一','欧阳雪']),30,8
    if k=='N_pov':return h('严诺一')+fw('严诺一')*.21+Vector((0,0,.03)),h('桃子').lerp(group(['男生A','男生B','男生C']),u*.35),h('桃子'),28,8
    if k=='N_P_relation':return Vector((5.02,2.94,1.56)),h('严诺一')-Vector((0,0,.11)),h('严诺一'),45,5.6
    if k=='NX_real':
        front=fw('严诺一');right=Vector((front.y,-front.x,0));p=h('严诺一')+front*2.05-right*.9
        return p,group(['严诺一','欧阳雪'])-Vector((0,0,.08)),h('严诺一') if i==19 else h('欧阳雪'),45,5.6
    if k=='P_perception':return close('桃子',1.6,.25,0,75,0)
    if k=='N_false':return h('桃子')+fw('桃子')*.21+Vector((0,0,.02)),h('严诺一'),h('严诺一'),100,4
    if k=='X_false':return h('桃子')+fw('桃子')*.21+Vector((0,0,.02)),h('欧阳雪')-Vector((0,0,.05)),h('欧阳雪'),85,5.6
    if k=='P_N_close':return close('桃子',1.65,.25,0,70)
    if k=='P_water':
        p,t,fo,l,ap=between('桃子','水仙花精灵',2.15,.65,45,.40)
        return p,t,h('桃子').lerp(h('水仙花精灵'),ease((u-.55)/.30)),l,3.2
    if k in ['water_close','water_release']:return close('水仙花精灵',1.65,.45,0,60 if k=='water_close' else 45,.05 if k=='water_close' else .24)
    if k=='N_dodge':return Vector((3.10,6.15,1.55)),h('严诺一')-Vector((0,0,.30)),h('严诺一'),32,8
    if k=='N_near':return close('严诺一',.95,.30,0,35,.05)
    if k=='N_Z_relation':return between('严诺一','紫珞',1.75,-.55,42,.25)
    if k in ['N_close','N_transform','N_decision']:
        p,t,fo,l,ap=close('严诺一',1.7-.12*u,.40,-.02,65 if k!='N_transform' else 42,.03 if k!='N_transform' else .27)
        return p,t,fo,l,ap
    if k in ['hit_shoulder','hit_abdomen','hit_leg']:
        off={'hit_shoulder':Vector((0,.04,1.25)),'hit_abdomen':Vector((0,.03,1.0)),'hit_leg':Vector((0,.02,.35))}[k]
        target=roots['严诺一'].matrix_world@off;p=target+fw('严诺一')*1.15+Vector((.15,.35,.04));return p,target,target,50,5.6
    if k=='shield_repel':return Vector((3.65,5.65,1.5)),h('严诺一')-Vector((0,0,.25)),h('严诺一'),35,8
    if k=='N_discovery':return close('桃子',1.7,.40,.02,85,0)
    if k=='Z_intercept':return Vector((3.9,5.6,1.65)),h('紫珞'),h('紫珞'),60,5.6
    if k=='charge_wide':return Vector((4.1,5.9,1.6)),h('严诺一').lerp(h('桃子'),.3)-Vector((0,0,.3)),h('严诺一'),28,8
    if k=='charge_shoulder':return close('严诺一',1.15,.50,0,45,.12)
    if k=='charge_ear':return close('严诺一',.95,.45,.01,50,.01)
    if k=='P_charge_fear':return close('桃子',1.35,.35,0,75,0)
    if k in ['hug_contact','hug_renew','cup_relation']:
        centre=group(['桃子','严诺一']);side=Vector((hugdir.y,-hugdir.x,0));p=centre+side*2.3+Vector((0,0,.03));t=centre-Vector((0,0,.18))
        return p,t,centre,50 if k!='hug_contact' else 40,5.6
    if k in ['P_hug','P_tear','P_guilt']:
        return close('桃子',1.6,.95,.04,70 if k!='P_tear' else 100,0)
    if k in ['N_hug','N_soft']:
        return close('严诺一',1.7,-.95,.04,65,0)
    if k=='tear_floor':return Vector((4.82,3.15,.22)),Vector((4.43,3.58,.03)),Vector((4.43,3.58,.03)),65,5.6
    if k=='P_room_scan':return h('桃子')+fw('桃子')*.21+Vector((0,0,.04)),h('男生A').lerp(h('男生C'),u*.75)-Vector((0,0,.12)),h('男生A'),28,8
    if k=='A_end':return close('男生A',1.5,-.25,0,65,0)
    if k=='B_end':return close('男生B',1.5,.35,0,65,0)
    if k=='C_phone':
        p=h('男生C')+fw('男生C')*1.45+Vector((-.15,-.15,.06));return p,h('男生C').lerp(phone.matrix_world.translation,.30),h('男生C').lerp(phone.matrix_world.translation,ease(u)),60,4
    if k=='ending_relation':
        centre=group(['桃子','严诺一']);return centre+Vector((1.6,1.8,.07)),centre-Vector((0,0,.04)),centre,60,5.6
    raise RuntimeError(k)

for row in rows:
    data=bpy.data.cameras.new(row['camera']);cam=bpy.data.objects.new(row['camera'],data);cameras.objects.link(cam)
    data.sensor_width=36;data.clip_start=.035;data.clip_end=100;data.passepartout_alpha=1
    focus=empty('FOCUS_%02d'%row['id'],focuscol);data.dof.use_dof=True;data.dof.focus_object=focus;data.dof.aperture_blades=8
    cam['视角']=row['view'];cam['运镜动机']=row['motive'];cam['主观误听']=row['subjective']
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update();p,t,fo,lens,ap=camera_pose(row,f)
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
        if row['subjective']:cam.rotation_euler.rotate_axis('Z',math.radians(-2.4))
        data.lens=lens;data.dof.aperture_fstop=ap;focus.location=fo;key(cam,f);key(focus,f,('location',))
    linear(cam);linear(focus);m=s.timeline_markers.new('%02d_'%row['id']+row['title'],frame=row['start']);m.camera=cam
    row['lens']=data.lens;row['fstop']=data.dof.aperture_fstop

# Projectiles use the actual animated targets. Hits are intentional only on Nuo.
events=[]
for f in range(st(30)+3,en(33)-2,4):events.append((f,'miss',None))
for i,part in [(36,'肩'),(37,'腹'),(38,'腿')]:events.append((st(i),'hit',part))
for f in range(en(39)-3,en(40)-2,4):events.append((f,'reflect',None))
for f in range(st(46),en(47)-3,3):events.append((f,'intercept' if st(47)+2<=f<=st(47)+5 else 'miss',None))
events.extend([(st(50)-3,'graze','肩'),(st(51)-3,'graze','耳')])
ballrows=[]
for j,(start,kind,part) in enumerate(events,1):
    end=start+5;s.frame_set(start);bpy.context.view_layer.update();origin=roots['水仙花精灵'].matrix_world@Vector((.05,.32,1.18))
    s.frame_set(end);bpy.context.view_layer.update();nr=roots['严诺一'];head=h('严诺一')
    if kind=='hit':target=nr.matrix_world@Vector((.13,.10,1.23) if part=='肩' else (0,.10,.92) if part=='腹' else (.07,.05,.34))
    elif kind=='graze':target=head+Vector((.20,.015,-.22 if part=='肩' else .03))
    elif kind=='intercept':target=h('紫珞')
    elif kind=='reflect':
        aim=nr.matrix_world.translation+Vector((0,0,1.1));target=aim+(origin-aim).normalized()*.60
    else:
        target=head+Vector(((-1 if j%2 else 1)*.42,0,.12 if j%3==0 else -.05))
    b=ell('球茎_%02d_%s'%(j,kind),None,origin,(.072,.072,.072),bulbmat)
    endpoint=target+(target-origin).normalized()*.75
    if kind in ['reflect','intercept']:endpoint=target+Vector((.35,-.85,.45))
    for f,loc,sc in [(1,origin,0),(start-1,origin,0),(start,origin,1),(end,target,1),(end+3,endpoint,1),(end+4,endpoint,0),(N,endpoint,0)]:
        b.location=loc;b.scale=(.072*sc,)*3;key(b,f,('location','scale'))
    linear(b);b['动作意图']=kind;b['允许命中角色']='严诺一' if kind in ['hit','graze'] else '紫珞' if kind=='intercept' else '无'
    ballrows.append(dict(name=b.name,start=start,arrival=end,end=end+4,kind=kind,part=part,origin=list(origin),target=list(target)))
(P/'球茎事件.json').write_text(json.dumps(ballrows,ensure_ascii=False,indent=2),encoding='utf-8')

seq=s.sequence_editor_create()
for c in json.loads((P/'对白时间表.json').read_text(encoding='utf-8')):
    q=seq.strips.new_sound('%02d_'%c['id']+c['speaker'],str(P/'声音'/c['file']),channel=1+c['id']%6,frame_start=c['start_frame']);q.volume=c['volume'];q.sound.pack();q.sound.filepath='//声音/'+c['file']
s.frame_start=1;s.frame_end=N;s.render.fps=24;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=24;s.eevee.taa_samples=16;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.sync_mode='AUDIO_SYNC';s.use_audio_scrub=True
s['制作状态']='3-3完整首轮，自主审查中；尚非最终交付';s['空间约束']='男生始终后门，后门关闭；桃子精灵中部；严诺一欧阳雪从前门入';s['生成用途']='极简代理锁空间、朝向、因果、速度和摄影；自然肢体表情及正式外观由提示词/正式资产替换'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='RENDERED';area.spaces.active.overlay.show_overlays=False;area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=8
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(P/'资产与来源.json').write_text(json.dumps(dict(mother=str(MOTHER),proxies=str(PROXY),furniture=furniture,old_3_3_camera_or_actions_used=False,formal_assets_missing=True),ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v01.blend'),relative_remap=False)
print('BUILT_3_3',N,'frames',len(rows),'shots',len(events),'projectiles')
if '--boards' in sys.argv:
    s.render.resolution_percentage=50;dst=P/'首轮构图';dst.mkdir(exist_ok=True)
    for r in rows:
        f=(r['start']+r['end'])//2;s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(r['id'],f)));bpy.ops.render.render(write_still=True)
