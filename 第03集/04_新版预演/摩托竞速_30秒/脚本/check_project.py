import bpy, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'审核')
heads={n:bpy.data.objects[n+'_头盔朝向'] for n in ['RED','BLUE']}
roots={n:bpy.data.objects[n+'_位移控制'] for n in ['RED','BLUE']}
gate=bpy.data.objects['终点横梁'].location.y
cross={}; head_out=[];min_side=999;min_wall=999;cam_min_wall=999
for f in range(1,721):
 s.frame_set(f)
 for name,head in heads.items():
  p=world_to_camera_view(s,s.camera,head.matrix_world.translation)
  if name=='RED' and not (.04<p.x<.96 and .04<p.y<.96 and p.z>0):head_out.append([f,round(p.x,3),round(p.y,3)])
  if name not in cross and roots[name].location.y+1.27>=gate:cross[name]=f
 min_side=min(min_side,abs(roots['RED'].location.x-roots['BLUE'].location.x)-.86)
 min_wall=min(min_wall,roots['RED'].location.x+5.825-.46)
 cam_min_wall=min(cam_min_wall,s.camera.location.x+5.825)
r={'reopen_success':True,'frame_range':[s.frame_start,s.frame_end],'fps':s.render.fps,'camera_count':len([o for o in s.objects if o.type=='CAMERA']),'camera_bindings':[m.name for m in s.timeline_markers if m.camera],'red_head_outside_safe_frame':head_out,'approx_lateral_bike_clearance_m':min_side,'approx_red_wall_clearance_m':min_wall,'camera_clearance_to_left_wall_face_m':cam_min_wall,'front_tire_cross_frames':cross,'external_libraries':len(bpy.data.libraries),'missing_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]}
with open(os.path.join(out,'工程核验.json'),'w',encoding='utf-8') as h:json.dump(r,h,ensure_ascii=False,indent=2)
print(json.dumps(r,ensure_ascii=False))
