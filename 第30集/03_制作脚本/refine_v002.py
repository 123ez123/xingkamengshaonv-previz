import bpy,math,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];SC=None
def key(o,t,attr,v):setattr(o,attr,v);o.keyframe_insert(data_path=attr,frame=round(t*24)+1)
def channels(o):
 if not o.animation_data or not o.animation_data.action:return []
 return [f for l in o.animation_data.action.layers for s in l.strips for bag in s.channelbags for f in bag.fcurves]
def wipe_after(o,attrs,t):
 for f in channels(o):
  if f.data_path in attrs:
   for i in range(len(f.keyframe_points)-1,-1,-1):
    if f.keyframe_points[i].co.x>=round(t*24)+1:f.keyframe_points.remove(f.keyframe_points[i],fast=True)
def root(name):return next(o for o in SC.objects if o.name.split('.')[0]==name+'_ROOT')
def head(name):return next(o for o in SC.objects if o.name.split('.')[0]==name+'_目光')
def pose(name,seq):
 o=root(name);wipe_after(o,['location','rotation_euler'],82)
 for t,p,a in seq:key(o,t,'location',p);key(o,t,'rotation_euler',(0,0,a))
def cam(code):return next(o for o in SC.objects if o.type=='CAMERA' and o.name.startswith('CAM_'+code+'_'))
def target(name,t):SC.frame_set(round(t*24)+1);bpy.context.view_layer.update();return head(name).matrix_world.translation.copy()
def setcam(code,a,b,poses,lens=None):
 c=cam(code);c.animation_data_clear()
 for t,p,q in poses:
  key(c,t,'location',p);key(c,t,'rotation_euler',(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
 if lens:c.data.lens=lens
 return c
def follow(code,a,b,name,lens=75,dist=3,side=.32,push=0,frontangle=None):
 c=cam(code);c.animation_data_clear();c.data.lens=lens;c.data.dof.use_dof=False
 for f in range(round(a*24)+1,round(b*24),3):
  t=(f-1)/24;SC.frame_set(f);bpy.context.view_layer.update();q=head(name).matrix_world.translation.copy();rot=root(name).rotation_euler.z if frontangle is None else frontangle
  forward=Vector((math.sin(rot),-math.cos(rot),0));right=Vector((math.cos(rot),math.sin(rot),0));p=q+forward*(dist-push*(t-a)/(b-a))+right*side+Vector((0,0,.035))
  key(c,t,'location',p);key(c,t,'rotation_euler',(q-p).to_track_quat('-Z','Y').to_euler())
 return c
SC=bpy.data.scenes['30-1_精灵世界'];bpy.context.window.scene=SC
# Close eyes at listening and blessing, add simple ears to match required ear reaction.
for name in ['精灵A','精灵B','精灵C']:
 h=head(name)
 for side in [-1,1]:
  bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.06,radius2=0,depth=.18)
  o=bpy.context.object;o.name=name+'_耳向';o.parent=h;o.location=(side*.17,0,0);o.rotation_euler=(0,side*math.pi/2,0);o.data.materials.append(bpy.data.materials[{'精灵A':'精灵A','精灵B':'精灵B','精灵C':'精灵C_缺图'}[name]])
  for t,z in [(0,0),(4,0),(4.25,side*.3),(4.5,-side*.2),(5,0)]:key(o,t,'rotation_euler',(0,side*math.pi/2,z))
 for o in SC.objects:
  if o.parent==h and '_眼' in o.name:
   base=o.scale.copy()
   for t,ratio in [(0,1),(5,1),(5.2,.12),(6.3,.12),(6.5,1),(31,1),(32,.1),(42,.1)]:key(o,t,'scale',(base.x,base.y,base.z*ratio))
# Hold smile long enough before motivated tilt, instead of rotating throughout line.
q=target('森木宇',36)
setcam('01_09',36,42,[(36,(-2,-.4,2),q),(38.3,(-2,-.4,2),q),(39,(-1,-1,3),(0,3,5)),(41.95,(0,-3,4),(9,3,8))])
SC=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=SC
homes=[(-1.25,-4.8,0),(0,-5.3,0),(1.25,-4.8,0)]
final=[(3,-7.2,0),(2.8,-8.4,0),(4.6,-8.5,0)];angles=[]
for i,name in enumerate(['桃子','欧阳雪','严诺一']):
 p=final[i];a=math.atan2(6.6-p[0],-( -5.8-p[1]));angles.append(a)
 pose(name,[(82,homes[i],math.pi),(86,p,a),(103,p,a),(108,p,a),(144,p,a),(150,p,a),(156,p,a),(158,p,(i-1)*-.45),(160,(3.15+i*.7,-7.7,0),0),(165,(3.15+i*.7,-7.7,0),0)])
 # More specific decision/response head turns, through dialogue clauses.
 h=head(name)
 if i==0:
  for t,z,pitch in [(33,0,0),(34,-.25,0),(35,.22,0),(36,0,-.04),(78,0,0),(79,-.4,.06),(81,-.4,.06),(87,0,.12),(91,0,.16),(96,-.05,.22),(101,0,.16),(103,0,.16),(105,-.35,.08),(108,0,.08),(130,0,.08),(132,0,0),(143,-.12,0),(157,-.3,0),(158,-.3,0),(160,0,.1)]:key(h,t,'rotation_euler',(pitch,0,z))
 elif i==1:
  for t,z,pitch in [(33,0,0),(35,.4,0),(37,.25,0),(39,0,-.02),(112,-.18,.05),(114,0,.03),(116,0,-.04),(119,0,0),(143,-.15,0),(157,-.3,0),(160,0,.1)]:key(h,t,'rotation_euler',(pitch,0,z))
 else:
  for t,z,pitch in [(33,0,0),(35,-.35,0),(37,0,0),(39,-.3,0),(119,0,.04),(124,0,-.02),(129,0,0),(143,.1,0),(157,.3,0),(160,0,.1)]:key(h,t,'rotation_euler',(pitch,0,z))
 # Move upgrade halo down to waist so neck/face is uncluttered.
 for o in SC.objects:
  if o.parent==root(name) and '升级光环' in o.name:o.location.z=-.48
# Mentor turns and settles before delivering the light final line.
pose('森木宇',[(82,(7,-8,0),-1.15),(86,(6.6,-5.8,0),-.95),(144,(6.6,-5.8,0),-.95),(145,(6.6,-5.8,0),-.65),(149.7,(-5,-21,0),-.65),(150,(-5,-21,0),-.65),(150.5,(-5,-21,0),2.1),(156,(-5,-21,0),2.1),(157,(-5,-21,0),-.6),(160,(-7,-24.5,0),-.6),(165,(-9,-27,0),-.6)])
# Shoulder locations follow owner's actual rotation; pets never cross the forehead.
for i,name in enumerate(['粉桃','冰果','紫珞']):
 p=root(name);p.animation_data_clear();g=root(['桃子','欧阳雪','严诺一'][i])
 for f in range(1,3841,4):
  SC.frame_set(f);bpy.context.view_layer.update();rot=g.rotation_euler.z;right=Vector((math.cos(rot),math.sin(rot),0));q=g.location+right*.3+Vector((0,0,1.38));key(p,(f-1)/24,'location',q);key(p,(f-1)/24,'rotation_euler',(0,0,rot))
 q=Vector((3.15+i*.7,-7.7,0))
 for t,off in [(160,(.32,0,1.38)),(160.25,(.23,-.2,1.65)),(160.7,(.07,-.32,1.04)),(161,(.07,-.32,1.04)),(165,(.07,-.32,1.04))]:key(p,t,'location',q+Vector(off));key(p,t,'rotation_euler',(0,0,0))
# Suppress duplicate bypass proxy and remove front-of-face smoke loops.
coils=[o for o in SC.objects if o.name.startswith('缠身黑雾')]
for i,o in enumerate(coils):
 if i>=2:o.hide_render=True;o.hide_viewport=True
 else:
  o.data.bevel_depth=.026
  for sp in o.data.splines:
   for p in sp.points:p.co.z*=.49
mist=[o for o in SC.objects if o.name.startswith('首次散雾绕困')]
if len(mist)>1:mist[1].hide_render=True;mist[1].hide_viewport=True
# Rebuild skill splines from low forward hand point, off principal face.
guardnames=['炮仗花精灵','君子兰精灵','冰箭精灵','冰麒麟','幽冥精灵','玄舞精灵']
SC.frame_set(1)
for n in guardnames:
 r=root(n);p=r.location.copy()
 for o in SC.objects:
  if o.name.startswith(n+'_ROOT_祝福技能'):
   for sp in o.data.splines:
    pts=[(p.x+.43,p.y+.5,1.02),(p.x*.6+.3,3.2,1.75),(0,4.2,2.6)]
    for co,q in zip(sp.points,pts):co.co=(*q,1)
   o.data.bevel_depth=.045
# Close side of skill action; no co-performer between lens and speaking face.
for code,a,b,n in [('02_22',58,60,'冰麒麟'),('02_23',60,62,'冰箭精灵'),('02_24',62,64,'君子兰精灵'),('02_25',64,66,'炮仗花精灵')]:follow(code,a,b,n,75,2.9,-.28)
follow('02_21',52,58,'苍冥夜',65,3.5,.5)
# OTS-free emotional closeups, each to its actual actor.
for code,a,b,n,lens,dist in [('02_31',87,103,'桃子',75,3),('02_34',112,119,'欧阳雪',75,3),('02_35',119,130,'严诺一',75,3)]:follow(code,a,b,n,lens,dist,.05,push=.1)
for code,a,b in [('02_33',107,112),('02_36',130,144)]:
 q=target('森木宇',a);setcam(code,a,b,[(a,(7,-9.25,1.62),q),(b-.05,(7,-9.1,1.62),q)],75)
# Clear view of all three presented bracelets and their owners in a shallow fan.
setcam('02_32',103,107,[(103,(6.3,-3.4,1.8),(3.5,-7.9,1.05)),(106.95,(6.3,-3.4,1.8),(3.5,-7.9,1.05))],50)
setcam('02_30',82,87,[(82,(9,-11,1.7),(0,-5,1.2)),(86.95,(9,-11,1.7),(3.5,-7.3,1.2))],35)
setcam('02_37',144,150,[(144,(9,-12,2.1),(6.6,-5.8,1.4)),(149.95,(5,-16,2.1),(-5,-21,1.4))],35)
follow('02_38',150,156,'森木宇',75,3.4,-.15,frontangle=2.1)
setcam('02_39',156,159,[(156,(7.6,-12,1.65),(3.6,-7.9,1.3)),(158.95,(7.6,-12,1.65),(3.6,-7.9,1.3))],50)
setcam('02_40',159,165,[(159,(6.2,-11.8,1.65),(3.9,-7.7,1.15)),(164.95,(5.8,-11.4,1.6),(3.9,-7.7,1.1))],50)
# Hands connect at adjacent positions, rather than parallel independent arm lifts.
for i,n in enumerate(['桃子','欧阳雪','严诺一']):
 for side in [-1,1]:
  o=SC.objects[n+('_左臂' if side<0 else '_右臂')]
  for t,p,r in [(158,0,0),(159,-.6,side*.4),(160.8,-1.25,side*.1),(165,-1.25,side*.1)]:key(o,t,'rotation_euler',(p,r,0))
# Clear all unnecessary background intrusions in closeups by opting out of DOF ambiguity.
for s in bpy.data.scenes:
 for o in s.objects:
  for f in channels(o):
   for p in f.keyframe_points:
    p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
 s.frame_set(1)
bpy.context.window.scene=SC
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v002.blend'))
print('Refinement saved v002')


