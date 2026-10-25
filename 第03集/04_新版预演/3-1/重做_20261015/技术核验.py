"""Read-only technical audit. Does not assess cinematic or artistic quality."""
import bpy
import json
import math
import sys
import io
import wave
import hashlib
from pathlib import Path
from mathutils import Vector

P=Path(__file__).resolve().parent
TARGET=P/'第03集_3-1_重新导演_工作_v03.blend'
if '--file' in sys.argv:
    TARGET=P/sys.argv[sys.argv.index('--file')+1]
bpy.ops.wm.open_mainfile(filepath=str(TARGET))
s=bpy.context.scene
report={'target':str(TARGET),'scope':'只读技术核验；通过不代表导演、表演、摄影、剪辑或艺术质量合格。'}
report['timeline']={'fps':s.render.fps,'fps_base':s.render.fps_base,'start':s.frame_start,'end':s.frame_end,
                    'duration_seconds':(s.frame_end-s.frame_start+1)*s.render.fps_base/s.render.fps}
report['external_libraries']=[{'name':l.name,'filepath':l.filepath} for l in bpy.data.libraries]
report['sounds']=[]
audio_table=json.loads((P/'声音/音轨表.json').read_text(encoding='utf-8'))
expected_audio={x['name']:x for x in audio_table}
seq=s.sequence_editor
for strip in (list(seq.strips) if seq else []):
    if strip.type!='SOUND':continue
    sound=strip.sound
    packed_wav=None
    if sound.packed_file is not None:
        data=bytes(sound.packed_file.data)
        with wave.open(io.BytesIO(data),'rb') as w:
            packed_wav={'bytes':len(data),'channels':w.getnchannels(),'sample_width':w.getsampwidth(),
                'sample_rate':w.getframerate(),'duration_seconds':w.getnframes()/w.getframerate(),
                'sha256':hashlib.sha256(data).hexdigest()}
    report['sounds'].append({'name':strip.name,'filepath':sound.filepath,'relative_path':sound.filepath.startswith('//'),
        'resolved_filepath':bpy.path.abspath(sound.filepath),'external_file_exists':Path(bpy.path.abspath(sound.filepath)).exists(),
        'packed':sound.packed_file is not None,'mute':strip.mute,'volume':strip.volume,
        'start':strip.frame_final_start,'end_exclusive':strip.frame_final_end,
        'inside_scene':strip.frame_final_start>=s.frame_start and strip.frame_final_end<=s.frame_end+1,
        'channel':strip.channel,'packed_wav_parsed':packed_wav,
        'expected_start':expected_audio.get(strip.name,{}).get('start_frame'),
        'start_matches_table':strip.frame_final_start==expected_audio.get(strip.name,{}).get('start_frame')})
report['sound_summary']={'count':len(report['sounds']),
    'all_packed':all(x['packed'] for x in report['sounds']),
    'all_relative':all(x['relative_path'] for x in report['sounds']),
    'all_unmuted':all(not x['mute'] and x['volume']>0 for x in report['sounds']),
    'all_inside':all(x['inside_scene'] for x in report['sounds']),
    'all_starts_match_audio_table':all(x['start_matches_table'] for x in report['sounds']),
    'all_packed_wav_parseable':all(x['packed_wav_parsed'] for x in report['sounds']),
    'scene_audio_volume':s.audio_volume,'scene_use_audio':getattr(s,'use_audio',None)}
instances=[{'name':o.name,'collection':o.instance_collection.name if o.instance_collection else ''} for o in s.objects if o.instance_type=='COLLECTION']
report['furniture_instances']=instances
report['furniture_counts']={key:sum(key in (v['name']+' '+v['collection']).lower() for v in instances) for key in ['desk','chair']}

doors=[o for o in s.objects if o.name=='Open door leaf 2']
report['door_targets']=[o.name for o in doors]
s.frame_set(1);bpy.context.view_layer.update()
door_ref={o.name:[v for row in o.matrix_world for v in row] for o in doors}
door_max={o.name:0.0 for o in doors}
door_change_frames=[]
fairy_names=['水仙花精灵','风铃草精灵']
fairy={n:{'root_foot_min':999.,'root_foot_max':-999.,'visible_mesh_bottom_min':999.,'visible_mesh_bottom_max':-999.} for n in fairy_names}
neck_head={n:{'minimum_world_z_overlap_m':999.,'minimum_overlap_frame':None,
              'minimum_axis_support_overlap_m':999.,'disconnected_frames':[]} for n in fairy_names}
