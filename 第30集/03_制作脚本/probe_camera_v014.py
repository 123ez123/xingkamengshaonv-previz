import bpy,math
from mathutils import Vector
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s
h=s.objects['桃子_目光'];root=s.objects['桃子_ROOT'];eyes=[o for o in s.objects if o.parent==h and '_眼' in o.name]
for angle in range(-75,76,15):
 fail=0;cosmin=1
 for f in range(263,283):
  s.frame_set(f);bpy.context.view_layer.update();q=h.matrix_world.translation;front=(h.matrix_world.to_3x3()@Vector((0,-1,0))).normalized();a=math.radians(angle);off=Vector((math.sin(a)*3.5,math.cos(a)*3.5,.15));p=q+off;cosmin=min(cosmin,front.dot(off.normalized()));dg=bpy.context.evaluated_depsgraph_get()
  for e in eyes:
   v=e.matrix_world.translation-p;hit=s.ray_cast(dg,p,v.normalized(),distance=v.length-.025)
   if hit[0]:
    ob=hit[4]
    while ob and ob!=root:ob=ob.parent
    if ob!=root:fail+=1
 print('CANDIDATE',angle,fail,round(cosmin,2))
