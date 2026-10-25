import bpy,os,json,time,hashlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene;root=os.path.dirname(bpy.data.filepath);out=os.path.join(root,'Seedance2_5_双段720p_20261023');frames=os.path.join(out,'渲染帧');os.makedirs(frames,exist_ok=True)
assert s.frame_start==1 and s.frame_end==1016 and s.render.fps==24
s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.film_transparent=False;s.render.use_sequencer=False
cuts=sorted([m for m in s.timeline_markers if m.camera],key=lambda m:m.frame)
shots=[]
for i,m in enumerate(cuts):shots.append({'shot':i+1,'camera':m.camera.name,'start':m.frame,'end':cuts[i+1].frame-1 if i+1<len(cuts) else s.frame_end,'lens':m.camera.data.lens})
manifest={'source':bpy.data.filepath,'source_sha256':hashlib.sha256(open(bpy.data.filepath,'rb').read()).hexdigest(),'fps':24,'resolution':[1280,720],'renderer':'BLENDER_WORKBENCH','silent_reference':True,'parts':[{'part':1,'start':1,'end':374,'frames':374,'duration':374/24,'filename':'01_先过与留守_720p.mp4'},{'part':2,'start':375,'end':1016,'frames':642,'duration':642/24,'filename':'02_托付与脱险_720p.mp4'}],'shots':shots,'colors':{'1':'red','2':'green','3':'yellow','4':'blue'},'dialogue':[{'frame':203,'part':1,'local_time':202/24,'speaker':'red','text':'你们先过去'},{'frame':398,'part':2,'local_time':23/24,'speaker':'blue','text':'泰伦...'},{'frame':449,'part':2,'local_time':74/24,'speaker':'red','text':'方向，一切交给我。'}],'boundary_states':[],'technical_errors':[]}
for f in [203,374,375,398,449,1016]:
    s.frame_set(f);bpy.context.view_layer.update()
    manifest['boundary_states'].append({'frame':f,'camera':s.camera.name,'angle':bpy.data.objects['CTRL_跷跷板中央支点_调整倾角']['倾角_度'],'cars':[{'id':i,'position':list(bpy.data.objects[f'CTRL_摩托{i:02d}_整体移动'].matrix_world.translation)} for i in range(1,5)]})
json.dump(manifest,open(os.path.join(out,'分段与镜头清单.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
started=time.time()
for f in range(1,1017):
    s.frame_set(f);bpy.context.view_layer.update()
    sh=next(sh for sh in shots if sh['start']<=f<=sh['end'])
    if s.camera.name!=sh['camera']:raise RuntimeError(f'Camera mismatch at {f}')
    # Body/head connections and identities retain the saved live scene; no reconstruction.
    path=os.path.join(frames,f'{f:04d}.png');s.render.filepath=path;bpy.ops.render.render(write_still=True)
    if f%100==0 or f in [374,375,1016]:print('PROGRESS',f,round(time.time()-started,2),flush=True)
manifest['render_seconds']=round(time.time()-started,3);manifest['rendered_frames']=1016;manifest['camera_marker_consistency']=True
json.dump(manifest,open(os.path.join(out,'分段与镜头清单.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('TWO_PART_RENDER_COMPLETE',flush=True)
