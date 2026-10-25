import bpy, os
from mathutils import Vector
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=bpy.context.scene;c=s.camera
def smooth(a,b,x):
 u=max(0,min(1,(x-a)/(b-a)));return u*u*(3-2*u)
def knots(t,values):
 if t<=values[0][0]:return values[0][1]
 for (a,v),(b,w) in zip(values,values[1:]):
  if t<=b:return v+(w-v)*smooth(a,b,t)
 return values[-1][1]
old=[(27,-10),(28.3,-11),(30,-12)];new=[(27,-10),(28.3,-13),(30,-17)]
targetkeys=[(27,(.6,-3.5,.95)),(28.3,(.8,-6,.9)),(30,(1,-10,.8))]
for f in range(649,721):
 s.frame_set(f);t=(f-1)/24
 c.location.x+=knots(t,new)-knots(t,old)
 target=bpy.data.objects['RED_位移控制'].location+Vector([knots(t,[(q[0],q[1][i]) for q in targetkeys]) for i in range(3)])
 q=(target-c.location).to_track_quat('-Z','Y')
 if c.rotation_quaternion.dot(q)<0:q.negate()
 c.rotation_quaternion=q;c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1)
s['最新版本']='v03：结尾放宽构图，保留两车胜负关系。'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'摩托竞速_30秒_一镜到底_v03.blend'))
s.render.resolution_percentage=60
for f in [649,665,673,697,720]:
 s.frame_set(f);s.render.filepath=os.path.join(root,'审核',f'frame_{f:04d}.png');bpy.ops.render.render(write_still=True)
