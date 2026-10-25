import bpy,json
from pathlib import Path
P=Path(__file__).resolve().parent;out=P/'第03集_3-1_Seedance参考预演_重做_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(out));s=bpy.context.scene
s.frame_set(1);s.camera=bpy.data.objects['CAM_01_被瞄准的处境']
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.shading.type='RENDERED';sp.overlay.show_overlays=False
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
for o in bpy.data.objects:
    if o.type=='CAMERA':o.data.passepartout_alpha=1
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(out))
s=bpy.context.scene
assert sum(q.type=='SOUND' and q.sound.packed_file is not None for q in s.sequence_editor.strips)==38
(P/'打开显示设置.json').write_text(json.dumps({'frame':1,'view':'RENDERED camera','camera_zoom':8,'overlays':False,'change_scope':'仅保存打开时的摄影机大画面和真实景深显示；不改动作、镜头关键帧、声音','reopened':True},ensure_ascii=False,indent=2),encoding='utf-8')