mic_tip=bpy.data.objects['魔法麦克风_顶']
mic_samples=[]
fox=bpy.data.objects['粉桃_整体移动'];fox_samples=[]
projectiles=[o for o in s.objects if o.name.startswith('球茎_') and '路径占位' in o.name]
parts=[bpy.data.objects[n+'_'+part] for n in ['男生A','男生B','男生C'] for part in ['头','躯干']]
conservative=[];intersections=[]


def exact_distance_to_ellipsoid(delta_local,axes):
    # delta_local is coordinate in normalized ellipsoid (matrix_world inverse).
    # Physical local coordinates and semi-axes yield closest Euclidean surface distance.
    if delta_local.length<=1:return 0.0
    p=[delta_local[i]*axes[i] for i in range(3)]
    sq=[a*a for a in axes]
    def value(lam):return sum((axes[i]*p[i]/(lam+sq[i]))**2 for i in range(3))
    lo=0.;hi=max(1.,max(axes)*max(abs(v) for v in p))
    while value(hi)>1:hi*=2
    for _ in range(48):
        mid=(lo+hi)/2
        if value(mid)>1:lo=mid
        else:hi=mid
    lam=(lo+hi)/2
    q=[sq[i]*p[i]/(lam+sq[i]) for i in range(3)]
    return math.sqrt(sum((p[i]-q[i])**2 for i in range(3)))


for f in range(s.frame_start,s.frame_end+1):
    s.frame_set(f);bpy.context.view_layer.update()
    for o in doors:
        vals=[v for row in o.matrix_world for v in row]
        d=max(abs(a-b) for a,b in zip(vals,door_ref[o.name]));door_max[o.name]=max(door_max[o.name],d)
        if d>1e-7:door_change_frames.append({'frame':f,'object':o.name,'max_matrix_change':d})
    for n in fairy_names:
        r=bpy.data.objects[n+'_整体移动'];low=bpy.data.objects[n+'_整体下肢_无关节表演']
        rootz=r.matrix_world.translation.z
        bottom=min((low.matrix_world@Vector(c)).z for c in low.bound_box)
        fairy[n]['root_foot_min']=min(fairy[n]['root_foot_min'],rootz);fairy[n]['root_foot_max']=max(fairy[n]['root_foot_max'],rootz)
        fairy[n]['visible_mesh_bottom_min']=min(fairy[n]['visible_mesh_bottom_min'],bottom);fairy[n]['visible_mesh_bottom_max']=max(fairy[n]['visible_mesh_bottom_max'],bottom)
        neck=bpy.data.objects[n+'_颈部连接'];head=bpy.data.objects[n+'_头']
        neckverts=[neck.matrix_world@v.co for v in neck.data.vertices]
        headverts=[head.matrix_world@v.co for v in head.data.vertices]
        overlap=max(v.z for v in neckverts)-min(v.z for v in headverts)
        centerdelta=head.matrix_world.translation-neck.matrix_world.translation
        d=centerdelta.normalized()
        def support(o):return math.sqrt(sum(d.dot(o.matrix_world.to_3x3().col[j])**2 for j in range(3)))
        axisoverlap=support(neck)+support(head)-centerdelta.length
        if overlap<neck_head[n]['minimum_world_z_overlap_m']:
            neck_head[n]['minimum_world_z_overlap_m']=overlap;neck_head[n]['minimum_overlap_frame']=f
        neck_head[n]['minimum_axis_support_overlap_m']=min(neck_head[n]['minimum_axis_support_overlap_m'],axisoverlap)
        if overlap<0 or axisoverlap<0:neck_head[n]['disconnected_frames'].append(f)
    mic_samples.append((f,mic_tip.matrix_world.translation.z))
    fox_samples.append({'frame':f,'position':list(fox.matrix_world.translation),'visible':max(abs(v) for v in fox.scale)>.001})
    for ball in projectiles:
        mw=ball.matrix_world
        rad=max(mw.to_3x3().col[i].length for i in range(3))
        if rad<.001:continue
        for part in parts:
            pm=part.matrix_world
            axes=[pm.to_3x3().col[i].length for i in range(3)]
            q=pm.inverted()@mw.translation
            if q.length>1+rad/min(axes):continue
            item={'frame':f,'ball':ball.name,'part':part.name,'sphere_radius':rad,'local_center_length':q.length,
                  'conservative_local_radius':rad/min(axes)}
            dist=exact_distance_to_ellipsoid(q,axes)
            item['sphere_center_to_ellipsoid_m']=dist
            item['sphere_surface_clearance_m']=dist-rad
            conservative.append(item)
            if dist<=rad+1e-6:intersections.append(item)

