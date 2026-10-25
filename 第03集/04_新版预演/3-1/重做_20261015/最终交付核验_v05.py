"""Reopen final file; compare v04 data, without rerunning frame-by-frame geometry."""
import bpy
import hashlib
import io
import json
import wave
from pathlib import Path

P=Path(__file__).resolve().parent
V4=P/'第03集_3-1_Seedance参考预演_重做_v04.blend'
V5=P/'第03集_3-1_Seedance参考预演_重做_v05.blend'


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def animation_payload(obj):
    result=[]
    ad=obj.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for strip in layer.strips:
                bag=strip.channelbag(ad.action_slot)
                if bag:
                    for fc in bag.fcurves:
                        result.append({'path':fc.data_path,'index':fc.array_index,
                            'extrapolation':fc.extrapolation,'mute':fc.mute,
                            'points':[(tuple(k.co),tuple(k.handle_left),tuple(k.handle_right),
                                       k.interpolation,k.easing,k.handle_left_type,k.handle_right_type)
                                      for k in fc.keyframe_points]})
    return sorted(result,key=lambda r:(r['path'],r['index']))


def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene=bpy.context.scene
    sounds=[]
    for strip in scene.sequence_editor.strips:
        if strip.type!='SOUND':continue
        sound=strip.sound
        packed=sound.packed_file
        row={'name':strip.name,'filepath':sound.filepath,
            'relative':sound.filepath.startswith('//'),
            'resolved_file_exists':Path(bpy.path.abspath(sound.filepath)).exists(),
            'frame_start':strip.frame_start,'final_start':strip.frame_final_start,
            'final_end_exclusive':strip.frame_final_end,'channel':strip.channel,
            'mute':strip.mute,'volume':strip.volume,'speed_factor':getattr(strip,'speed_factor',None),
            'packed':packed is not None,'wave_parseable':False}
        if packed:
            data=bytes(packed.data)
            with wave.open(io.BytesIO(data),'rb') as w:
                row.update(wave_parseable=True,channels=w.getnchannels(),sample_width=w.getsampwidth(),
                           sample_rate=w.getframerate(),sample_frames=w.getnframes())
            row['packed_sha256']=hashlib.sha256(data).hexdigest()
        sounds.append(row)
    root_names=[n+'_整体移动' for n in ['桃子','水仙花精灵','风铃草精灵','男生A','男生B','男生C','粉桃']]
    roots={n:digest(animation_payload(bpy.data.objects[n])) for n in root_names}
    # Also compare all actor animation channels, not merely the seven root controls.
    actor_animation={o.name:digest(animation_payload(o)) for o in bpy.data.collections['11_重做_极简连体代理'].objects}
    balls={o.name:digest(animation_payload(o)) for o in scene.objects if o.name.startswith('球茎_') and '路径占位' in o.name}
    return {'file':str(path),'sounds':sorted(sounds,key=lambda r:r['name']),
        'roots':roots,'all_actor_animation':actor_animation,'balls':balls,
        'timeline':{'start':scene.frame_start,'end':scene.frame_end,'fps':scene.render.fps,'fps_base':scene.render.fps_base},
        'markers':[{'name':m.name,'frame':m.frame,'camera':m.camera.name if m.camera else None} for m in scene.timeline_markers],
        'libraries':[l.filepath for l in bpy.data.libraries]}


before=inspect(V4)
after=inspect(V5)
report={'target':str(V5),'compared_to':str(V4),
    'method':'真实重新打开v04、v05；检查v05声音内嵌WAV可解析和相对路径。按完整fcurve关键帧/句柄/插值哈希比对角色根、所有角色动画及球茎，不重新逐帧检查碰撞。',
    'timeline':after['timeline'],'camera_marker_count':sum(x['camera'] is not None for x in after['markers']),
    'all_marker_count':len(after['markers']),'markers':after['markers'],'external_libraries':after['libraries'],
    'sound_summary':{'count':len(after['sounds']),
        'all_packed':all(x['packed'] for x in after['sounds']),
        'all_packed_wav_parseable':all(x['wave_parseable'] for x in after['sounds']),
        'all_relative_local_paths':all(x['relative'] and x['resolved_file_exists'] for x in after['sounds']),
        'all_unmuted':all(not x['mute'] and x['volume']>0 for x in after['sounds'])},
    'comparison_to_v04':{'all_sound_times_properties_packed_bytes_identical':before['sounds']==after['sounds'],
        'seven_actor_root_animations_identical':before['roots']==after['roots'],
        'all_actor_animations_identical':before['all_actor_animation']==after['all_actor_animation'],
        'all_ten_projectile_keyframes_identical':before['balls']==after['balls'],
        'markers_identical':before['markers']==after['markers'],
        'timeline_identical':before['timeline']==after['timeline']},
    'sounds':after['sounds'],'actor_root_animation_hashes':after['roots'],'projectile_animation_hashes':after['balls'],
    'geometry_evidence_reused':{'report_file':'技术核验.json','audited_version':V4.name,
        'scope':'v04整数帧1–1344的球茎/三男头躯干椭球、后门静止、精灵悬浮与头颈连接、麦克风降低再抬、粉桃前门出口；v05未重新全帧检查。',
        'basis':'本次角色所有动画及球茎关键帧哈希与v04一致。'},
    'limitations':'只核技术交付；不宣称艺术质量、动作可读性或Seedance成片效果已通过。'}
report['passed']=(report['timeline']=={'start':1,'end':1344,'fps':24,'fps_base':1.0}
    and report['camera_marker_count']==15 and not report['external_libraries']
    and report['sound_summary']['count']==38
    and all(v for k,v in report['sound_summary'].items() if k!='count')
    and all(report['comparison_to_v04'].values()))
(P/'最终交付核验_v05.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k in ['target','passed','timeline','camera_marker_count','sound_summary','comparison_to_v04']},ensure_ascii=False))
