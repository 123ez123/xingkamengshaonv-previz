import bpy, json, wave, io, subprocess, hashlib
from pathlib import Path
P = Path(__file__).resolve().parent
f = P / '第03集_3-3_Seedance参考预演_最终_v05.blend'
bpy.ops.wm.open_mainfile(filepath=str(f))
s = bpy.context.scene
sounds = list(s.sequence_editor.strips_all)
sounds = [x for x in sounds if x.type == 'SOUND']
assert (s.frame_start, s.frame_end, s.render.fps, s.frame_current) == (1, 4326, 24, 1)
assert s.render.engine == 'BLENDER_EEVEE'
assert (s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage) == (1280, 720, 100)
assert len(sounds) == 100
assert not list(bpy.data.libraries)
assert len([x for x in s.timeline_markers if x.camera]) == 75
for x in sounds:
    assert x.sound.packed_file and x.sound.filepath.startswith('//')
    with wave.open(io.BytesIO(bytes(x.sound.packed_file.data)), 'rb') as w:
        assert w.getnframes() > 0
result = dict(file=f.name, reopened=True, start=1, end=4326, fps=24,
    engine=s.render.engine, resolution=[1280,720,100], camera=s.camera.name,
    camera_markers=75, packed_parseable_sound_strips=100, libraries=0,
    sha256=hashlib.sha256(f.read_bytes()).hexdigest())
(P/'最终重开核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_REOPEN_OK', json.dumps(result,ensure_ascii=False))
