import bpy,math,json,ast
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_完整预演_工作_v03.blend'));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
human=['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','严诺一','欧阳雪'];pets=['粉桃','紫珞','冰果']
roots={n:bpy.data.objects[n+'_整体移动'] for n in human+pets};heads={n:bpy.data.objects[n+'_头部朝向'] for n in human+pets};phone=bpy.data.objects['男C_手机_持握目标']
P0=Vector((4.45,3.5,0));NP=Vector((2.25,5.2,0));hugdir=(NP-P0).normalized();hugside=Vector((hugdir.y,-hugdir.x,0))
names=['st','en','mid','ease','way','val','yaw','key','linear','h','fw','close','group','between','camera_pose']
tree=ast.parse((P/'build_previs.py').read_text(encoding='utf-8'));exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'<shared>','exec'))
fx=bpy.data.collections['24_3-3_魔法边界与命中'];contact=bpy.data.collections['25_3-3_接触占位']
bellmat=bpy.data.materials.new('护花铜铃_透明钟形轮廓');bellmat.diffuse_color=(.72,.50,.18,.085);bellmat.use_nodes=True
node=next(n for n in bellmat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');node.inputs['Base Color'].default_value=(.72,.50,.18,1);node.inputs['Alpha'].default_value=.085;node.inputs['Roughness'].default_value=.45
if hasattr(bellmat,'surface_render_method'):bellmat.surface_render_method='DITHERED'
for name,rad,height in [('护花铜铃_C_边界',.50,1.43),('护花铜铃_AB_边界',.66,1.52)]:
    root=bpy.data.objects[name];profile=[(0,rad),(.12,rad*.94),(height*.35,rad*.91),(height*.55,rad*.82),(height*.76,rad*.67),(height,rad*.25)]
    verts=[];faces=[];K=32
    for z,r in profile:verts.extend((r*math.cos(2*math.pi*i/K),r*math.sin(2*math.pi*i/K),z) for i in range(K))
    for j in range(len(profile)-1):
        for i in range(K):faces.append((j*K+i,j*K+(i+1)%K,(j+1)*K+(i+1)%K,(j+1)*K+i))
    me=bpy.data.meshes.new(name+'_透明形体');me.from_pydata(verts,[],faces);me.materials.append(bellmat)
    ob=bpy.data.objects.new(name+'_透明形体',me);fx.objects.link(ob);ob.parent=root;ob['Workbench内部粗剪隐藏']=True
    ob['生成说明']='护花铜铃钟形光罩边界，透明便于读人物；不生成金属笼条'
    for p in me.polygons:p.use_smooth=True
    for ob in root.children:
        if '_肋' in ob.name:ob.hide_render=True;ob.hide_viewport=True
# Curved coarse contact arcs replace rigid elbow-like rods in the two hug passages.
for ob in list(contact.objects):
    if ob.type=='CURVE' and '拥抱接触弧' in ob.name:
        side=-1 if ob.name.endswith('-1') else 1;nuo='诺一_' in ob.name
        pts=[(side*.17,0,1.10),(side*.27,.22,1.13),(side*.10,.47,1.19)] if nuo else [(side*.17,0,1.22),(side*.27,.22,1.14),(side*.10,.45,1.08)]
        ob.data.splines.clear();sp=ob.data.splines.new('BEZIER');sp.bezier_points.add(2)
        for point,co in zip(sp.bezier_points,pts):point.co=co;point.handle_left_type='AUTO';point.handle_right_type='AUTO'
        ob.data.resolution_u=10;ob.data.bevel_resolution=2
# Only the special foot-on-rim contact gets a coarse connected leg target.
data=bpy.data.curves.new('桃子_踩铃接触腿','CURVE');data.dimensions='3D';data.bevel_depth=.058;data.bevel_resolution=2
sp=data.splines.new('BEZIER');sp.bezier_points.add(2)
for point,co in zip(sp.bezier_points,[(5.84,4.60,.54),(6.03,4.70,.28),(6.25,4.81,.17)]):point.co=co;point.handle_left_type='AUTO';point.handle_right_type='AUTO'
leg=bpy.data.objects.new('桃子_踩铃_局部腿接触',data);contact.objects.link(leg);data.materials.append(bpy.data.materials['重做_身份_桃子']);leg['生成说明']='仅指示右腿抬脚踩低沿；正式完整人体只有自然两腿，不能生成第三条腿或粉色管子'
for f,v in [(1,0),(st(13)+17,0),(st(13)+18,1),(en(14),1),(en(14)+1,0),(N,0)]:leg.scale=(v,v,v);key(leg,f,('scale',))
linear(leg)
# The scratch is a flat short mark, never a protruding nose or red target sticker.
for o in contact.objects:
    if '命中位置_' in o.name:o.hide_render=True;o.hide_viewport=True
wound=bpy.data.objects['诺一_脸部轻微伤痕位置'];wound.animation_data_clear()
me=bpy.data.meshes.new('诺一_擦伤平面');me.from_pydata([(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],[],[(0,1,2,3)]);me.materials.append(bpy.data.materials['3-3轻伤位置标识']);wound.data=me
wound.location=(.060,.135,-.025);wound.rotation_euler=(0,.35,0)
for f,v in [(1,0),(st(36)+4,0),(st(36)+5,1),(N,1)]:wound.scale=(.035*v,.002*v,.006*v);key(wound,f,('scale',))
linear(wound)
# A visible floor point clear of both proxies; effect details remain in generation notes.
tear=bpy.data.objects['黑灵碎片_随泪落下_位置示意']
for f in range(st(58),en(58)+1):
    s.frame_set(f);bpy.context.view_layer.update();front=fw('桃子');right=Vector((front.y,-front.x,0));target=roots['桃子'].location+front*.15+right*.12;target.z=.015
    source=heads['桃子'].matrix_world@Vector((.03,.13,-.03));tear.location=source.lerp(target,(f-st(58))/(en(58)-st(58)));tear.scale=(.006,.006,.010);key(tear,f,('location','scale'))
linear(tear)
for i in [58,74]:
    row=R[i];cam=bpy.data.objects[row['camera']];focus=cam.data.dof.focus_object
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update()
        if i==58:
            front=fw('桃子');right=Vector((front.y,-front.x,0));t=roots['桃子'].location+front*.15+right*.12;t.z=.015;p=t+right*.65+front*.10+Vector((0,0,.20));fo=t;lens=50;ap=5.6
        else:p,t,fo,lens,ap=camera_pose(row,f)
        cam.location=p;cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();focus.location=fo;cam.data.lens=lens;cam.data.dof.aperture_fstop=ap;key(cam,f);key(focus,f,('location',))
    linear(cam);linear(focus);row['lens']=cam.data.lens;row['fstop']=cam.data.dof.aperture_fstop
s.eevee.taa_render_samples=48;s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']]
s['制作状态']='3-3最终候选v04；待完整技术核验与内部连续粗剪';s['正式效果说明']='透明钟形面与环是铃罩边界；自然手臂及表演不照搬接触弧；伤痕与碎片只锁位置时机'
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(P/'第03集_3-3_Seedance参考预演_完整_v04.blend'),relative_remap=False)
dst=P/'终版构图_v04';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for row in rows:
    f=mid(row['id']);s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(row['id'],f)));bpy.ops.render.render(write_still=True)
print('FINAL_CANDIDATE_3_3_SAVED')
