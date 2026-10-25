import bpy,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
maps=json.loads((R/'05_内部审核/v010_时间重排.json').read_text(encoding='utf-8'))['maps']
def mapped(scene,t):
 x=t*24+1;k=maps[scene]
 for (a,b),(aa,bb) in zip(k,k[1:]):
  if x<=aa:return b+(x-a)*(bb-b)/(aa-a)
 return k[-1][1]
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;o=next(o for o in s.objects if o.name.split('.')[0]=='森木宇_ROOT')
start,end=mapped(s.name,86),mapped(s.name,144)
for l in o.animation_data.action.layers:
 for st in l.strips:
  for bag in st.channelbags:
   for f in bag.fcurves:
    if f.data_path=='rotation_euler' and f.array_index==2:
     for i in range(len(f.keyframe_points)-1,-1,-1):
      if start<=f.keyframe_points[i].co.x<=end:f.keyframe_points.remove(f.keyframe_points[i],fast=True)
o.rotation_euler.z=-.95
for f in [start,end]:o.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
s=bpy.data.scenes['30-1_精灵世界'];guide=next(o for o in s.objects if o.name.startswith('森木宇绿光引向右方'));guide.data.splines[0].points[0].co=(-3.82,3.0,1.58,1)
for s in bpy.data.scenes:s.frame_set(1)
bpy.context.window.scene=bpy.data.scenes['30-2_操场夜']
bpy.data.texts['v010_节奏修改说明'].write('\nv011实画复查：修复旧版退场关键帧对对白段的提前转身插值；师父听完对话后才转身。绿光起点改到举起的手外侧，避免横过主脸。\n')
bpy.ops.wm.save_as_mainfile(filepath=str(R/'04_新版预演/E30_30-1_30-2_v011.blend'))
(R/'00_项目交接/镜头清单_v011.json').write_text((R/'00_项目交接/镜头清单_v010.json').read_text(encoding='utf-8'),encoding='utf-8')
