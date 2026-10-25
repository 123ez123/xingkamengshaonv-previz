import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
def find(n):return next(o for o in s.objects if o.name.split('.')[0]==n)
def curves(o):return [f for l in o.animation_data.action.layers for st in l.strips for b in st.channelbags for f in b.fcurves]
def key(o,t,a,v):setattr(o,a,v);o.keyframe_insert(data_path=a,frame=round(t*24)+1)
o=find('森木宇_ROOT')
for f in curves(o):
 if f.data_path in ['location','rotation_euler']:
  for i in range(len(f.keyframe_points)-1,-1,-1):
   if f.keyframe_points[i].co.x>=144*24+1:f.keyframe_points.remove(f.keyframe_points[i],fast=True)
for t,p,a in [(144,(6.6,-5.8,0),0),(144.5,(6.6,-5.8,0),0),(147.5,(7,-11,0),-.65),(149.7,(5,-13.5,0),-.65),(150,(5,-13.5,0),-.65),(150.5,(5,-13.5,0),-2.9),(156,(5,-13.5,0),-2.9),(157,(5,-13.5,0),0),(160,(5,-17,0),0),(165,(5,-20,0),0)]:key(o,t,'location',p);key(o,t,'rotation_euler',(0,0,a))
for i,p in enumerate([(3,-15,1.6),(7,-15,1.6)]):[ob for ob in s.objects if ob.name.startswith('出口门柱')][i].location=p
for code,poses,lens in [('02_37',[(144,(9,-12,2.1),(6.6,-5.8,1.5)),(147.5,(10,-14,2),(7,-11,1.5)),(149.95,(9,-16,2),(5,-13.5,1.5))],35),('02_38',[(150,(4.2,-10.2,1.58),(5,-13.5,1.55)),(155.95,(4.2,-10.2,1.58),(5,-13.5,1.55))],75)]:
 c=next(ob for ob in s.objects if ob.type=='CAMERA' and ob.name.startswith('CAM_'+code+'_'));c.animation_data_clear();c.data.lens=lens
 for t,p,q in poses:key(c,t,'location',p);key(c,t,'rotation_euler',(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
for f in curves(o):
 for p in f.keyframe_points:p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
s.frame_set(1);bpy.data.texts['从这里开始_审核说明'].write('\n当前交付v007：师父147.5秒先到三人外侧(7,-11)，再至南侧出口(5,-13.5)，避免离开时穿过严诺一。其余继承v006。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v007.blend'))
