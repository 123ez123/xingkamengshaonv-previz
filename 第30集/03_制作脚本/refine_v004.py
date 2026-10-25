import bpy,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
def find(n):return next(o for o in s.objects if o.name.split('.')[0]==n)
def curves(o):return [f for l in o.animation_data.action.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves] if o.animation_data and o.animation_data.action else []
def key(o,t,a,v):setattr(o,a,v);o.keyframe_insert(data_path=a,frame=round(t*24)+1)
o=find('森木宇_ROOT')
for f in curves(o):
 if f.data_path in ['location','rotation_euler']:
  for i in range(len(f.keyframe_points)-1,-1,-1):
   if f.keyframe_points[i].co.x>=144*24+1:f.keyframe_points.remove(f.keyframe_points[i],fast=True)
for t,p,a in [(144,(6.6,-5.8,0),-.65),(144.5,(6.6,-5.8,0),-.65),(149.7,(1,-13,0),-.65),(150,(1,-13,0),-.65),(150.5,(1,-13,0),2.7),(156,(1,-13,0),2.7),(157,(1,-13,0),-.35),(160,(0,-17,0),-.35),(165,(-1,-20,0),-.35)]:key(o,t,'location',p);key(o,t,'rotation_euler',(0,0,a))
for i,p in enumerate([(-2,-15,1.6),(2,-15,1.6)]):[ob for ob in s.objects if ob.name.startswith('出口门柱')][i].location=p
for code,poses,lens in [('02_37',[(144,(9,-12,2.1),(6.6,-5.8,1.5)),(149.95,(5,-15.5,2),(1,-13,1.5))],35),('02_38',[(150,(2.45,-9.92,1.58),(1,-13,1.55)),(155.95,(2.45,-9.92,1.58),(1,-13,1.55))],75)]:
 c=next(ob for ob in s.objects if ob.type=='CAMERA' and ob.name.startswith('CAM_'+code+'_'));c.animation_data_clear();c.data.lens=lens
 for t,p,q in poses:key(c,t,'location',p);key(c,t,'rotation_euler',(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler())
# Different directional reactions to the defenders' staggered hits.
body=find('苍冥夜_重心')
for t,p,r in [(57,0,0),(58.2,.2,0),(59,0,0),(60.2,.08,-.12),(61,0,0),(62.5,.12,.16),(63.4,0,.03),(64.2,.12,-.08),(64.5,.02,.08),(65,.1,-.05),(65.5,0,0),(66.3,.12,.1),(67,.06,-.1),(69,0,0),(74,0,0),(75,.22,0)]:key(body,t,'rotation_euler',(p,r,0))
for ss in bpy.data.scenes:
 for ob in ss.objects:
  for f in curves(ob):
   for p in f.keyframe_points:p.handle_left_type='AUTO_CLAMPED';p.handle_right_type='AUTO_CLAMPED'
 ss.frame_set(1)
bpy.context.window.scene=s
bpy.data.texts['从这里开始_审核说明'].write('\n最终交付v004：出口改在本场演区南侧较近的门；师父离开路径约9.1m/5.2s，避免滑行成小跑。补充敌人在不同命中节点的重心反应。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v004.blend'))
