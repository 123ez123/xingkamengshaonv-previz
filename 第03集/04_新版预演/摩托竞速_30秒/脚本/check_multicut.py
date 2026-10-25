import bpy,os,json
from bpy_extras.object_utils import world_to_camera_view
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));out=os.path.join(root,'审核','v04')
s=bpy.context.scene
shots=json.load(open(os.path.join(out,'镜头表.json'),encoding='utf-8'))
markers=sorted([m for m in s.timeline_markers if m.camera],key=lambda m:m.frame)
low_camera_outside_wall=[];head_warnings=[];cross={};min_gap=999;min_wall=999
gate=bpy.data.objects['终点横梁'].location.y
for f in range(1,721):
 s.frame_set(f)
 r=bpy.data.objects['RED_位移控制'].location;b=bpy.data.objects['BLUE_位移控制'].location
 min_gap=min(min_gap,abs(r.x-b.x)-.86);min_wall=min(min_wall,r.x+5.825-.46)
 for n,p in [('RED',r),('BLUE',b)]:
  if n not in cross and p.y+1.27>=gate:cross[n]=f
 cam=s.camera
 if cam.location.z<.98 and abs(cam.location.x)>5.825:low_camera_outside_wall.append(f)
 idx=next(q['shot'] for q in shots if q['start_frame']<=f<=q['end_frame'])
 if idx not in [2,3,5,6,11]:
  p=world_to_camera_view(s,cam,bpy.data.objects['RED_头盔朝向'].matrix_world.translation)
  if not(.025<p.x<.975 and .025<p.y<.975 and p.z>0):head_warnings.append([idx,f,round(p.x,3),round(p.y,3)])
result={'reopened':True,'fps':s.render.fps,'frame_range':[s.frame_start,s.frame_end],'duration_s':720/s.render.fps,'active_camera_cuts':len(markers),'cut_frames':[m.frame for m in markers],'saved_camera_count_including_archive':len([o for o in s.objects if o.type=='CAMERA']),'low_camera_outside_wall_frames':low_camera_outside_wall,'red_head_frame_warnings_excluding_intentional_detail_shots':head_warnings,'approx_bike_side_clearance_m':min_gap,'approx_red_wall_clearance_m':min_wall,'front_wheel_finish_frames':cross,'external_libraries':len(bpy.data.libraries)}
with open(os.path.join(out,'工程核验.json'),'w',encoding='utf-8') as h:json.dump(result,h,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))
