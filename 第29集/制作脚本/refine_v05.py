import bpy,json,math
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v04.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def frame(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
def key(o,prop,val,f):setattr(o,prop,val);o.keyframe_insert(prop,frame=f)
def posecam(r,target_fn,position_fn,lens=None,step=6):
    cam=bpy.data.objects[r['camera']];cam.rotation_mode='QUATERNION'
    if lens:cam.data.lens=lens;r['lens']=lens
    frames=sorted(set([r['start'],r['end']]+list(range(r['start'],r['end']+1,step))))
    for f in frames:
        s.frame_set(f);bpy.context.view_layer.update();target=Vector(target_fn(f));pos=Vector(position_fn(target,f))
        key(cam,'location',pos,f);key(cam,'rotation_quaternion',(target-pos).to_track_quat('-Z','Y'),f);key(cam.data.dof.focus_object,'location',target,f)
def head(who):return bpy.data.objects[who+'_头部朝向'].matrix_world.translation.copy()
fixes=[]

# Battle-facing roots before the blackout, performance-facing roots afterward.
for who in ['桃子','欧阳雪','严诺一']:
    o=bpy.data.objects[who+'_整体移动']
    for f,yaw in [(1,math.pi),(frame(26,1),math.pi),(frame(27),0),(s.frame_end,0)]:key(o,'rotation_euler',(0,0,yaw),f)
    offset={'桃子':1.7,'欧阳雪':-.1,'严诺一':-2.7}[who]
    for fc in curves(o):
        if fc.data_path=='location' and fc.array_index==0:
            for p in fc.keyframe_points:
                if p.co.x>=frame(27):p.co.y+=offset;p.handle_left.y+=offset;p.handle_right.y+=offset
    p=Vector({'桃子':(0,-1,0),'欧阳雪':(-2.1,-.1,0),'严诺一':(2.1,-.1,0)}[who]);key(o,'location',p,frame(26,1));p.x+=offset;key(o,'location',p,frame(27))
    # Shoulder pets track the same stage reset, rather than remaining at the old layout.
    pet={'桃子':'粉桃','欧阳雪':'冰果','严诺一':'紫珞'}[who];o=bpy.data.objects[pet+'_整体移动']
    for fc in curves(o):
        if fc.data_path=='location' and fc.array_index==0:
            for p in fc.keyframe_points:
                if frame(27)<=p.co.x<frame(78):p.co.y+=offset;p.handle_left.y+=offset;p.handle_right.y+=offset
fixes.append('battle_direction_and_left_pair_right_tao_performance_reset_under_blackout')

for who,yaw in [('欧阳雪',-math.pi/2),('严诺一',math.pi/2)]:
    o=bpy.data.objects[who+'_头部朝向']
    for f,value in [(1,0),(frame(20)-1,0),(frame(20,.35),yaw),(frame(20,.7),yaw),(frame(21),0)]:
        o.rotation_euler.z=value;o.keyframe_insert('rotation_euler',frame=f)
o=bpy.data.objects['桃子_头部朝向']
for f,yaw in [(1,0),(frame(16)-6,0),(frame(16,.3),math.pi),(frame(16,1),math.pi),(frame(17)+10,0)]:
    o.rotation_euler.z=yaw;o.keyframe_insert('rotation_euler',frame=f)

# Give the microphone a continuous, connected singing pose near the mouth.
for suffix,center in [('_肩1',-.4),('_肘1',-2.3)]:
    o=bpy.data.objects['桃子'+suffix]
    for fc in curves(o):
        if fc.data_path=='rotation_euler' and fc.array_index==0:
            for p in fc.keyframe_points:
                if p.co.x>=frame(31):p.co.y=center+.055*math.sin(p.co.x*.04);p.handle_left.y=p.co.y;p.handle_right.y=p.co.y
bpy.data.objects['桃子_右手话筒'].rotation_euler.x=math.pi
fixes.append('microphone_head_follows_hand_toward_mouth_during_song')

# Keep the AI camera phone upright and aimed back at the performers.
o=bpy.data.objects['AI精灵_整体移动']
for f,yaw in [(1,0),(frame(33,1),0),(frame(34,.4),1.85),(s.frame_end,1.85)]:key(o,'rotation_euler',(0,0,yaw),f)
for who in ['AI精灵','热搜精灵']:
    phone=bpy.data.objects[who+'_手机'];screen=bpy.data.objects[who+'_手机屏'];parent=phone.parent
    mount=bpy.data.objects.new(who+'_手机握持',None);parent.users_collection[0].objects.link(mount);mount.parent=parent;mount.location=(0,-.025,-.29);mount.rotation_euler.x=1.85
    phone.parent=mount;phone.location=(0,0,0);screen.parent=mount;screen.location=(0,.016,0)
    # The holder sees the screen; the rear camera points away from the holder.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1);lens=bpy.context.object;lens.name=who+'_手机后摄';lens.parent=mount;lens.location=(.025,-.014,.060);lens.scale=(.009,.004,.009);lens.data.materials.append(bpy.data.materials['眼睛及设备'])
for f in range(frame(53),frame(53,1)+1,4):
    o=bpy.data.objects['热搜精灵_肩-1'];o.rotation_euler.x=-.85+.08*math.sin(f*.5);o.rotation_euler.y=-.8;o.keyframe_insert('rotation_euler',frame=f)
    o=bpy.data.objects['热搜精灵_肘-1'];o.rotation_euler.x=-1.0;o.keyframe_insert('rotation_euler',frame=f)
fixes.append('upright_AI_phone_rear_camera_and_typing_beat')

# Hide the not-yet-created broadcast in the early source-of-energy insert.
for o in bpy.data.objects:
    if any(word in o.name for word in ['_虚拟舞者_','_虚拟花瓣','_作者声明','_声明底条']):
        original=o.scale.copy()
        for f,sc in [(1,Vector((.0001,)*3)),(frame(33)-1,Vector((.0001,)*3)),(frame(33),original)]:key(o,'scale',sc,f)
    if o.name.startswith('街区黑雾_'):
        p=o.location.copy();key(o,'location',p,frame(9));key(o,'location',p+Vector((-1,0,2.2)),frame(9,1))
fixes.append('early_street_screen_not_showing_future_live_performance')

# Stable closeup tracking with quaternion orientation avoids Euler wrap jumps.
for r in rows:
    who=r['subject']
    if r['style'] not in ['close','ground','call'] or who not in ['桃子','欧阳雪','严诺一','AI精灵','热搜精灵','信号精灵','君子兰精灵','冰箭精灵']:continue
    if r['id']==70:continue
    s.frame_set(r['start']);bpy.context.view_layer.update();hd=bpy.data.objects[who+'_头部朝向'];q=hd.matrix_world.to_quaternion();front=q@Vector((0,-1,0));right=q@Vector((1,0,0))
    distance=1.95 if r['lens']>=60 else 3.2;offset=front*distance+right*.34+Vector((0,0,.12))
    if r['style']=='ground':offset=front*1.9+right*.8+Vector((0,0,-.20))
    posecam(r,lambda f,w=who:head(w),lambda target,f,off=offset:target+off)

posecam(R[14],lambda f:head('欧阳雪')+Vector((.20,0,-.10)),lambda p,f:p+Vector((.8,3.6,.18)),50)
posecam(R[19],lambda f:Vector((-.3,-.3,1.25)),lambda p,f:Vector((3.8,4.5,2.1)),38)
posecam(R[20],lambda f:Vector((0,0,1.30)),lambda p,f:Vector((0,4,1.85)),28)
posecam(R[29],lambda f:Vector((-.5,-.4,1.25)),lambda p,f:Vector((.2,-6,1.8)),40)
posecam(R[27],lambda f:Vector((-1.4,-.1,1.1)),lambda p,f:Vector((-2,-6,1.9)),50)
posecam(R[28],lambda f:head('桃子')+Vector((0,0,-.3)),lambda p,f:p+Vector((.5,-4,.20)),55)
for i in [32,35,39]:
    speaker={32:'桃子',35:'欧阳雪',39:'严诺一'}[i];partner={32:'AI精灵',35:'信号精灵',39:'热搜精灵'}[i]
    def target_fn(f,a=speaker,b=partner):return (head(a)+head(b))*.5-Vector((0,0,.20))
    s.frame_set(R[i]['start']);bpy.context.view_layer.update();dist=max(6.2,abs(head(speaker).x-head(partner).x)*1.45)
    posecam(R[i],target_fn,lambda p,f,d=dist:p+Vector((.15,-d,.55)),40)
for i in [5,12]:
    # Actual eye-near position lies in front of the face, rather than inside the head mesh.
    posecam(R[i],lambda f:Vector((0,11,5.8)),lambda p,f:head('桃子')+Vector((0,.22,.035)),22)
posecam(R[6],lambda f:Vector((0,-1.1,.8)),lambda p,f:Vector((3.7,-.5,1.2)),30)
posecam(R[13],lambda f:Vector((0,-.8,1)),lambda p,f:Vector((3.8,-.3,1.5)),30)
posecam(R[44],lambda f:Vector((80,3,2.5)),lambda p,f:Vector((73.7,-4,2.1)),32)
posecam(R[52],lambda f:bpy.data.objects['信号_录音机'].matrix_world.translation+Vector((0,0,.20)),lambda p,f:p+Vector((.35,-2,.15)),50)
posecam(R[57],lambda f:bpy.data.objects['话筒头'].matrix_world.translation,lambda p,f:p+Vector((.28,-1.10,.12)),65)
posecam(R[78],lambda f:head('粉桃'),lambda p,f:p+Vector((.15,-.5,.10)),60)
posecam(R[75],lambda f:head('君子兰精灵')-Vector((0,0,.15)),lambda p,f:p+Vector((-1,2.2,.1)),50)

for side in [-1,1]:
    o=bpy.data.objects['天桥路人_肩'+str(side)]
    for f,angle in [(1,-1.6),(frame(49),-1.6),(frame(49,1),-.15),(s.frame_end,-.15)]:
        o.rotation_euler.x=angle;o.keyframe_insert('rotation_euler',frame=f)
for who in ['粉桃','冰果','紫珞']:
    for side in [-1,1]:
        paw=bpy.data.objects[who+'_前爪'+str(side)]
        for f,p in [(1,(side*.042,-.025,.019)),(frame(78)-1,(side*.042,-.025,.019)),(frame(78,.3),(side*.042,-.040,.130)),(frame(78,.7),(side*.042,-.040,.115)),(frame(79),(side*.042,-.025,.019))]:key(paw,'location',p,f)
        ear=bpy.data.objects[who+'_耳'+str(side)]
        for f in range(frame(82),s.frame_end+1,6):ear.rotation_euler.y=side*.12*math.sin(f*.14);ear.keyframe_insert('rotation_euler',frame=f)
    tail=bpy.data.objects[who+'_尾']
    for f in range(frame(82),s.frame_end+1,6):tail.rotation_euler.z=.24*math.sin(f*.12);tail.keyframe_insert('rotation_euler',frame=f)
for o in bpy.data.objects:
    if o.name.startswith('萌宠三色星光_'):
        for fc in curves(o):
            if fc.data_path=='scale':
                for p in fc.keyframe_points:p.co.y*=1.7;p.handle_left.y*=1.7;p.handle_right.y*=1.7
fixes.append('bridge_arm_holds_until_song_response_and_pet_cheek_ear_tail_beats')

# A translucent coverage surface makes point -> line -> plane visible in the city insert.
mat=bpy.data.materials.new('城市净化光面_主观示意');mat.diffuse_color=(1,.65,.12,.12);mat.use_nodes=True
bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(1,.65,.12,1);bs.inputs['Alpha'].default_value=.12;bs.inputs['Emission Color'].default_value=(1,.65,.12,1);bs.inputs['Emission Strength'].default_value=.8;mat.surface_render_method='DITHERED'
bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name='城市净化光面_主观';o.location=(165,-.5,8.1);o.data.materials.append(mat)
for c in list(o.users_collection):c.objects.unlink(o)
bpy.data.collections['06_城市传播概览_主观示意'].objects.link(o)
for f,sc in [(1,(.0001,)*3),(frame(63)-1,(.0001,)*3),(frame(63,1),(22,21,.025))]:key(o,'scale',sc,f)
for o in bpy.data.objects:
    if o.type=='CURVE' and o.name.startswith(('城市净化连线','城市净化网格横线')):o.data.bevel_depth*=1.8
fixes.append('city_subjective_translucent_purification_coverage_plane')

# Reframe the solo dance closer to Tao, while preserving the trio in the wides.
for i in [38,55]:posecam(R[i],lambda f:head('桃子')-Vector((.1,0,.40)),lambda p,f:p+Vector((.6,-4.8,.22)),50)

# Redefine the two motivated pools after the black reset. EEVEE is the lighting evidence.
for name,energy,target in [('左投光灯',10000,(-1.4,-.1,0)),('右投光灯',8500,(1.7,-1,0))]:
    o=bpy.data.objects[name];o.data.spot_size=math.radians(18);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for o in bpy.data.objects:
    for fc in curves(o):
        for p in fc.keyframe_points:p.interpolation='LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']];s['当前版本']='v05_摄影连续性修正_待最终核验'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v05.blend'))
(OUT/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v05修正记录.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2),encoding='utf-8')
print('V05_SAVED',flush=True)
