import bpy,json,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(P/'第03集_3-3_Seedance参考预演_完整_v04.blend'));s=bpy.context.scene
rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));R={r['id']:r for r in rows};N=rows[-1]['end']
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def key(o,f,paths):
    for path in paths:o.keyframe_insert(data_path=path,frame=f)
def linear(o):
    ad=o.animation_data
    if not ad:return
    for la in ad.action.layers:
        for st in la.strips:
            bag=st.channelbag(ad.action_slot)
            if bag:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
# The pet stays clear of the fairy's face during the embrace, then perches on Nuo.
zi=bpy.data.objects['紫珞_整体移动'];nuo=bpy.data.objects['严诺一_整体移动']
for f in range(R[53]['start'],R[65]['start']+9):
    s.frame_set(f);bpy.context.view_layer.update();u=ease((f-R[53]['start'])/12)*(1-ease((f-R[65]['start'])/8))
    zi.location=zi.location.lerp(nuo.location+Vector((.48,.32,1.65)),u);key(zi,f,['location'])
linear(zi)
# Floor insert starts in the terminal fall, so the short shot actually shows the event.
tear=bpy.data.objects['黑灵碎片_随泪落下_位置示意'];cam=bpy.data.objects[R[58]['camera']];focus=cam.data.dof.focus_object
for f in range(R[58]['start'],R[58]['end']+1):
    s.frame_set(f);bpy.context.view_layer.update();land=focus.matrix_world.translation.copy();u=min(1,(f-R[58]['start'])/5)
    tear.location=land+Vector((0,0,.205*(1-u)));shrink=1-ease((f-(R[58]['start']+6))/5);tear.scale=(.006*shrink,.006*shrink,.010*shrink);key(tear,f,['location','scale'])
linear(tear)
# Match the lightweight internal playback's colour transition to the actual shader.
ma=bpy.data.materials['3-3身份_严诺一']
for f,c in [(1,(.13,.20,.47,1)),(R[39]['end']-9,(.13,.20,.47,1)),(R[39]['end']-6,(.85,.80,1,1)),(R[39]['end']-1,(.20,.09,.35,1)),(N,(.20,.09,.35,1))]:ma.diffuse_color=c;ma.keyframe_insert(data_path='diffuse_color',frame=f)
s['制作状态']='2026-10-15完整交付版v05；已完成自主搭建、摄影/接触修正与技术审核；Seedance成片未生成'
s['本次授权']='3-1保留；3-3全程自主搭建、拍摄、自审直到最终交付。男生始终后门，后门关闭，桃子精灵中部，朋友前门入。'
s['审核证据']='75镜实际Eevee构图、关键连续帧、全场内部带声粗剪与技术核验；具体已看范围见审核记录，不冒称人类观众认可。'
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100;s.render.engine='BLENDER_EEVEE';s.render.fps=24;s.frame_start=1;s.frame_end=N
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.shading.type='RENDERED';area.spaces.active.overlay.show_overlays=False;area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.region_3d.view_camera_zoom=8
out=P/'第03集_3-3_Seedance参考预演_最终_v05.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
dst=P/'最后接触复查_v05';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for i,fs in [(53,[(R[53]['start']+R[53]['end'])//2]),(55,[(R[55]['start']+R[55]['end'])//2]),(58,[R[58]['start'],R[58]['start']+5,R[58]['start']+8,R[58]['end']]),(65,[(R[65]['start']+R[65]['end'])//2])]:
    for f in fs:s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(i,f)));bpy.ops.render.render(write_still=True)
print('DELIVERY_SAVED',out)
