import bpy,json,math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
P=Path(__file__).resolve().parent;out=P/'第03集_3-3_Seedance参考预演_最终_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(out));s=bpy.context.scene;rows=json.loads((P/'镜头表.json').read_text(encoding='utf-8'));checks=[]
for i in [65,66,68]:
    row=rows[i-1];cam=bpy.data.objects[row['camera']];focus=cam.data.dof.focus_object
    for f in range(row['start'],row['end']+1):
        s.frame_set(f);bpy.context.view_layer.update();centre=(bpy.data.objects['桃子_头部朝向'].matrix_world.translation+bpy.data.objects['严诺一_头部朝向'].matrix_world.translation)/2
        cam.location.z=1.05;target=centre-Vector((0,0,.015));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();focus.location=centre
        cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f);focus.keyframe_insert(data_path='location',frame=f)
        bpy.context.view_layer.update()
        for n in ['桃子','严诺一','水仙花精灵']:
            q=world_to_camera_view(s,cam,bpy.data.objects[n+'_头部朝向'].matrix_world.translation)
            if not(.02<q.x<.98 and .02<q.y<.98 and q.z>0):raise RuntimeError('Cup face offscreen '+str((f,n,list(q))))
        if f in [row['start'],(row['start']+row['end'])//2,row['end']]:checks.append(dict(shot=i,frame=f,height=1.05,heads_in_frame=True))
    row['motive']='托脸承诺，低机位保留双方脸、头顶萌宠及精灵的分离，避免投影误绑定'
    cam['运镜动机']=row['motive']
s.frame_set(1);s.camera=bpy.data.objects[rows[0]['camera']];s.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
(P/'镜头表.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');(P/'最终局部摄影核验.json').write_text(json.dumps(dict(scope='全场技术核验后，仅65/66/68摄影机与焦点改变，逐帧查三主脸在框。演员/动作/声音/时长不变。',checks=checks),ensure_ascii=False,indent=2),encoding='utf-8')
dst=P/'最后托脸复查';dst.mkdir(exist_ok=True);s.render.resolution_percentage=50
for i in [65,66,68]:
    row=rows[i-1];f=(row['start']+row['end'])//2;s.frame_set(f);s.render.filepath=str(dst/('%02d_%04d.png'%(i,f)));bpy.ops.render.render(write_still=True)
# Update only affected internal frames; all other final v05 frames remain valid.
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=85;s.render.use_sequencer=False
sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';s.display.render_aa='8'
for o in bpy.data.objects:
    if o.get('Workbench内部粗剪隐藏'):o.hide_render=True
for i in [65,66,68]:
    row=rows[i-1];s.frame_start=row['start'];s.frame_end=row['end'];s.render.filepath=str(P/'内部粗剪帧_v05/f_');bpy.ops.render.render(animation=True)
print('LAST_CUP_PATCH_DONE')
