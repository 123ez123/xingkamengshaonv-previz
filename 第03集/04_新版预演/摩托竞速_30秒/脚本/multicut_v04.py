import bpy, math, os, json
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'审核','v04');os.makedirs(OUT,exist_ok=True)
s=bpy.context.scene
def smooth(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def knot(t,k):
 if t<=k[0][0]:return k[0][1]
 for (a,v),(b,w) in zip(k,k[1:]):
  if t<=b:return v+(w-v)*smooth(a,b,t)
 return k[-1][1]
def base(t):return 54*t+.13*t*t
def pos(t):
 xr=knot(t,[(0,-1.25),(3,-1.15),(5,-1.8),(9,-3.4),(12,-4.65),(14,-4.8),(16,-4.25),(19,-1.3),(21,-.9),(23,-1.3),(26,-1.8),(30,-1.4)])
 xb=knot(t,[(0,1.2),(3,1.05),(5,.3),(9,-1.8),(12,-3.25),(14,-3.4),(16,-2.7),(19,.4),(21,.5),(23,.3),(26,.6),(30,.8)])
 lead=knot(t,[(0,.1),(3,-.35),(5,.5),(9,1.5),(12,2.4),(15,2.8),(18,3.2),(22,2.2),(24,1),(30,.8)])
 return Vector((xr,base(t)+.45*max(0,t-23)**2,0)),Vector((xb,base(t)+lead,0))
roots=[bpy.data.objects[n+'_位移控制'] for n in ['RED','BLUE']]
leans=[bpy.data.objects[n+'_车身倾斜'] for n in ['RED','BLUE']]
for f in range(1,721):
 t=(f-1)/24
 for i,n in enumerate(['RED','BLUE']):
  p=pos(t)[i];p0=pos(max(0,t-.025))[i];p1=pos(t+.025)[i]
  root=roots[i];root.location=p;root.rotation_euler.z=-math.atan2(p1.x-p0.x,p1.y-p0.y)
  root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_euler',frame=f)
  roll=knot(t,[(0,0),(3,.055),(5,-.075),(9,-.11),(12,-.04),(13.5,-.09),(15,.08),(17,.13),(19,.05),(21,-.07),(23,-.05),(25,0),(30,0)])
  wobble=.08*math.sin((t-12.8)*7)*math.exp(-((t-13.8)/.7)**2)
  leans[i].rotation_euler.y=(roll+wobble)*(1 if i==0 else .65);leans[i].keyframe_insert('rotation_euler',frame=f)
  for ob in bpy.data.objects:
   if ob.name.startswith(n+'_轮轴'):
    ob.rotation_euler.x=-p.y/.35;ob.keyframe_insert('rotation_euler',frame=f)
  head=bpy.data.objects[n+'_头盔朝向']
  head.rotation_euler.z=(-.52 if i==0 else .32)*smooth(7.5,8.2,t)*(1-smooth(9,9.6,t))
  head.keyframe_insert('rotation_euler',frame=f)

# Keep v03 camera and its original binding in an inactive scene for reference.
oldcam=s.camera
archive=bpy.data.scenes.new('参考_旧长镜头_相机标记')
archive.collection.objects.link(oldcam)
for marker in s.timeline_markers:
 if marker.camera:
  m=archive.timeline_markers.new(marker.name,frame=marker.frame);m.camera=marker.camera
archive.camera=oldcam
for marker in list(s.timeline_markers):
 if marker.camera:s.timeline_markers.remove(marker)
col=bpy.data.collections.new('05_多镜头摄影_v04');s.collection.children.link(col)
shots=[
 (0,3,'穿越机俯冲追入',22,'红车','从后上方俯冲到贴地侧后，建立两车并跑与高速'),
 (3,5,'贴地前轮抢位',24,'红车','0.18米机位跟前轮，路面快速擦过，读出抢位'),
 (5,7.5,'红车肩后看对手',25,'红车','肩后近跟，看蓝车向前压过，制造追赶压力'),
 (7.5,10,'低位双车迎面',32,'红车','低位正面偏左，压缩两车距离，蓝车领先'),
 (10,12.5,'穿越机钻入车缝',20,'红车','由两车后上方俯冲钻入间隙，向前看窄通道'),
 (12.5,14,'贴地护栏险距',23,'红车','在护栏与红车之间看前轮，读出危险余量'),
 (14,16,'车手受压反应',38,'红车','前侧近景看头盔和肩部，短暂摆动后稳住'),
 (16,18.5,'低位车身修正',25,'红车','低侧跟拍车身倾斜回正，离开路肩'),
 (18.5,21,'穿越机看突围线',24,'红车','从上方斜后压低，看红车转向空隙及蓝车领先'),
 (21,23.5,'压低身体最后蓄力',42,'红车','近距离前侧压进，收肩伏低，蓄力后释放'),
 (23.5,25,'贴地轮胎爆发',22,'红车','0.18米低位随前轮，红车加速追上对手'),
 (25,26.5,'穿越机冲出拉升',23,'红车','低位侧后急追后拉升，将领先关系揭示出来'),
 (26.5,28.25,'低角度红车冲线',25,'红车','低位侧拍，两车与棋盘终点线同框，红车先过线'),
 (28.25,30,'高位揭示胜负',24,'红车','短暂高位回收，保留两车差距，完成情绪释放'),
]
cams=[];report=[]
def mix(a,b,u):return Vector(a).lerp(Vector(b),u)
prev_q={}
for idx,(start,end,name,lens,pov,intent) in enumerate(shots,1):
 data=bpy.data.cameras.new('LENS_'+str(idx));cam=bpy.data.objects.new(f'CAM_{idx:02}_{name}',data);col.objects.link(cam)
 data.lens=lens;data.sensor_width=36;data.clip_start=.045;data.clip_end=3500;data.passepartout_alpha=1;data.dof.use_dof=False
 cam.rotation_mode='QUATERNION';cam['视角']=pov;cam['拍摄意图']=intent
 first=round(start*24)+1;last=round(end*24)
 m=s.timeline_markers.new(f'{idx:02}_{name}',frame=first);m.camera=cam
 cams.append(cam)
 for f in range(first,last+1):
  s.frame_set(f);t=(f-1)/24;u=(t-start)/(end-start);e=u*u*(3-2*u)
  r,b=pos(t);mid=(r+b)*.5;bank=0
  if idx==1:
   loc=r+mix((-3.6,-13,6.5),(-2.7,-4.7,.6),e);target=mid+Vector((0,.8,.9));bank=math.radians(-6)*math.sin(u*math.pi)
  elif idx==2:
   loc=r+mix((-1.55,1.7,.18),(-1.1,.75,.22),e);target=r+Vector((0,.57,.57))
  elif idx==3:
   loc=r+mix((-.67,-.85,1.95),(-.58,-.50,1.88),e);target=b+Vector((0,1.6,1.15))
  elif idx==4:
   loc=mid+mix((-2.8,5.2,.62),(-2.4,4.3,.42),e);target=mid+Vector((0,.15,1.0))
  elif idx==5:
   loc=mid+mix((-.15,-6,3.7),(0,-.6,.82),e);target=mid+Vector((0,4.7,1.2));bank=math.radians(8)*math.sin(u*math.pi)
  elif idx==6:
   loc=Vector((-5.58,r.y+.55,.22));target=r+Vector((0,.76,.46));bank=math.radians(-3)
  elif idx==7:
   loc=r+mix((-.83,1.95,1.61),(-.77,1.78,1.58),e)
   target=bpy.data.objects['RED_头盔朝向'].matrix_world.translation+Vector((.02,0,-.08))
   bank=math.radians(2)*math.sin(u*4)
  elif idx==8:
   loc=Vector((-5.55,r.y-.5,.28));target=mid+Vector((-.35,.3,.8))
  elif idx==9:
   loc=r+mix((-1.8,-3.5,7.4),(-2.6,-4.6,3.1),e);target=mid+Vector((0,.7,.8));bank=math.radians(-7)*math.sin(u*math.pi)
  elif idx==10:
   loc=r+mix((-1.0,2.8,1.57),(-.8,2.0,1.43),e);target=bpy.data.objects['RED_头盔朝向'].matrix_world.translation+Vector((0,0,-.12))
  elif idx==11:
   loc=r+mix((-1.45,.05,.18),(-1.2,-.25,.20),e);target=r+Vector((0,.60,.50))
  elif idx==12:
   loc=r+mix((-2.5,-4.8,.62),(-7.2,-6.5,3.7),e);target=mid+Vector((0,.35,.9));bank=math.radians(7)*math.sin(u*math.pi)
  elif idx==13:
   loc=r+mix((-8,-4.2,.42),(-9.5,-5.5,.65),e);target=mid+Vector((0,.3,.8))
  else:
   loc=r+mix((-12,-8,7.5),(-17,-12,9),e);target=mid+Vector((0,.3,.8))
  if idx in [2,6,7,10,11]:
   loc.z+=.005*math.sin(t*39);loc.x+=.004*math.sin(t*31)
  cam.location=loc;q=(target-loc).to_track_quat('-Z','Y') @ Quaternion((0,0,1),bank)
  if idx in prev_q and q.dot(prev_q[idx])<0:q.negate()
  prev_q[idx]=q.copy();cam.rotation_quaternion=q
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_quaternion',frame=f)
 report.append({'shot':idx,'name':name,'start_frame':first,'end_frame':last,'duration':end-start,'lens_mm':lens,'pov':pov,'intent':intent})

for cam in cams:
 if cam.animation_data and cam.animation_data.action:
  action=cam.animation_data.action
  for slot in action.slots:
   for layer in action.layers:
    for strip in layer.strips:
     bag=strip.channelbag(slot)
     if bag:
      for fc in bag.fcurves:
       for kp in fc.keyframe_points:kp.interpolation='LINEAR'
s.camera=cams[0];s.frame_start=1;s.frame_end=720;s.render.fps=24
s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s['项目说明']='v04 多镜头竞速；30秒/24fps/14镜；穿越机、贴地低机位、车手近景；红车先冲线。'
s['最新版本']='v04：根据用户反馈放弃单一长镜头，重排连续抢位与危险调度，并建立14镜摄影覆盖。'
s['审核方法']='普通【修改】时间轴标记可批注，不修改14个相机切镜标记。'
doc=bpy.data.texts.get('阅读我_30秒镜头设计')
if doc:doc.clear()
else:doc=bpy.data.texts.new('阅读我_30秒镜头设计')
doc.write('当前 v04 多镜头版，30秒，24fps，14镜。\n从现有v03工程另存，保留场景、角色与用户可编辑数据。\n用户反馈：调度单一，需要多角度、穿越机与低角度紧张感。\n新调度：互相抢位—蓝车领先压迫—红车贴路肩修正—寻找空隙—低伏蓄力—红车冲线。\n时间轴已有绑定相机的切镜标记，空格播放。意见使用普通【修改】标记。\n'+'\n'.join(f"{q['shot']:02d} | {q['start_frame']}–{q['end_frame']} | {q['name']} | {q['intent']}" for q in report))
s.frame_set(1)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False
   area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
   area.spaces.active.clip_end=3500
bpy.ops.object.select_all(action='DESELECT');cams[0].select_set(True);bpy.context.view_layer.objects.active=cams[0]
path=os.path.join(ROOT,'摩托竞速_30秒_多镜头_v04.blend')
bpy.ops.wm.save_as_mainfile(filepath=path)
with open(os.path.join(OUT,'镜头表.json'),'w',encoding='utf-8') as h:json.dump(report,h,ensure_ascii=False,indent=2)
s.render.resolution_percentage=50
for q in report:
 for suffix,f in [('a',q['start_frame']),('b',(q['start_frame']+q['end_frame'])//2),('c',q['end_frame'])]:
  s.frame_set(f);s.render.filepath=os.path.join(OUT,f"shot_{q['shot']:02d}_{suffix}_{f:04d}.png");bpy.ops.render.render(write_still=True)
print('MULTICUT_V04_COMPLETE')