report['rear_door']={'max_world_matrix_change':door_max,'change_frames':door_change_frames,
                     'closed_static_baseline':[{'name':o.name,'location':list(o.location),'rotation':list(o.rotation_euler)} for o in doors]}
report['fairy_hover']=fairy
report['fairy_head_neck_connection']=neck_head
report['dialogue_start_alignment']=[{'name':a['name'],'actual_start':a['start'],
    'expected_start':a['expected_start'],'matches':a['start_matches_table']} for a in report['sounds']
    if expected_audio.get(a['name'],{}).get('type')=='temporary_dialogue']
z={f:z for f,z in mic_samples}
report['microphone_tip']={'frame1_world_z':z[1],'lowest_world_z':min(v for f,v in mic_samples),
    'lowest_frames':[f for f,v in mic_samples if abs(v-min(q for _,q in mic_samples))<1e-6],
    'frame216_world_z':z[216],'frame313_world_z':z[313],'frame354_world_z':z[354],
    'frame1344_world_z':z[1344],
    'actual_down_and_up':z[216]<z[1]-.05 and z[354]>z[216]+.05}
crossings=[]
for prev,cur in zip(fox_samples,fox_samples[1:]):
    if prev['visible'] and cur['visible'] and prev['position'][1]<7<=cur['position'][1]:
        crossings.append({'frame':cur['frame'],'position':cur['position'],'front_door_x_0_77_to_1_75':.77<=cur['position'][0]<=1.75})
report['fox_exit']={'outward_crossings_y7':crossings,'last_visible_frame':max(x['frame'] for x in fox_samples if x['visible']),
    'rear_door_crossings':[x for x in crossings if 6.57<=x['position'][0]<=7.55],
    'all_exit_crossings_at_front':bool(crossings) and all(x['front_door_x_0_77_to_1_75'] for x in crossings),
    'never_reappears':all(not x['visible'] for x in fox_samples if x['frame']>456)}
report['projectile_collision']={'method':'Every integer frame; ball world radius conservatively bounded; head/torso mesh world-matrix inverse gives unit ellipsoid. Broad phase inflates unit ellipsoid by radius/min_axis. Report exact Euclidean sphere/ellipsoid intersection separately to identify broad-phase false positives.',
    'projectiles':len(projectiles),'parts':len(parts),'frames_checked':s.frame_end-s.frame_start+1,
    'conservative_candidates':conservative,'actual_sphere_ellipsoid_intersections':intersections}
report['findings']=[]
if report['sound_summary']['count']!=38:report['findings'].append('音轨数量不是38')
for k in ['all_packed','all_relative','all_unmuted','all_inside','all_starts_match_audio_table','all_packed_wav_parseable']:
    if not report['sound_summary'][k]:report['findings'].append('声音检查失败:'+k)
if report['external_libraries']:report['findings'].append('存在外部链接库')
if report['furniture_counts']!={'desk':16,'chair':17}:report['findings'].append('家具数量需确认（按英文对象/集合名分类）')
if not doors or door_change_frames:report['findings'].append('后门缺失或有变换')
if intersections:report['findings'].append('球茎与男生头/躯干椭球相交')
if not report['fox_exit']['all_exit_crossings_at_front']:report['findings'].append('粉桃出口不符合前门路径')
if not report['microphone_tip']['actual_down_and_up']:report['findings'].append('麦克风未真降再抬')
if any(v['disconnected_frames'] for v in neck_head.values()):report['findings'].append('精灵头颈几何分离')
report['notes']=['精灵root脚面与可见proxy下肢最低点分别报告；proxy初始底面局部z=.015米。',
    '保守球面/椭球相交检测是几何核验，不判定叙事、演员调度、构图或剪辑质量。',
    '工程打开后只在内存逐帧求值；未调用任何blend保存。']
(P/'技术核验.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'sound_summary':report['sound_summary'],'timeline':report['timeline'],
    'furniture_counts':report['furniture_counts'],'fairy_hover':fairy,
    'projectile_candidate_count':len(conservative),'actual_intersection_count':len(intersections),
    'findings':report['findings']},ensure_ascii=False))
