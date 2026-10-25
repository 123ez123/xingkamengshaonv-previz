import bpy,math
from mathutils import Vector
s=bpy.data.scenes['30-2_操场夜'];bpy.context.window.scene=s;h=s.objects['桃子_目光'];root=s.objects['桃子_ROOT'];eyes=[o for o in s.objects if o.parent==h and '_眼' in o.name]
for dist in [1.3,1.8,2.3,2.8]:
 for z in [.08,.35,.65]:
  fail=0
  for f in range(263,283):
   s.frame_set(f);bpy.context.view_layer.update();q=h.matrix_world.translation;p=q+Vector((-.3*dist,.954*dist,z));dg=bpy.context.evaluated_depsgraph_get()
   for e in eyes:
    v=e.matrix_world.translation-p;hit=s.ray_cast(dg,p,v.normalized(),distance=v.length-.025)
    if hit[0]:
     ob=hit[4]
     while ob and ob!=root:ob=ob.parent
     if ob!=root:fail+=1
  print('CANDIDATE',dist,z,fail)
