import bpy, os, math, json
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']
board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
report={'min_board_bottom':100,'min_pair_margin':100,'max_driver_error':0,'frames':1105}
for f in range(1,1106):
    s.frame_set(f); bpy.context.view_layer.update()
    actual=rig.rotation_euler.y; expected=math.radians(rig['倾角_度'])
    report['max_driver_error']=max(report['max_driver_error'],abs(actual-expected))
    floor=min((board.matrix_world@Vector(v)).z for v in board.bound_box)
    report['min_board_bottom']=min(report['min_board_bottom'],floor)
    for i,a in enumerate(roots):
        for b in roots[i+1:]:
            dx=abs(a.location.x-b.location.x); dy=abs(a.location.y-b.location.y)
            # Conservative rectangular footprint overlap, including pitch-height contribution.
            if dx<2.22:
                report['min_pair_margin']=min(report['min_pair_margin'],dy-.7)
report['camera_count']=sum(o.type=='CAMERA' for o in s.objects)
assert report['max_driver_error']<1e-5,report
assert report['min_board_bottom']>0,report
assert report['min_pair_margin']>=0,report
window=bpy.context.window
area=next(a for a in window.screen.areas if a.type=='VIEW_3D')
space=area.spaces.active; r=space.region_3d
old=(r.view_distance,r.view_location.copy(),r.view_rotation.copy(),r.view_perspective,space.overlay.show_overlays,space.shading.color_type)
render=s.render
old_render=(render.filepath,render.resolution_x,render.resolution_y,render.resolution_percentage,render.image_settings.file_format)
try:
    r.view_distance=46; r.view_location=(0,0,1.5)
    r.view_rotation=Vector((0,35,-20)).to_track_quat('-Z','Y'); r.view_perspective='ORTHO'
    space.overlay.show_overlays=False; space.shading.color_type='MATERIAL'
    render.resolution_x=1200; render.resolution_y=650; render.resolution_percentage=100; render.image_settings.file_format='PNG'
    with bpy.context.temp_override(window=window,area=area,region=next(rg for rg in area.regions if rg.type=='WINDOW')):
        for sec in (9,28.8,34.5,38,40.7,44):
            s.frame_set(round(sec*24)+1); bpy.context.view_layer.update()
            render.filepath=os.path.join(out,f'动画审核_{sec:04.1f}s.png')
            bpy.ops.render.opengl(write_still=True,view_context=True)
finally:
    r.view_distance,r.view_location,r.view_rotation,r.view_perspective,space.overlay.show_overlays,space.shading.color_type=old
    render.filepath,render.resolution_x,render.resolution_y,render.resolution_percentage,render.image_settings.file_format=old_render
    s.frame_set(1); bpy.context.view_layer.update()
    for a in window.screen.areas: a.tag_redraw()
with open(os.path.join(out,'动画技术检查.json'),'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report))
