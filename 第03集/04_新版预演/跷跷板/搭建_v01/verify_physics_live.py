import bpy,json,math,os
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
data=json.load(open(os.path.join(out,'物理求解结果.json'),encoding='utf-8'))
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
report={'max_angle_error':0,'max_pose_error':0,'min_bank_gap':100,'frames':s.frame_end,'camera_count':sum(o.type=='CAMERA' for o in s.objects)}
left=bpy.data.objects['入口路基']; right=bpy.data.objects['出口路基']
for o in (left,right): assert abs(o.dimensions.y-12)<1e-4
bank_left=max((left.matrix_world@Vector(v)).x for v in left.bound_box)
bank_right=min((right.matrix_world@Vector(v)).x for v in right.bound_box)
for f,row in enumerate(data['frames'],1):
    s.frame_set(f); bpy.context.view_layer.update()
    report['max_angle_error']=max(report['max_angle_error'],abs(math.degrees(rig.rotation_euler.y)-row['angle']))
    for o,p in zip(roots,row['poses']):
        report['max_pose_error']=max(report['max_pose_error'],(o.location-Vector((p['x'],p['y'],p['z']))).length)
    xs=[(board.matrix_world@Vector(v)).x for v in board.bound_box]
    report['min_bank_gap']=min(report['min_bank_gap'],min(xs)-bank_left,bank_right-max(xs))
# Blender snaps tiny Euler driver values near zero (about 4e-5 rad here).
# 0.005 degree permits less than 0.9 mm at a 10 m tip, while detecting bad baking.
assert report['max_angle_error']<.005,report
assert report['max_pose_error']<1e-4,report
assert report['min_bank_gap']>.19
assert report['camera_count']==0
first=next(f['t'] for f in data['frames'] if 2 in f['contacts'])
last=max(f['t'] for f in data['frames'] if 4 in f['contacts'])
gaps=[f['t'] for f in data['frames'] if first<f['t']<last and not any(i in f['contacts'] for i in (2,3,4))]
assert not gaps
report['convoy_window_seconds']=[first,last]; report['convoy_empty_frames']=len(gaps)
window=bpy.context.window; area=next(a for a in window.screen.areas if a.type=='VIEW_3D'); space=area.spaces.active; r=space.region_3d
old=(r.view_distance,r.view_location.copy(),r.view_rotation.copy(),r.view_perspective,space.overlay.show_overlays,space.shading.color_type)
ren=s.render; rold=(ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format)
try:
    r.view_distance=44; r.view_location=(0,0,-.5); r.view_rotation=Vector((0,38,-24)).to_track_quat('-Z','Y'); r.view_perspective='ORTHO'
    space.overlay.show_overlays=False; space.shading.color_type='MATERIAL'
    ren.resolution_x=1400; ren.resolution_y=750; ren.resolution_percentage=100; ren.image_settings.file_format='PNG'
    with bpy.context.temp_override(window=window,area=area,region=next(rg for rg in area.regions if rg.type=='WINDOW')):
        for sec in (0,8.5,10.8,12.5,16.5,17.5,20.75,24.3,26):
            s.frame_set(round(sec*24)+1); bpy.context.view_layer.update()
            ren.filepath=os.path.join(out,f'受力审核_{sec:04.1f}s.png'); bpy.ops.render.opengl(write_still=True,view_context=True)
finally:
    r.view_distance,r.view_location,r.view_rotation,r.view_perspective,space.overlay.show_overlays,space.shading.color_type=old
    ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format=rold
    s.frame_set(1); bpy.context.view_layer.update()
with open(os.path.join(out,'物理修订_工程检查.json'),'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps(report))
