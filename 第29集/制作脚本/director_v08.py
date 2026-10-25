"""Edit saved v07 locally; do not rebuild assets or rewrite dialogue timing."""
import bpy, json, math, hashlib, shutil
from pathlib import Path
from mathutils import Vector, Quaternion
EP=Path(__file__).resolve().parents[1]; OUT=EP/'04_新版预演'
SRC=OUT/'第29集_电影白模预演_v07.blend'; DEST=OUT/'第29集_电影白模预演_v08.blend'
assert not DEST.exists(), 'Version already exists; preserve edits.'
old=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'))
(OUT/'镜头表_v07_保留.json').write_text(json.dumps(old,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.open_mainfile(filepath=str(SRC)); s=bpy.data.scenes['第29集_连续预演']; bpy.context.window.scene=s
R={r['id']:r for r in old}; N=s.frame_end; actors=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'))
girls=['桃子','欧阳雪','严诺一']; guards=['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']
def fr(i,p=0): return R[i]['start']+round((R[i]['frames']-1)*p)
def ob(n): return bpy.data.objects[n]
def key(o,p,v,f): setattr(o,p,v);o.keyframe_insert(p,frame=f)
def clear(o): o.animation_data_clear()
def smooth(t): return t*t*(3-2*t)
def sample(points,f):
    points=sorted(points)
    if f<=points[0][0]: return Vector(points[0][1])
    for (a,x),(b,y) in zip(points,points[1:]):
        if a<=f<=b: return Vector(x).lerp(Vector(y),smooth((f-a)/(b-a)))
    return Vector(points[-1][1])
def scalar(points,f): return sample([(a,(b,0,0)) for a,b in points],f).x
def root(n): return ob(n+'_整体移动')
def head(n): return ob(n+'_头部朝向').matrix_world.translation.copy()
def lookyaw(a,b):
    d=Vector(b)-Vector(a);return math.atan2(d.x,-d.y)
def putloc(o,points):
    clear(o)
    for f,v in points:key(o,'location',v,f)
def ispan(f,i): return fr(i)<=f<=fr(i,1)
def ramp(f,a,b): return smooth(max(0,min(1,(f-a)/max(1,b-a))))

# Save user's ordinary notes. Camera markers are reconstructed separately below.
notes=[dict(name=m.name,frame=m.frame) for m in s.timeline_markers if not m.camera]
source_hash=hashlib.sha256(SRC.read_bytes()).hexdigest()
stage={'桃子':(1.7,-1,0),'欧阳雪':(-2.2,-.1,0),'严诺一':(-.6,-.1,0)}
paths={
'桃子':[(1,(0,-1,0)),(fr(5),(0,-1,0)),(fr(6,.65),(.65,-2.15,0)),(fr(8),(.65,-2.15,0)),(fr(10,.45),(.25,-1.65,0)),(fr(12),(.25,-1.65,0)),(fr(13,.5),(1.4,-2.15,0)),(fr(14,.65),(.8,-1.5,0)),(fr(19),(.3,-.8,0)),(fr(25,1),(.3,-.8,0)),(fr(27),stage['桃子'])],
'欧阳雪':[(1,(-2.1,-.1,0)),(fr(5)+3,(-2.1,-.1,0)),(fr(6,1),(-3.2,-1.05,0)),(fr(8,.3),(-3.2,-1.05,0)),(fr(10),(-1.75,-.6,0)),(fr(12),(-1.75,-.6,0)),(fr(13,.75),(-2.6,-1.25,0)),(fr(14,.3),(-1.1,-.6,0)),(fr(19),(-.9,-.15,0)),(fr(25,1),(-.9,-.15,0)),(fr(27),stage['欧阳雪'])],
'严诺一':[(1,(2.1,-.1,0)),(fr(5)+6,(2.1,-.1,0)),(fr(6,1),(3.15,-1.45,0)),(fr(8),(3.15,-1.45,0)),(fr(10,.6),(2.2,-.5,0)),(fr(12),(2.2,-.5,0)),(fr(13,1),(3.25,-.1,0)),(fr(15),(2.2,-.2,0)),(fr(18),(1.45,.2,0)),(fr(20),(1.45,.2,0)),(fr(25,1),(1.45,.2,0)),(fr(27),stage['严诺一'])]}

# Introduce pelvis-centered connected poses and two-segment legs on the three leads.
for who in girls:
    body=ob(who+'_重心');clear(body);clear(root(who));clear(ob(who+'_头部朝向'))
    for child in list(body.children):child.location.z-=.512
    body.location=(0,0,.512)
    for side in [-1,1]:
        hip=ob(who+'_髋'+str(side));clear(hip);hip.rotation_mode='QUATERNION'
        leg=ob(who+'_腿'+str(side));leg.location.z=-.12;leg.scale.z=.24/.448
        knee=bpy.data.objects.new(who+'_预演膝'+str(side),None);hip.users_collection[0].objects.link(knee);knee.parent=hip;knee.location=(0,0,-.24);knee.rotation_mode='QUATERNION'
        bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=.055,radius2=.073,depth=.24)
        shank=bpy.context.object;shank.name=who+'_预演小腿'+str(side);shank.parent=knee;shank.location=(0,0,-.12);shank.data.materials.append(leg.data.materials[0])
        foot=ob(who+'_脚'+str(side));foot.parent=knee;foot.location=(0,-.056,-.24);foot.rotation_mode='QUATERNION'
        for suffix in ['_肩','_肘']:clear(ob(who+suffix+str(side)))

motionstats={}; foot_errors=[]
for wi,who in enumerate(girls):
    rr=root(who);bb=ob(who+'_重心');hh=ob(who+'_头部朝向');phase=[0,.7,-.7][wi]
    lastpos=None; travelled=0
    for f in sorted(set(list(range(1,N+1,3))+[N]+[fr(i) for i in R]+[fr(i,1) for i in R])):
        pos=sample(paths[who],f);yaw=math.pi if f<fr(27) else 0
        lean=Vector((0,0,0));hipz=.512;hyaw=0;hpitch=0
        sh={-1:Vector((-.12,-.13,0)),1:Vector((-.12,.13,0))};el={-1:-.25,1:-.25}
        # Three different hits and recoveries; no synchronized plank fall.
        hit=fr(5)+wi*3;land=fr(6,.65)+wi*3
        recovery=[fr(10,.15),fr(8,.55),fr(8,.25)][wi]
        endrecover=[fr(10,.65),fr(10,.12),fr(9,.1)][wi]
        fall=ramp(f,hit,land)*(1-ramp(f,recovery,endrecover))
        lean=Vector((-1.19*fall,[.25,-.32,.38][wi]*fall,[.20,-.22,.14][wi]*fall));hipz-=.23*fall
        if fr(7)<=f<recovery:sh[-1]=Vector((-.8,-.4,0));sh[1]=Vector((-.4,.25,0));el[-1]=-.85;hyaw=[-.45,.35,-.6][wi]
        if ispan(f,8) and who=='严诺一':sh[1]=Vector((-.7,.1,0));el[1]=-1.9;hyaw=-.5
        # Threat interrupts the explanation; dodge directions are deliberately different.
        evade=ramp(f,fr(12),fr(13,.45))*(1-ramp(f,fr(13,.55),fr(14,.3)))
        lean+=Vector((.14*evade,[-.38,.32,-.25][wi]*evade,0));hipz-=.15*evade
        if evade>.1:sh[-1]=Vector((-1.0,-.3,0));el[-1]=-1.2
        if fr(10)<=f<fr(12):hyaw=[-.6,.15,.65][wi]
        if fr(14)<=f<fr(16):hyaw=[-.65,.55,-.55][wi]
        if who=='桃子':
            hyaw+=math.pi*ramp(f,fr(16)-9,fr(16,.35))*(1-ramp(f,fr(16,.8),fr(17)+6))
        if fr(18)<=f<fr(21):hyaw=[-.30,.65,-.6][wi]
        if fr(21)<=f<fr(25):
            call=[23,21,22][wi];a=ramp(f,fr(call),fr(call,.35))*(1-ramp(f,fr(24,.7),fr(25)))
            sh[1]=Vector((-.2-1.1*a,.2,0));el[1]=-.25-.5*a
        if f>=fr(27):
            pos=Vector(stage[who]);pos.x+=.03*math.sin(wi)
            if f<fr(31):
                lean=Vector((-.05,0,(-.12 if wi==0 else .12)));hyaw=[-.55,.5,.65][wi]
                if who=='欧阳雪' and f>=fr(30):sh[1]=Vector((-.8,.25,0));el[1]=-1.1
            else:
                beat=(f-fr(31))/12;cycle=beat%16;section=int(beat//16)%3
                # Travel on four distinct phrases: open, diagonal, close, release.
                phrase=[(0,(0,0,0)),(4,(.38,0,0)),(8,(.18,-.38,0)),(12,(-.28,-.14,0)),(16,(0,0,0))]
                d=sample(phrase,cycle);d.x*=1 if wi!=1 else -1;d.y*=.65 if wi==0 else 1
                pos+=d; yaw=.18*math.sin(beat*math.pi/8+phase)
                lean=Vector((-.025,.06*math.sin(beat*math.pi/4+phase),.075*math.sin(beat*math.pi/8)))
                hipz=.493+.019*math.cos(beat*math.pi)
                # Phrase-dependent arm silhouettes, not identical pendulums.
                amount=math.sin(cycle*math.pi/8)
                sh[-1]=Vector((-.5-.35*amount,-.55-.45*math.sin(cycle*math.pi/8+phase),-.2*amount));el[-1]=-.55-.35*max(0,amount)
                sh[1]=Vector((-.5+.25*amount,.45+.25*amount,.15*amount));el[1]=-.6
                hyaw=-.12*math.sin(beat*math.pi/8+phase)
                if who=='桃子':sh[1]=Vector((-.4,.08,0));el[1]=-2.3
                command={'桃子':(32,'AI精灵'),'欧阳雪':(35,'信号精灵'),'严诺一':(39,'热搜精灵')}[who]
                ci,partner=command
                if fr(ci)-9<=f<=fr(ci,1)+9:
                    weight=ramp(f,fr(ci)-9,fr(ci)+9)*(1-ramp(f,fr(ci,1),fr(ci,1)+9))
                    desired={'桃子':-.85,'欧阳雪':.65,'严诺一':.75}[who]
                    hyaw=desired*weight;lean.z+=desired*.15*weight;sh[-1]=Vector((-.85,-.35,0));el[-1]=-.75
                if ispan(f,37) and who=='欧阳雪':hyaw=.6;hpitch=-.04
                # Defender impact pulls attention away from performance; choice returns it.
                watch=ramp(f,fr(66),fr(67,1))*(1-ramp(f,fr(68,.5),fr(69,.4)))
                watch2=ramp(f,fr(74),fr(75,.3))*(1-ramp(f,fr(75,1),fr(76,.3)))
                hyaw+=2.1*max(watch,watch2);yaw+=.22*max(watch,watch2)
                if who=='桃子' and fr(67)<=f<=fr(73,1):
                    w=ramp(f,fr(67),fr(68,.3))*(1-ramp(f,fr(72,1),fr(73,.4)))
                    pos.y+=.30*w;sh[-1]=Vector((-.9,-.6,0));el[-1]=-.75;hipz-=.035*w
                if f>=fr(76) and who=='桃子':
                    hyaw=.08;hpitch=-.08;lean.y=.025;sh[-1]=Vector((-.7,-.4,0));el[-1]=-.7
        if f<fr(27):
            # Small support changes accompany the actual ground movement.
            before=sample(paths[who],max(1,f-3));after=sample(paths[who],min(N,f+3));speed=(after-before).length/6
        else:speed=.015 if f>=fr(31) else 0
        if lastpos is not None:travelled+=(pos-lastpos).length
        lastpos=pos.copy()
        key(rr,'location',pos,f);key(rr,'rotation_euler',(0,0,yaw),f)
        key(bb,'location',(0,0,hipz),f);key(bb,'rotation_euler',lean,f);key(hh,'rotation_euler',(hpitch,0,hyaw),f)
        for side in [-1,1]:
            key(ob(who+'_肩'+str(side)),'rotation_euler',sh[side],f);key(ob(who+'_肘'+str(side)),'rotation_euler',(el[side],0,0),f)
        s.frame_set(f);bpy.context.view_layer.update()
        for side in [-1,1]:
            hip=ob(who+'_髋'+str(side));knee=ob(who+'_预演膝'+str(side));foot=ob(who+'_脚'+str(side))
            hp=bb.matrix_world@Vector((side*.104,0,0));front=rr.matrix_world.to_quaternion()@Vector((0,-1,0))
            stride=min(.16,speed*5)*math.sin(f*math.pi/12+side*math.pi/2)
            ankle=rr.matrix_world@Vector((side*.13,-.025-stride,.064));ankle.z=.064+max(0,stride)*.12*(1-fall)
            if fall>.1:ankle+=front*(-.17*fall)
            delta=ankle-hp;dist=delta.length;length=.24
            if dist>.479:ankle=hp+delta.normalized()*.479;delta=ankle-hp;dist=.479
            axis=delta.normalized();bend=front-axis*front.dot(axis)
            if bend.length<.01:bend=Vector((0,-1,0))
            kp=(hp+ankle)*.5+bend.normalized()*math.sqrt(max(0,length*length-(dist*.5)**2))
            qh=(kp-hp).to_track_quat('-Z','Y');qk=(ankle-kp).to_track_quat('-Z','Y')
            key(hip,'rotation_quaternion',bb.matrix_world.to_quaternion().inverted()@qh,f)
            key(knee,'rotation_quaternion',qh.inverted()@qk,f)
            key(foot,'rotation_quaternion',qk.inverted()@rr.matrix_world.to_quaternion(),f)
            if f in [fr(8),fr(10),fr(31),fr(68),fr(76)]:foot_errors.append([who,f,side,round(ankle.z-.064,5)])
    motionstats[who]={'sampled_root_path_m':round(travelled,3),'key_step':3}

print('GIRLS_DONE',flush=True)
# Defenders fly into staggered casting positions and redistribute under pressure.
for gi,who in enumerate(guards):
    rr=root(who);bb=ob(who+'_重心');hh=ob(who+'_头部朝向');p=Vector(actors[who]['pos']);cast=p+Vector(([.35,.0,-.15,.18,.0,-.35][gi],[.1,.4,.8,.5,.2,-.1][gi],0))
    p1=cast+Vector(([.25,-.2,-.35,.35,.25,-.25][gi],-.28-.07*(gi%3),0));p2=p1+Vector(([-.15,.38,-.2,.15,-.3,.2][gi],-.35-.09*(gi%2),0))
    clear(rr);clear(bb)
    for f in sorted(set(list(range(1,N+1,6))+[N,fr(5),fr(6,1),fr(10),fr(21),fr(24),fr(67),fr(74)])):
        pos=sample([(1,p),(fr(5),p),(fr(6,1),p+Vector((.12*(gi-2),-.5,0))),(fr(10),p),(fr(21),p),(fr(24),cast),(fr(67)-1,cast),(fr(67)+12+gi*2,p1),(fr(73),p1),(fr(74)+12+gi*2,p2),(fr(77),p2+Vector((0,.12,0))),(N,p2+Vector((0,.12,0)))],f)
        pos.z=.30
        impact=ramp(f,fr(67)+gi*2,fr(67)+9+gi*2)*(1-ramp(f,fr(68),fr(69)))
        impact2=ramp(f,fr(74)+gi*2,fr(74)+9+gi*2)*(1-ramp(f,fr(75),fr(77)))
        tilt=.17*impact+.24*impact2
        key(rr,'location',pos,f);key(rr,'rotation_euler',(0,0,math.pi),f)
        key(bb,'rotation_euler',(-tilt,.04*math.sin(gi+f*.02)*max(impact,impact2),0),f)
        for side in [-1,1]:
            sh=ob(who+'_肩'+str(side));ee=ob(who+'_肘'+str(side))
            castw=ramp(f,fr(21+min(gi//2,2)),fr(24,.3))
            a=-.25-.55*castw-.3*max(impact,impact2)
            key(sh,'rotation_euler',(a,side*(.18+.18*castw),0),f);key(ee,'rotation_euler',(-.55-.30*castw,0,0),f)
    boundary=ob('守护能量边界_'+who);s.frame_set(1);bpy.context.view_layer.update();boundary.parent=rr;boundary.matrix_parent_inverse=rr.matrix_world.inverted()
    boundary['用途']='防线受压的代理边界，非正式道具'
    # Reposition existing attack endpoints to the new paths.
    orb=ob('联合攻击_'+who);clear(orb)
    s.frame_set(fr(24,.35));bpy.context.view_layer.update();a=rr.location+Vector((0,0,1))
    for f,v in [(fr(24,.35),a),(fr(25,.2),(0,11,6))]:key(orb,'location',v,f)
    for f,v in [(1,(.00001,)*3),(fr(24,.35)-1,(.00001,)*3),(fr(24,.35),(.12,)*3),(fr(25,.2),(.12,)*3),(fr(25,.2)+1,(.00001,)*3)]:key(orb,'scale',v,f)
    for cy in range(3):
        q=ob('防线冲击_%d_%d'%(gi,cy));a=fr(67)+cy*max(24,(N-fr(67))//4)+gi*3;b=a+9
        s.frame_set(b);bpy.context.view_layer.update();key(q,'location',rr.location+Vector((0,.5,.9)),b)

# Digital spirits approach the speaker, then take useful production positions.
digitalpaths={
'AI精灵':[(1,(-4.2,-2.7,.3)),(fr(32),(-4.2,-2.7,.3)),(fr(32,.32),(-.8,-2.2,.3)),(fr(33,1),(-.8,-2.2,.3)),(fr(34,1),(-3.2,-3,.3)),(fr(51),(-3.2,-3,.3)),(fr(51,1),(-1.8,-3.3,.3)),(N,(-1.8,-3.3,.3))],
'信号精灵':[(1,(4.8,-.4,.3)),(fr(35), (4.8,-.4,.3)),(fr(35,.4),(-.2,-1.9,.3)),(fr(37,1),(-.2,-1.9,.3)),(fr(38,1),(4,-1.3,.3)),(N,(4,-1.3,.3))],
'热搜精灵':[(1,(4.2,-2.7,.3)),(fr(39),(4.2,-2.7,.3)),(fr(39,.4),(1.1,-2.1,.3)),(fr(40,1),(1.1,-2.1,.3)),(fr(41,1),(3.6,-2.4,.3)),(N,(3.6,-2.4,.3))]}
for who,points in digitalpaths.items():
    rr=root(who);clear(rr)
    for f in sorted(set(list(range(1,N+1,6))+[N])):
        p=sample(points,f);s.frame_set(f);bpy.context.view_layer.update()
        target=root({'AI精灵':'桃子','信号精灵':'欧阳雪','热搜精灵':'严诺一'}[who]).location
        yaw=lookyaw(p,target) if f>=fr({'AI精灵':32,'信号精灵':35,'热搜精灵':39}[who]) else 0
        key(rr,'location',p,f);key(rr,'rotation_euler',(0,0,yaw),f)

# Attack balls now meet the current body paths, not obsolete actor coordinates.
for shot,impactshot in [(5,6),(12,13)]:
    for j,who in enumerate(['桃子','欧阳雪','严诺一','君子兰精灵','冰箭精灵','幽冥精灵']):
        q=ob('攻击球_%02d_%d'%(shot,j));b=fr(impactshot,.5 if shot==5 else .35)
        s.frame_set(b);bpy.context.view_layer.update();target=head(who)-Vector((0,0,.3))
        key(q,'location',target,b)

# Public response is one readable encounter, then the other citizens turn at different times.
for idx,who in enumerate(['路人%02d'%i for i in range(1,9)]):
    rr=root(who);hh=ob(who+'_头部朝向');s.frame_set(fr(42));base=rr.location.copy()
    if idx<2:
        base=Vector((78,-1 if idx==0 else -.10,0));face=math.pi if idx==0 else 0
        for f,p in [(fr(42),base),(fr(42,.6),base+Vector((.10,-.14 if idx==1 else .10,0))),(fr(43),base),(fr(44),base+Vector((.16,-.1,0)))]:key(rr,'location',p,f)
        for f,y in [(fr(42),face),(fr(43,.8),face),(fr(44,.6),math.pi)]:key(rr,'rotation_euler',(0,0,y),f)
        for side in [-1,1]:
            sh=ob(who+'_肩'+str(side));ee=ob(who+'_肘'+str(side))
            for f,a in [(fr(42),-.9 if side==1 else -.4),(fr(42,.55),-1.25 if idx==0 else -.8),(fr(43),-1.25 if idx==0 else -.8),(fr(43,.8),-.6),(fr(44,1),-.15)]:key(sh,'rotation_euler',(a,side*.22,0),f)
            for f,a in [(fr(42),-.6),(fr(43),-.6),(fr(44,1),-.18)]:key(ee,'rotation_euler',(a,0,0),f)
    else:
        for f,y in [(fr(43),.5 if idx%2 else -.6),(fr(44)+idx*5,math.pi)]:key(rr,'rotation_euler',(0,0,y),f)

# Follow the changed shoulders, then converge into the original three-way forehead contact.
center=Vector((-.05,-1.65,1.5))
for pi,who in enumerate(['粉桃','冰果','紫珞']):
    rr=root(who);leader=girls[pi];clear(rr);theta=pi*math.tau/3
    waiting=center+Vector((.24*math.cos(theta),.24*math.sin(theta),.04*math.sin(pi)))
    dest=center+Vector((.068*math.cos(theta),.068*math.sin(theta),0))
    for f in sorted(set(list(range(1,N+1,6))+[N,fr(78),fr(79),fr(80),fr(81)])):
        s.frame_set(f);bpy.context.view_layer.update()
        shoulder=ob(leader+'_重心').matrix_world@Vector((-.31,.03,.90))
        if f<fr(78):p=shoulder+Vector((0,.03,.015*math.sin(f*.04+pi)))
        else:
            s.frame_set(fr(78)-1);bpy.context.view_layer.update();start=ob(leader+'_重心').matrix_world@Vector((-.31,.03,.9))
            p=start.lerp(waiting,ramp(f,fr(78),fr(79)))
            if f>=fr(80):p=waiting.lerp(dest,ramp(f,fr(80),fr(81)))
        yaw=(math.pi if f<fr(27) else 0) if f<fr(79) else lookyaw(p,center)
        key(rr,'location',p,f);key(rr,'rotation_euler',(0,0,yaw),f)

print('BLOCKING_DONE',flush=True)

# Camera coverage: character experience, action continuity, and motivated changes in attention.
specs={}
def spec(i,target,offset,lens=50,motion=(0,0,0),why='',subject='',style='directed'):
    specs[i]=(target,offset,lens,motion,why,subject,style)
def ht(w,z=0):return lambda f:head(w)+Vector((0,0,z))
def avg(*names,z=0):return lambda f:sum((head(w) for w in names),Vector())/len(names)+Vector((0,0,z))
def fixed(p):return lambda f:Vector(p)
def objpos(w,z=0):return lambda f:ob(w).matrix_world.translation+Vector((0,0,z))
def faceoffset(w,dist=2.3,side=.5,z=.1,at=None):
    s.frame_set(at or 1);bpy.context.view_layer.update();q=ob(w+'_头部朝向').matrix_world.to_quaternion()
    return q@Vector((side,-dist,0))+Vector((0,0,z))
spec(1,ht('桃子',-.08),(.7,2.7,.08),60,(-.12,-.16,0),'先读桃子警觉，再揭示她所见','桃子','close')
spec(2,fixed((0,11,5.7)),(-1.1,-13.8,-3.9),24,(.45,.35,.15),'桃子肩后的黑雾逆流，建立威胁高度','桃子')
spec(3,objpos('苍冥夜_云团根',.1),(3.5,-10,-.7),65,(-.2,.25,0),'收缩蓄力的危险细节','苍冥夜')
spec(4,objpos('苍冥夜_云团根',.1),(1.1,-8,-.4),60,(0,-.15,-.1),'骤胀直接压迫画面，不等待完整展示','苍冥夜')
spec(5,objpos('苍冥夜_云团根'),lambda f: head('桃子')+Vector((.06,.24,.04)),22,why='桃子眼前的来袭',subject='桃子',style='absolute')
spec(6,avg(*girls,z=-.35),(4,-1.2,.65),30,(-.35,-.35,-.25),'贴近受击后退，三人不同落点进入同一空间','桃子')
spec(7,avg('严诺一','桃子',z=-.07),(1.4,3.2,-.12),38,(-.35,.1,.1),'诺一从地面寻找桃子，先建立分散后的关系','严诺一')
spec(8,ht('严诺一',-.12),(.65,2.5,.15),55,(-.12,-.15,.10),'跟起身与抹灰，不把人固定在原地说话','严诺一','close')
spec(10,ht('欧阳雪',-.15),(1.2,3.2,.2),50,(-.25,-.25,0),'雪警戒中识别循环，台词延续到听者与能量来源','欧阳雪','close')
spec(13,avg(*girls,z=-.3),(4.7,-.2,.35),28,(.7,-.35,-.15),'三条不同躲闪路径，横向让出落点','桃子')
spec(14,avg('欧阳雪','桃子',z=-.12),(.4,4,.2),50,(-.35,-.2,0),'把净化任务交到桃子身上，镜头注意转向听者','欧阳雪')
spec(15,ht('桃子',-.04),(1.4,2.3,.12),65,(-.1,-.15,0),'桃子接不住任务的迟疑','桃子','close')
spec(16,avg('AI精灵','信号精灵','热搜精灵',z=-.25),lambda f:root('桃子').location+Vector((.25,3.2,1.65)),20,why='随桃子回望确认三名数字精灵',subject='桃子',style='absolute')
spec(17,ht('桃子',-.04),(1.6,2.35,.06),60,(-.22,-.2,0),'从回望中转回同伴，决定落稳','桃子','close')
spec(18,ht('严诺一',-.13),(.7,2.7,.1),55,(-.15,-.12,0),'诺一上前接住桃子的办法','严诺一','close')
spec(19,avg('桃子','欧阳雪','严诺一',z=-.20),(1.9,5.2,.3),40,(-.5,-.3,0),'靠近的三人压低身位商定时间差','桃子')
spec(20,avg('欧阳雪','严诺一',z=-.12),(.25,4.2,.05),50,why='视线交接之后立刻分头行动',subject='欧阳雪')
for i,w in [(21,'欧阳雪'),(22,'严诺一'),(23,'桃子')]:spec(i,ht(w,-.20),(.8,3.3,.12),50,(-.15,-.12,0),'发令与伙伴前出跨镜衔接',w,'call')
spec(24,avg(*guards,z=-.20),(5.8,-6,2),28,(-.8,.7,-.2),'六人错位前出后合击，共同目标可读','守护精灵')
spec(27,avg('欧阳雪','严诺一',z=-.35),(-.8,-6.3,.3),50,(.3,.15,0),'灯亮揭出两人蓄势，留出右侧桃子的缺位','欧阳雪')
spec(28,ht('桃子',-.3),(1.3,-4.8,.25),55,(-.45,.15,0),'右灯亮起找到桃子，与左侧伙伴相接','桃子')
spec(29,avg(*girls,z=-.3),(0,-7.8,.35),40,why='三人互相确认，起拍前保持空间',subject='三人')
spec(30,ht('欧阳雪',-.2),(.6,-3,.1),55,(.08,.12,0),'雪给出拍点，抬手带入动作','欧阳雪','close')
spec(31,avg(*girls,z=-.45),(0,-8.5,.45),35,(.55,.3,-.05),'第一组完整队形与脚步，观众读清表演方向','三人')
spec(32,ht('桃子',-.2),(.9,-3.3,.10),55,(-.3,-.1,0),'桃子转向靠近的AI交代任务，执行镜接台词','桃子','close')
spec(33,ht('AI精灵',-.12),faceoffset('AI精灵',2.5,.5,at=fr(33)),55,why='AI接令后举手机，响应承接指令',subject='AI精灵',style='close')
spec(34,avg(*girls,z=-.35),(-4.6,-5.8,.15),38,(1.3,.15,.05),'随横移舞步掠过三人的配合','三人')
spec(35,ht('欧阳雪',-.2),(.9,-3.2,.10),55,(-.15,-.15,0),'雪在舞步中发令，信号靠近接令','欧阳雪','close')
spec(36,objpos('信号精灵_整体移动',.8),faceoffset('信号精灵',4.5,.6,at=fr(36)),45,why='先读整次翻跟斗，再落稳应答',subject='信号精灵')
spec(37,ht('欧阳雪',-.12),(.65,-2.6,.1),60,why='对夸张承诺的短暂讪笑，使紧张节奏透气',subject='欧阳雪',style='close')
spec(38,avg('欧阳雪','严诺一',z=-.35),(-1.2,-5.2,.2),45,(.45,.12,0),'回到两人的动作配合，避免再拍一遍同样全景','欧阳雪')
spec(39,ht('严诺一',-.2),(.9,-3.1,.12),55,(-.1,-.12,0),'诺一转向主动靠近的热搜精灵','严诺一','close')
spec(40,ht('热搜精灵',-.15),faceoffset('热搜精灵',2.6,.5,at=fr(40)),55,why='热搜接令，注意转到手机操作',subject='热搜精灵',style='close')
spec(42,avg('路人01','路人02',z=-.28),(2.1,-3.1,.15),38,(-.35,.3,0),'进入具体推搡双方，背景冲突随后可见','路人02')
spec(43,ht('路人01',-.12),(.8,2.5,.08),55,(-.1,-.08,0),'举起的手停住，先读迟疑再转头','路人01','close')
spec(44,avg('路人01','路人02',z=.1),(4,-4,1.0),28,(-.55,.3,.5),'从人们转头带向幕墙，声音有可追溯的来源','路人02')
spec(46,avg('路人01','路人02',z=.1),(3.5,-4.5,.7),32,(.25,.35,.15),'主观效果插入承接同一组人，保持净化因果','星卡师感知')
spec(51,avg(*girls,z=-.3),lambda f:root('AI精灵').location+Vector((-.6,-.7,1.5)),28,why='手机肩后看三人，AI跟随移动不切断拍摄关系',subject='AI精灵',style='absolute')
for i,w in [(52,'信号_录音机'),(53,'热搜精灵_手机'),(57,'话筒头')]:spec(i,objpos(w,.04),(.3,-1.5,.12),60,(-.06,.1,0),'从执行者动作落到实际道具',w)
spec(55,ht('桃子',-.35),(.7,-4.5,.15),50,(.15,.18,0),'队形动作收向桃子的决定','桃子')
spec(56,ht('桃子',-.09),(.65,-2.5,.1),65,(-.1,.25,0),'净化心声落在持续歌唱的桃子身上','桃子','close')
spec(66,objpos('苍冥夜_云团根'),(4.5,-7.2,-.7),24,(-.7,-.3,-.2),'随俯冲逼近地面防线，保持运动方向','桃子')
spec(67,avg('君子兰精灵','冰箭精灵','冰麒麟',z=-.25),(-4.6,-3.0,.2),32,(.2,-.35,-.1),'守护者受冲击后退，后方舞台成为风险','君子兰精灵')
spec(68,ht('桃子',-.08),(1.9,-2,.1),60,why='桃子视线被受伤同伴拉走，动作短暂收紧',subject='桃子')
spec(69,ht('君子兰精灵',-.15),(-1.3,1.8,.12),60,(.08,-.1,0),'承压中重新举剑，誓言是行动后的选择','君子兰精灵','close')
spec(70,ht('冰箭精灵',-.12),(-1.6,1.0,.1),55,why='冰箭看向君子兰后再次拉弓',subject='冰箭精灵',style='close')
spec(71,ht('幽冥精灵',-.32),(1.5,3.5,.1),45,(-.3,-.15,0),'枪尖进入抵抗方向，保留中式黑缨枪轮廓','幽冥精灵')
spec(72,ht('欧阳雪',-.13),(.7,-2.6,.1),60,why='雪从防线读出衰退，把判断传给桃子',subject='欧阳雪',style='close')
spec(73,ht('桃子',-.1),(.7,-2.5,.08),65,(-.1,.1,0),'桃子转回歌唱方向，主动维持而非机械循环','桃子','close')
spec(74,avg(*guards,z=-.25),(5,-4.5,.5),30,(-.4,-.3,-.1),'第二轮受压使阵线改变，侧翼补位','守护精灵')
spec(75,ht('君子兰精灵',-.2),(-1.1,2.2,.08),55,(.1,-.15,-.03),'近距离读到退让与重新撑住','君子兰精灵','close')
spec(76,ht('桃子',-.03),(.4,-2.4,.07),70,why='克制落稳，给带泪仍坚持的选择留时间',subject='桃子',style='close')
spec(77,avg('君子兰精灵','冰箭精灵',z=-.15),lambda f:head('桃子')+Vector((.6,-.4,.15)),28,why='从桃子身边确认仍在抵抗的同伴',subject='桃子',style='absolute')
spec(78,lambda f:head('粉桃'),(.45,-1.3,.35),45,why='先跟粉桃焦急移动，另两只接近进入同一注意空间',subject='粉桃')
spec(79,ht('粉桃'),(.16,-.58,.09),60,why='粉桃停止慌乱、抬头想到办法',subject='粉桃',style='close')
spec(80,fixed(tuple(center+Vector((0,0,.12)))),(.45,-.95,.38),60,(-.07,.06,0),'召集后的靠近方向和额头接触过程可读','三萌宠')
spec(81,fixed(tuple(center+Vector((0,0,.13)))),(.42,-.78,.38),65,(-.02,.03,0),'三只抵额，接触后停住','三萌宠')
spec(82,fixed(tuple(center+Vector((0,0,.13)))),(.25,-.67,.43),65,why='保持相抵关系，耳尾与闭眼作为共同决定',subject='三萌宠')
spec(83,fixed(tuple(center+Vector((0,0,.8)))),(.8,-2.3,.65),40,(0,-.2,.75),'随三色星光离开萌宠上升','三萌宠')

def setup_camera(r,definition):
    targetfn,offset,lens,motion,why,subject,style=definition
    cam=ob(r['camera']);clear(cam);cam.rotation_mode='QUATERNION';cam.data.lens=lens;cam.data.dof.aperture_fstop=4 if lens>=60 else 5.6
    focus=cam.data.dof.focus_object;clear(focus)
    frames=sorted(set(list(range(r['start'],r['end']+1,3))+[r['end']]))
    prev=None
    for f in frames:
        s.frame_set(f);bpy.context.view_layer.update();t=Vector(targetfn(f));p=Vector(offset(f)) if callable(offset) else t+Vector(offset)
        fraction=(f-r['start'])/max(1,r['end']-r['start']);p+=Vector(motion)*smooth(fraction)
        q=(t-p).to_track_quat('-Z','Y')
        if prev and q.dot(prev)<0:q.negate()
        prev=q.copy();key(cam,'location',p,f);key(cam,'rotation_quaternion',q,f);key(focus,'location',t,f)
    r.update(lens=lens,fstop=cam.data.dof.aperture_fstop,motive=why,view=subject or r['view'],subject=subject,style=style)
    cam['角色视角']=r['view'];cam['运动动机']=why;cam['帧段']=[r['start'],r['end']]

# Additional coverage cuts carry the existing continuous dialogue; no line is rewritten.
inserts={
10:[(.37,.66,'桃子听出无法耗尽的循环',ht('桃子',-.05),(1.4,2.3,.1),65,'听到无限重组，桃子仍在寻找破局办法','桃子','close'),(.66,1,'雪警戒着说完判断',ht('欧阳雪',-.15),(1.1,3.1,.15),50,'回到雪确认能量来源','欧阳雪','close')],
14:[(.38,.70,'桃子承接净化任务',ht('桃子',-.05),(1.2,2.4,.1),65,'雪的声音不断，压力落到听者身上','桃子','close'),(.70,1,'雪与桃子交换目光',avg('欧阳雪','桃子',z=-.13),(.4,4,.15),50,'重新连接发令者与承担者','欧阳雪','directed')],
19:[(.55,1,'诺一听懂重组时差',ht('严诺一',-.1),(.7,2.6,.1),55,'计划后半句落在将要执行的人身上','严诺一','close')],
32:[(.34,.60,'AI听令调整手机',ht('AI精灵',-.18),faceoffset('AI精灵',2.8,.6,at=fr(32,.4)),55,'听者已靠近，举手机准备匿名直播','AI精灵','close'),(.60,1,'桃子确认匿名与声明',ht('桃子',-.15),(.8,-3,.1),60,'最后的保护要求回到桃子确认','桃子','close')],
35:[(.55,1,'信号精灵接收公开入口要求',ht('信号精灵',-.15),faceoffset('信号精灵',2.8,.6,at=fr(35,.6)),55,'限定传播范围的台词覆盖接收者反应','信号精灵','close')],
36:[(.24,1,'信号精灵落稳应答',ht('信号精灵',-.16),faceoffset('信号精灵',2.9,.55,at=fr(36,.4)),55,'翻跟斗结束后才靠近应答','信号精灵','close')],
39:[(.52,1,'热搜精灵听令看向手机',ht('热搜精灵',-.18),faceoffset('热搜精灵',2.7,.6,at=fr(39,.6)),55,'让正在搜索者看见入口，注意落向执行工具','热搜精灵','close')],
56:[(.55,.78,'净化意念落到话筒',objpos('话筒头'),(.3,-1.35,.12),65,'心声延续，手与话筒承接力量','话筒头','directed'),(.78,1,'桃子把决定唱出来',ht('桃子',-.06),(.65,-2.45,.1),65,'回到决定的承担者，等待净化显现','桃子','close')],
69:[(.70,1,'桃子听见守护者誓言',ht('桃子',-.04),(1.5,-2.2,.08),65,'誓言后半句落在被保护的人身上','桃子','directed')],
}
rows=[]
for r0 in old:
    r=r0.copy();i=r['id'];r['source_shot']=i;r['coverage']='主镜'
    original_end=r['end'];parts=inserts.get(i,[])
    if parts:r['end']=r['start']+round((original_end-r['start'])*parts[0][0])-1
    r['frames']=r['end']-r['start']+1;r['seconds']=r['frames']/24
    if i in specs:setup_camera(r,specs[i])
    rows.append(r)
    for pi,(a,b,title,targ,off,lens,why,who,style) in enumerate(parts):
        q=r0.copy();q['source_shot']=i;q['coverage']='覆盖镜';q['title']=title;q['start']=r0['start']+round((original_end-r0['start'])*a);q['end']=original_end if b==1 else r0['start']+round((original_end-r0['start'])*b)-1;q['frames']=q['end']-q['start']+1;q['seconds']=q['frames']/24;q['text']='';q['speaker']=''
        original=ob(r0['camera']);cam=bpy.data.objects.new('COV_%02d_%d'%(i,pi+1),original.data.copy());original.users_collection[0].objects.link(cam)
        focus=bpy.data.objects.new('FOCUS_COV_%02d_%d'%(i,pi+1),None);original.users_collection[0].objects.link(focus);cam.data.dof.focus_object=focus;q['camera']=cam.name
        setup_camera(q,(targ,off,lens,(0,0,0),why,who,style));rows.append(q)

# Keep existing review cameras for unmodified inserts but annotate their specific purpose.
for idx,r in enumerate(rows,1):
    cam=ob(r['camera']);cam.name='CAM_%03d_%s'%(idx,r['title']);r['id']=idx;r['camera']=cam.name
    cam['场次']=r['scene'];cam['帧段']=[r['start'],r['end']]
    if not r['motive'] or r['motive']==r['title']:r['motive']='承接前一刺激，'+r['title']+'；按原剧情提供必要信息';cam['运动动机']=r['motive']
for m in list(s.timeline_markers):
    if m.camera:s.timeline_markers.remove(m)
for r in rows:
    m=s.timeline_markers.new('%03d_%s'%(r['id'],r['title']),frame=r['start']);m.camera=ob(r['camera'])

# Stable curves for baked body/camera samples; events/visibility retain their original keys.
for o in bpy.data.objects:
    if not o.animation_data or not o.animation_data.action:continue
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'
s['当前版本']='v08_导演重排_自审中';s['导演重排']='非对称受击与起身；连续移动中的判断；数字精灵靠近执行；守护阵线退让补位；对白跨反应覆盖'
s['审核边界']='最终交付以前实际图像、连续播放与技术核验记录为准；无正式歌曲与Seedance试生成'
s.frame_set(1);s.camera=ob(rows[0]['camera']);s.render.use_sequencer=False
bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
(OUT/'镜头表_v08.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v08重排实施记录.json').write_text(json.dumps(dict(source_sha256=source_hash,source=SRC.name,output=DEST.name,preserved_notes=notes,shots=len(rows),frames=N,seconds=N/24,body_motion=motionstats,foot_sample_errors=foot_errors,scope='修改现有工程，不重建资产、不改24条对白时间；关键时长保留以同步声效，增加反应覆盖切镜；待实际画面和正常速度核查'),ensure_ascii=False,indent=2),encoding='utf-8')
print('DIRECTOR_V08_SAVED',len(rows),N,flush=True)
