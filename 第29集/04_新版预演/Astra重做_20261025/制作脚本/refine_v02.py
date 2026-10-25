import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(Path(__file__).parent));from plan import *
s=bpy.context.scene
def key(o,f,props=('location','rotation_euler')):
 for p in props:o.keyframe_insert(p,frame=f)
def head(k):
 names={'T':'桃子','X':'欧阳雪','Y':'严诺一','J':'君子兰精灵','PAO':'炮仗花精灵','ICE':'冰箭精灵','QILIN':'冰麒麟','YOU':'幽冥精灵','XUAN':'玄舞精灵','AI':'AI精灵','SIG':'信号精灵','HOT':'热搜精灵','SHOP':'超市路人','BRIDGE':'天桥路人'}
 if k.startswith('R') and k[1:].isdigit():n='路人'+k[1:].zfill(2)
 else:n=names.get(k)
 if n:return bpy.data.objects[n+'_头部'].matrix_world.translation.copy()
 if k in ['PET_T','PET_X','PET_Y']:return bpy.data.objects[{'PET_T':'粉桃','PET_X':'冰果','PET_Y':'紫珞'}[k]+'_头部朝向'].matrix_world.translation.copy()
 if k=='C':return bpy.data.objects['苍冥夜_本轮黑雾根'].matrix_world.translation+Vector((0,0,.1))
 return None
def target(k):
 h=head(k)
 if h is not None:return h
 if k=='GROUP':return sum((head(n) for n in ['T','X','Y']),Vector())/3-Vector((0,0,.35))
 if k=='PAIR':return (head('T')+head('X'))/2-Vector((0,0,.15))
 if k=='DIGITAL':return sum((head(n) for n in ['AI','SIG','HOT']),Vector())/3
 if k=='DEFENCE':return (head('J')+head('YOU'))/2-Vector((0,0,.25))
 return Vector({'STAGE':(.2,-.7,.95),'LEFT':(-.7,-.3,1),'PETS':(.4,-3.8,1.43),'STARS':(.4,-3.8,1.6),'BLACK':(300,0,-40),'PHONE':(140,0,2),'SCREEN':(80,7.9,6),'CITY':(165,0,2),'RANK':(150,0,2)}[k])
# Close the final forehead gap with a continuous new approach, maintaining shoulder scale.
for name in ['粉桃','冰果','紫珞']:
 o=bpy.data.objects[name+'_整体移动'];samples=[]
 for f in range(290*24+1,308*24+1,3):
  s.frame_set(f);p=o.location.copy();u=max(0,min(1,((f-1)/24-290)/4));fac=1-.245*u*u*(3-2*u);p.x=.4+(p.x-.4)*fac;p.y=-3.8+(p.y+3.8)*fac;samples.append((f,p))
 for f,p in samples:o.location=p;key(o,f,('location',))
# Props enter during the blackout rather than existing through the opening fight.
for name in ['桃子','欧阳雪','严诺一']:
 r=bpy.data.objects[name+'_mic']
 for o in r.children_recursive:
  for f,hidden in [(1,True),(84*24,True),(84*24+1,False),(7392,False)]:o.hide_render=hidden;o.hide_viewport=hidden;key(o,f,('hide_render','hide_viewport'))
# The blackout is actual black, independent of the world background.
ma=bpy.data.materials.new('黑场_零发光');ma.use_nodes=True;nt=ma.node_tree;nt.nodes.clear();out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(0,0,0,1);nt.links.new(em.outputs[0],out.inputs[0])
bpy.ops.mesh.primitive_cube_add(size=1,location=(300,0,-40));black=bpy.context.object;black.name='真正黑场';black.scale=(30,.2,30);black.data.materials.append(ma)
# Regenerate coverage only. The master animation stays intact and independently editable.
col=bpy.data.collections['04_摄影覆盖']
for o in list(col.objects):bpy.data.objects.remove(o,do_unlink=True)
for m in list(s.timeline_markers):
 if m.camera:s.timeline_markers.remove(m)
shots=[]
for i,(a,b,subject,off,lens,offend,intent) in enumerate(SHOTS,1):
 d=bpy.data.cameras.new(f'CAM_{i:03d}');o=bpy.data.objects.new(f'CAM_{i:03d}_{intent[:18]}',d);col.objects.link(o)
 d.lens=lens;d.sensor_width=36;d.clip_start=.025;d.clip_end=350;d.passepartout_alpha=1
 d.dof.use_dof=subject not in ['BLACK','SCREEN','PHONE','CITY','RANK'];d.dof.aperture_fstop=5.6 if subject in ['GROUP','PAIR','STAGE','DEFENCE','DIGITAL','PETS','LEFT'] else 3.2
 focus=bpy.data.objects.new(f'FOCUS_{i:03d}',None);col.objects.link(focus);d.dof.focus_object=focus
 o['视角']=subject;o['运动停留动机']=intent
 for f in sorted(set([round(a*24)+1,round(b*24)]+list(range(round(a*24)+1,round(b*24)+1,6)))):
  s.frame_set(f);t=(f-1)/24;u=max(0,min(1,(t-a)/(b-a)));u=u*u*(3-2*u);tar=target(subject)
  if subject=='STARS':tar.z+=u*2.8
  ofs=Vector(off).lerp(Vector(offend),u);o.location=tar+ofs;o.rotation_euler=(tar-o.location).to_track_quat('-Z','Y').to_euler();focus.location=tar;key(o,f);key(focus,f,('location',))
 m=s.timeline_markers.new(f'{i:03d} {intent[:18]}',frame=round(a*24)+1);m.camera=o
 shots.append({'镜号':f'{i:03d}','开始秒':a,'结束秒':b,'起帧':round(a*24)+1,'止帧':round(b*24),'相机':o.name,'焦段':lens,'光圈':d.dof.aperture_fstop,'主体':subject,'视角与动机':intent})
 s.camera=o
for scr in ['公众幕墙','手机插入','AI监看插入']:
 r=bpy.data.objects[scr]
 for j,o in enumerate(r.children):
  if '匿名头像' not in o.name and '舞台服体' not in o.name and '虚拟舞姿' not in o.name:continue
  base=o.location.copy()
  for f in range(94*24+1,7393,12):
   t=(f-1)/24;u=(t-94)%2;o.location=base+Vector((.02*math.sin(t*math.pi),0,.02*math.sin(t*math.tau)))
   key(o,f,('location',))
for act in bpy.data.actions:
 for slot in act.slots:
  for layer in act.layers:
   for strip in layer.strips:
    bag=strip.channelbag(slot)
    if bag:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='CONSTANT' if fc.data_path in ['hide_render','hide_viewport'] else 'LINEAR'
s.frame_set(1);s.camera=bpy.data.objects[shots[0]['相机']];s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=32
s['状态']='v02_待图像审核'
(ROOT/'镜头表_v02.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf8')
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'第29集_Astra预演_v02.blend'))
print('V02',len(shots),flush=True)
