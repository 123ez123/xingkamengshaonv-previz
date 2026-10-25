import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
def find(n):return next(o for o in s.objects if o.name.split('.')[0]==n)
def curves(o):
 if not o.animation_data or not o.animation_data.action:return []
 return [f for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for f in b.fcurves]
def wipe(o,t,attr):
 for f in curves(o):
  if f.data_path==attr:
   for i in range(len(f.keyframe_points)-1,-1,-1):
    if f.keyframe_points[i].co.x>=round(t*24)+1:f.keyframe_points.remove(f.keyframe_points[i],fast=True)
def key(o,t,a,v):setattr(o,a,v);o.keyframe_insert(data_path=a,frame=round(t*24)+1)
def aim(c,t,p,q):key(c,t,'location',p);key(c,t,'rotation_euler',(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
for code,a,b in [('02_33',107,112),('02_36',130,144)]:
 c=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM_'+code+'_'));c.animation_data_clear();s.frame_set(round(a*24)+1);bpy.context.view_layer.update();q=find('森木宇_目光').matrix_world.translation.copy();c.data.lens=65
 aim(c,a,(4.7,-7.6,1.62),q);aim(c,b-.05,(4.8,-7.5,1.62),q)
# Keep final positions ordered so no one passes through a partner.
positions=[(3.5,-7.2,0),(2.7,-7.2,0),(4.3,-7.2,0)]
for i,n in enumerate(['桃子','欧阳雪','严诺一']):
 o=find(n+'_ROOT');wipe(o,158,'location')
 for t,p in [(158,[(3,-7.2,0),(2.8,-8.4,0),(4.6,-8.5,0)][i]),(160,positions[i]),(165,positions[i])]:key(o,t,'location',p)
 # Shared hand contact lies below the emotional face and chest pet.
 for side in [-1,1]:
  arm=find(n+('_左臂' if side<0 else '_右臂'));inside=(i==0 or (i==1 and side==1) or (i==2 and side==-1));wipe(arm,158,'rotation_euler')
  for t,rot in [(158,tuple(arm.rotation_euler)),(160,(0,-side*.44,0) if inside else (-1.1,side*.12,0)),(165,(0,-side*.44,0) if inside else (-1.1,side*.12,0))]:key(arm,t,'rotation_euler',rot)
  key(arm,158,'scale',(1,1,1));key(arm,160,'scale',(1,1,.75 if inside else 1));key(arm,165,'scale',(1,1,.75 if inside else 1))
for i,n in enumerate(['粉桃','冰果','紫珞']):
 o=find(n+'_ROOT');wipe(o,158,'location');g=find(['桃子','欧阳雪','严诺一'][i]+'_ROOT')
 for t in [158,159,160]:
  s.frame_set(round(t*24)+1);bpy.context.view_layer.update();rot=g.rotation_euler.z;right=Vector((math.cos(rot),math.sin(rot),0));key(o,t,'location',g.location+right*.3+Vector((0,0,1.38)))
 q=Vector(positions[i])
 for t,off in [(160.25,(.2,-.2,1.65)),(160.7,(0,-.28,1.02)),(161,(0,-.28,1.02)),(165,(0,-.28,1.02))]:key(o,t,'location',q+Vector(off))
# Necessary sword contact is attached to moving coarse arms.
for i,side in enumerate([-1,1]):
 sword=next(o for o in s.objects if o.name.startswith('君子兰_双剑'+str(side)));sword.parent=find('君子兰精灵'+('_左臂' if side<0 else '_右臂'));sword.location=(0,-.02,-.58);sword.rotation_euler=(0,0,0);sword.scale=(.022,.022,.28)
 arm=sword.parent
 for t,p in [(61.8,-.8),(62.2,-1),(62.45,-2.1),(62.65,-2.1),(63.1,-1.65),(63.55,-1.1),(64,-.6)]:key(arm,t,'rotation_euler',(p,side*.12,0))
# Short impact translation contains no long ease during burst frames.
enemy=find('苍冥夜_ROOT')
for f in curves(enemy):
 if f.data_path=='location':
  for p in f.keyframe_points:
   if any(a*24+1<=p.co.x<=b*24+1 for a,b in [(6.7,7.37),(16.6,17.22),(57.5,58)]):p.interpolation='LINEAR'
for ss in bpy.data.scenes:
 for o in ss.objects:
  for f in curves(o):
   for p in f.keyframe_points:p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
 ss.frame_set(1)
# Set a clean starting camera and embed explicit limitations.
bpy.context.window.scene=s;s.frame_set(1)
bpy.data.texts['从这里开始_审核说明'].write('\n当前交付 v003：修正近景遮挡、战后扇形队形、技能避脸、师父回头构图及结尾接触。不要运行旧版build脚本覆盖手改。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v003.blend'))
# refresh the actual lens values after fixes
shots=json.loads((R/'00_项目交接/镜头清单.json').read_text(encoding='utf-8'))
for sh in shots:
 ss=bpy.data.scenes[sh['场']];sh['焦段']=ss.objects[sh['相机']].data.lens
(R/'00_项目交接/镜头清单.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_SAVED')
