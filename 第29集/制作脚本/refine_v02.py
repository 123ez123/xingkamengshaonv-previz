import bpy,json,math,shutil
from pathlib import Path
from mathutils import Vector
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演'
bpy.ops.wm.open_mainfile(filepath=str(OUT/'第29集_电影白模预演_v01.blend'))
s=bpy.context.scene;rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows}
def frame(i,p=0):return R[i]['start']+round((R[i]['frames']-1)*p)
def curves(o):
    if not o.animation_data or not o.animation_data.action:return []
    return [fc for layer in o.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags for fc in bag.fcurves]
fixes=[]
for o in bpy.data.objects:
    sizes=(.075,.075,.075) if o.name=='话筒净化金粉' else ((.10,.012,.02) if '_伤痕占位' in o.name else None)
    if sizes:
        for fc in curves(o):
            if fc.data_path=='scale':
                for k in fc.keyframe_points:
                    q=sizes[fc.array_index];k.co.y*=q;k.handle_left.y*=q;k.handle_right.y*=q
        fixes.append('correct_original_effect_scale:'+o.name)
    if o.name.startswith('守护能量边界_'):
        for f,sc in [(1,(.0001,)*3),(frame(67)-1,(.0001,)*3),(frame(67),(1,)*3),(s.frame_end,(1,)*3)]:
            o.scale=sc;o.keyframe_insert('scale',frame=f)

# Center the signal sprite's roll around the body center to maintain its floating envelope.
body=bpy.data.objects['信号精灵_重心'];body.location.z=.775
for child in body.children:child.location.z-=.775
fixes.append('signal_somersault_centered_on_body')

for r in rows:
    if r['style'] not in ['close','ground','call']:continue
    who=r['subject'];head=bpy.data.objects.get(who+'_头部朝向')
    if not head:continue
    cam=bpy.data.objects[r['camera']];focus=cam.data.dof.focus_object
    for f,part in [(r['start'],0),(r['end'],1)]:
        s.frame_set(f);bpy.context.view_layer.update();target=head.matrix_world.translation.copy()
        q=head.matrix_world.to_quaternion();front=q@Vector((0,-1,0));right=q@Vector((1,0,0))
        dist=1.9 if r['lens']==65 else 3.2
        offset=front*dist+right*.34+Vector((0,0,.12))
        if r['style']=='ground':offset=front*1.7+right*.8+Vector((0,0,-.45))
        cam.location=target+offset+right*(-.08*part)
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
        focus.location=target;focus.keyframe_insert('location',frame=f)
    fixes.append('closeup_faces_subject:'+str(r['id']))

# The discovery is an over-shoulder group view, not an unsupported claim of literal eye-level POV.
r=R[16];cam=bpy.data.objects[r['camera']];focus=cam.data.dof.focus_object;cam.data.lens=18;r['lens']=18
for f in [r['start'],r['end']]:
    cam.location=(0,2.7,1.7);target=Vector((.25,-2.3,1.25));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
    focus.location=target;focus.keyframe_insert('location',frame=f)
cam['运动动机']='跟随桃子回望，肩后确认三名网络精灵；非严格眼位POV'
fixes.append('digital_discovery_group_framing')

# Include the whole somersault instead of keeping a face closeup during a full turn.
r=R[36];r['style']='somersault';cam=bpy.data.objects[r['camera']];cam.data.lens=50;r['lens']=50
root=bpy.data.objects['信号精灵_整体移动']
for f in [r['start'],r['end']]:
    s.frame_set(f);target=root.location+Vector((0,0,.78));cam.location=target+Vector((.45,-4.5,.18));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f);cam.data.dof.focus_object.location=target;cam.data.dof.focus_object.keyframe_insert('location',frame=f)
fixes.append('somersault_whole_body_coverage')

# A real two-segment crouch keeps the citizen's feet above the pavement.
who='路人01';h=1.68
for side in [-1,1]:
    hip=bpy.data.objects[who+'_髋'+str(side)];leg=bpy.data.objects[who+'_腿'+str(side)];foot=bpy.data.objects[who+'_脚'+str(side)]
    leg.scale.z=.5;leg.location.z=-h*.07
    knee=bpy.data.objects.new(who+'_蹲下膝'+str(side),None);hip.users_collection[0].objects.link(knee);knee.parent=hip;knee.location=(0,0,-h*.14)
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=h*.046,radius2=h*.050,depth=h*.14)
    shank=bpy.context.object;shank.name=who+'_蹲下小腿'+str(side);shank.parent=knee;shank.location=(0,0,-h*.07);shank.data.materials.append(leg.data.materials[0])
    foot.parent=knee;foot.location.z=-h*.16
    for f,angle in [(1,0),(frame(47)-1,0),(frame(47,.5),-1.0),(s.frame_end,-1.0)]:hip.rotation_euler.x=angle;hip.keyframe_insert('rotation_euler',frame=f)
    for f,angle in [(1,0),(frame(47)-1,0),(frame(47,.5),2.0),(s.frame_end,2.0)]:knee.rotation_euler.x=angle;knee.keyframe_insert('rotation_euler',frame=f)
root=bpy.data.objects[who+'_整体移动']
for fc in curves(root):
    if fc.data_path=='location' and fc.array_index==2:
        for key in fc.keyframe_points:
            if key.co.x>=frame(47):key.co.y=-.23;key.handle_left.y=-.23;key.handle_right.y=-.23
body=bpy.data.objects[who+'_重心']
for fc in curves(body):
    if fc.data_path=='rotation_euler':
        for key in fc.keyframe_points:key.co.y=0;key.handle_left.y=0;key.handle_right.y=0
fixes.append('crying_citizen_crouch_feet_contact')

# Featureless virtual broadcast avatars brighten within the staged AI effect.
m=bpy.data.materials['公众虚拟角色_桃子'];bs=m.node_tree.nodes.get('Principled BSDF')
for f,v in [(1,.7),(frame(58)-1,.7),(frame(58)+12,3.0),(s.frame_end,3.0)]:bs.inputs['Emission Strength'].default_value=v;bs.inputs['Emission Strength'].keyframe_insert('default_value',frame=f)
fontdir=EP/'02_资产/字体';fontdir.mkdir(exist_ok=True);fontfile=fontdir/'msyh.ttc';shutil.copy2('C:/Windows/Fonts/msyh.ttc',fontfile)
localfont=bpy.data.fonts.load(str(fontfile));localfont.name='第29集_本地打包中文字体';localfont.pack()
for curve in bpy.data.curves:
    if hasattr(curve,'font'):curve.font=localfont
for oldfont in list(bpy.data.fonts):
    if oldfont!=localfont and oldfont.name!='Bfont' and oldfont.users==0:bpy.data.fonts.remove(oldfont)
for o in bpy.data.objects:
    for fc in curves(o):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[R[1]['camera']];s['当前版本']='v02_构图初修_待画面审核'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'第29集_电影白模预演_v02.blend'))
(OUT/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'v02修正记录.json').write_text(json.dumps(fixes,ensure_ascii=False,indent=2),encoding='utf-8')
print('V02_REFINEMENT_SAVED',flush=True)
