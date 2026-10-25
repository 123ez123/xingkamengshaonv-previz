import bpy,json,math,os
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
data=json.load(open(os.path.join(out,'动态惊险_求解结果.json'),encoding='utf-8'))
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
left=bpy.data.objects['入口路基']; right=bpy.data.objects['出口路基']
edgeleft=max((left.matrix_world@Vector(v)).x for v in left.bound_box); edgeright=min((right.matrix_world@Vector(v)).x for v in right.bound_box)
report={'frames':s.frame_end,'duration':(s.frame_end-s.frame_start)/24,'max_angle_error':0,'max_pose_error':0,'min_bank_gap':100,'camera_count':sum(o.type=='CAMERA' for o in s.objects)}
for f,row in enumerate(data['frames'],1):
    s.frame_set(f); bpy.context.view_layer.update()
    report['max_angle_error']=max(report['max_angle_error'],abs(math.degrees(rig.rotation_euler.y)-row['angle']))
    for o,p in zip(roots,row['poses']): report['max_pose_error']=max(report['max_pose_error'],(o.location-Vector((p['x'],p['y'],p['z']))).length)
    xs=[(board.matrix_world@Vector(v)).x for v in board.bound_box]
    report['min_bank_gap']=min(report['min_bank_gap'],min(xs)-edgeleft,edgeright-max(xs))
report['end_angle']=math.degrees(rig.rotation_euler.y)
assert report['duration']<30
assert report['max_angle_error']<.005,report
assert report['max_pose_error']<1e-4,report
assert report['min_bank_gap']>.19
assert abs(report['end_angle'])<.001
assert report['camera_count']==0
assert data['report']['convoy_empty_frames']==0
assert data['report']['longest_loaded_nearly_stationary_seconds']<.15
assert 25<data['report']['max_angle_degrees']<26.1
assert .5<data['report']['flights'][0]['duration']<.75
window=bpy.context.window; area=next(a for a in window.screen.areas if a.type=='VIEW_3D'); space=area.spaces.active; r=space.region_3d
old=(r.view_distance,r.view_location.copy(),r.view_rotation.copy(),r.view_perspective,space.overlay.show_overlays,space.shading.color_type)
ren=s.render; rold=(ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format)
try:
    r.view_distance=44; r.view_location=(0,0,-.8); r.view_rotation=Vector((0,38,-22)).to_track_quat('-Z','Y'); r.view_perspective='ORTHO'
    space.overlay.show_overlays=False; space.shading.color_type='MATERIAL'
    ren.resolution_x=1400; ren.resolution_y=750; ren.resolution_percentage=100; ren.image_settings.file_format='PNG'
    with bpy.context.temp_override(window=window,area=area,region=next(rg for rg in area.regions if rg.type=='WINDOW')):
        for sec in (3,6,10,14.5,17,20.3,21.25,22.7,29.5):
            s.frame_set(round(sec*24)+1); bpy.context.view_layer.update()
            ren.filepath=os.path.join(out,f'动态惊险审核_{sec:04.1f}s.png'); bpy.ops.render.opengl(write_still=True,view_context=True)
finally:
    r.view_distance,r.view_location,r.view_rotation,r.view_perspective,space.overlay.show_overlays,space.shading.color_type=old
    ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format=rold
    s.frame_set(1); bpy.context.view_layer.update()
with open(os.path.join(out,'动态惊险_工程检查.json'),'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps(report))
