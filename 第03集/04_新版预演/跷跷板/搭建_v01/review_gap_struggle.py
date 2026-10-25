import bpy,math,json,os,ast
from mathutils import Vector
s=bpy.context.scene; out=os.path.dirname(bpy.data.filepath)
rig=bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']; board=bpy.data.objects['跷跷板_长20m_宽2m_厚0.15m']
roots=[bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'] for i in range(1,5)]
if '资产采用规则' in s: del s['资产采用规则'] # User withdrew the accidentally sent asset instruction.
for name in ('入口路基','出口路基'):
    o=bpy.data.objects[name]
    size=[max(v.co[i] for v in o.data.vertices)-min(v.co[i] for v in o.data.vertices) for i in range(3)]
    o.scale=Vector((17.3/size[0],5/size[1],14.075/size[2]))
bpy.context.view_layer.update()
left_bank=max((bpy.data.objects['入口路基'].matrix_world@Vector(v)).x for v in bpy.data.objects['入口路基'].bound_box)
right_bank=min((bpy.data.objects['出口路基'].matrix_world@Vector(v)).x for v in bpy.data.objects['出口路基'].bound_box)
assert abs(left_bank+10.2)<1e-4 and abs(right_bank-10.2)<1e-4,(left_bank,right_bank)
report={'min_horizontal_gap':100,'min_car_margin':100,'max_seam_angle':0,'velocity_reversals_last_car':[]}
positions=[]
for f in range(1,s.frame_end+1):
    s.frame_set(f); bpy.context.view_layer.update(); t=(f-1)/24
    coords=[board.matrix_world@Vector(v) for v in board.bound_box]
    report['min_horizontal_gap']=min(report['min_horizontal_gap'],right_bank-max(v.x for v in coords),min(v.x for v in coords)-left_bank)
    for i,a in enumerate(roots):
        if 8.9<abs(a.location.x)<11.3:
            report['max_seam_angle']=max(report['max_seam_angle'],abs(math.degrees(rig.rotation_euler.y)))
        for b in roots[i+1:]:
            if abs(a.location.x-b.location.x)<2.22:
                report['min_car_margin']=min(report['min_car_margin'],abs(a.location.y-b.location.y)-.7)
    if t>=30: positions.append((t,roots[0].location.x))
lastsign=0
for (ta,a),(tb,b) in zip(positions,positions[1:]):
    delta=b-a
    sign=1 if delta>1e-4 else -1 if delta< -1e-4 else 0
    if sign and sign!=lastsign:
        report['velocity_reversals_last_car'].append([round(tb,3),sign]); lastsign=sign
report['cameras']=sum(o.type=='CAMERA' for o in s.objects)
assert report['min_horizontal_gap']>.19,report
assert report['min_car_margin']>0,report
assert report['max_seam_angle']<1.2,report
assert report['cameras']==0
window=bpy.context.window; area=next(a for a in window.screen.areas if a.type=='VIEW_3D')
space=area.spaces.active; r=space.region_3d
viewold=(r.view_distance,r.view_location.copy(),r.view_rotation.copy(),r.view_perspective,space.overlay.show_overlays,space.shading.color_type)
ren=s.render; renold=(ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format)
try:
    r.view_distance=30; r.view_location=(0,0,0)
    r.view_rotation=Vector((0,38,-12)).to_track_quat('-Z','Y'); r.view_perspective='ORTHO'
    space.overlay.show_overlays=False; space.shading.color_type='MATERIAL'
    ren.resolution_x=1200; ren.resolution_y=650; ren.resolution_percentage=100; ren.image_settings.file_format='PNG'
    with bpy.context.temp_override(window=window,area=area,region=next(rg for rg in area.regions if rg.type=='WINDOW')):
        for sec in (0,29.9,31.9,33.2,34.7,35.9,37.4,39.3):
            s.frame_set(round(sec*24)+1); bpy.context.view_layer.update()
            ren.filepath=os.path.join(out,f'修改审核_缝隙双滑_{sec:04.1f}s.png')
            bpy.ops.render.opengl(write_still=True,view_context=True)
finally:
    r.view_distance,r.view_location,r.view_rotation,r.view_perspective,space.overlay.show_overlays,space.shading.color_type=viewold
    ren.filepath,ren.resolution_x,ren.resolution_y,ren.resolution_percentage,ren.image_settings.file_format=renold
    s.frame_set(1); bpy.context.view_layer.update()
with open(os.path.join(out,'缝隙与双滑技术检查.json'),'w',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,check_existing=False)
print(json.dumps(report))
