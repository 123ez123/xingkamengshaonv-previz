import bpy,json,hashlib,wave,io
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';file=OUT/'第29集_电影白模预演_v07.blend'
bpy.ops.wm.open_mainfile(filepath=str(file));s=bpy.context.scene
assert s.name=='第29集_连续预演'
assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.frame_current)==(1,7599,24,1.0,1)
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100)
assert s.render.engine=='BLENDER_EEVEE' and not bpy.data.libraries
assert sum(bool(m.camera) for m in s.timeline_markers)==84
sounds=[x for x in s.sequence_editor.strips if x.type=='SOUND'];assert len(sounds)==35
for strip in sounds:
    assert strip.sound.packed_file and strip.sound.filepath.startswith('//') and not strip.mute
    with wave.open(io.BytesIO(bytes(strip.sound.packed_file.data)),'rb') as w:assert w.getnframes()>0
images=[x for x in bpy.data.images if x.name.startswith('正式参考_')];assert len(images)==6 and all(x.packed_file for x in images)
fonts=[x for x in bpy.data.fonts if x.filepath!='<builtin>'];assert all(x.packed_file for x in fonts)
params=json.loads((EP/'02_资产/角色参数.json').read_text(encoding='utf-8'));proportions=[]
for who,d in params.items():
    root=bpy.data.objects[who+'_整体移动'];assert abs(root['身高米']-d['h'])<1e-6
    if d['kind']=='fairy':assert d['h']==1.55 and d['float']==.30
    if d['kind']=='pet':assert d['h']==.20
    proportions.append(dict(who=who,height=d['h'],float_reference=d['float']))
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));r=rows[28];cam=bpy.data.objects[r['camera']];group=[]
for f in [r['start'],(r['start']+r['end'])//2,r['end']]:
    s.frame_set(f);bpy.context.view_layer.update()
    for who in ['桃子','欧阳雪','严诺一']:
        pt=bpy.data.objects[who+'_头部朝向'].matrix_world.translation;q=world_to_camera_view(s,cam,pt);assert .05<q.x<.95 and .1<q.y<.9 and q.z>0
        group.append(dict(frame=f,who=who,projection=list(q)))
review=bpy.data.scenes['审核剪辑_带声粗剪'];movie=next(x for x in review.sequence_editor.strips if x.type=='MOVIE');assert movie.filepath.startswith('//') and Path(bpy.path.abspath(movie.filepath)).is_file()
media=json.loads((EP/'06_输出/审核材料/内部粗剪核验_v07.json').read_text(encoding='utf-8'));actual_hash=hashlib.sha256(file.read_bytes()).hexdigest();assert media['source_blend_sha256']==actual_hash
report=dict(file=file.name,sha256=actual_hash,reopened=True,saved_frame=1,frames=7599,fps=24,seconds=7599/24,
    cameras=84,packed_sounds=35,dialogue_lines=24,packed_reference_images=6,fonts_packed=True,libraries=0,
    scenes=[x.name for x in bpy.data.scenes],review_movie_relative_path=movie.filepath,review_movie_exists=True,
    group_shot_29=group,proportions=proportions,source_movie_hash_matches=True,
    limitations='本次重开与技术/截图检查不等于人类全片实时看听验收；无正式歌曲/精细表演/Seedance试生成。')
(OUT/'最终交付重开核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_DELIVERY_REOPEN_OK',actual_hash,flush=True)
