import bpy,os,json,math
from mathutils import Vector,Quaternion
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(root,'审核','v04')
s=bpy.context.scene
shots=json.load(open(os.path.join(out,'镜头表.json'),encoding='utf-8'))
for idx in [5,6,8,13]:
 q=shots[idx-1];cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(f'CAM_{idx:02}_') and o.name!='CAM_01_红车危机_持续蓄力_一镜到底')
 cam.data.lens={5:20,6:20,8:21,13:25}[idx];q['lens_mm']=cam.data.lens
 prev=None
 for f in range(q['start_frame'],q['end_frame']+1):
  s.frame_set(f);t=(f-1)/24;u=(f-q['start_frame'])/(q['end_frame']-q['start_frame']);e=u*u*(3-2*u)
  r=bpy.data.objects['RED_位移控制'].location.copy();b=bpy.data.objects['BLUE_位移控制'].location.copy();mid=(r+b)/2
  if idx==5:
   loc=mid+Vector((-.15,-6,3.7)).lerp(Vector((0,-2.2,.82)),e);target=mid+Vector((0,4.7,1.2));bank=math.radians(8)*math.sin(u*math.pi)
  elif idx==6:
   loc=Vector((-5.56,r.y-1.7,.22));target=Vector((-5.15,r.y+3.0,.50));bank=math.radians(-2)
  elif idx==8:
   loc=Vector((-5.55,r.y-1.8,.30));target=r+Vector((.15,.1,.8));bank=0
  else:
   loc=Vector((-5.50,r.y-10-6*e,.32+.15*e));target=mid+Vector((0,.3,.85));bank=0
  cam.location=loc;rot=(target-loc).to_track_quat('-Z','Y')@Quaternion((0,0,1),bank)
  if prev and prev.dot(rot)<0:rot.negate()
  prev=rot.copy();cam.rotation_quaternion=rot;cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
 if idx==6:q['intent']='护栏与红车之间的贴地窄缝，前景墙面及红车车轮夹住画面'
 if idx==8:q['intent']='赛道内侧低位侧后跟拍，完整读出红车倾斜回正，离开路肩'
 if idx==13:q['intent']='赛道内侧低位侧后跟拍，两车与终点线同框，红车先过线'
 cam['拍摄意图']=q['intent']
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'摩托竞速_30秒_多镜头_v04.blend'))
with open(os.path.join(out,'镜头表.json'),'w',encoding='utf-8') as h:json.dump(shots,h,ensure_ascii=False,indent=2)
s.render.resolution_percentage=50
for q in shots:
 if q['shot'] not in [5,6,8,13]:continue
 for suffix,f in [('a',q['start_frame']),('b',(q['start_frame']+q['end_frame'])//2),('c',q['end_frame'])]:
  s.frame_set(f);s.render.filepath=os.path.join(out,f"shot_{q['shot']:02d}_{suffix}_{f:04d}.png");bpy.ops.render.render(write_still=True)
for f in [661,665,669,673]:
 s.frame_set(f);s.render.filepath=os.path.join(out,f'finish_{f}.png');bpy.ops.render.render(write_still=True)
