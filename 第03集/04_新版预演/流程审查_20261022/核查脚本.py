"""Read-only audit of selected current artifacts; never opens or saves a blend file."""
import csv
import hashlib
import json
import statistics
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SC3 = ROOT / '第03集/04_新版预演/3-3/情感摄影重拍_20261015'
SC1 = ROOT / '第03集/04_新版预演/3-1/重做_20261015'
PREP = ROOT / '第03集/04_新版预演/3-3/Seedance交付准备_20261016'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def probe(path):
    args = ['ffprobe', '-v', 'error', '-show_entries',
            'stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate,sample_rate,channels',
            '-show_entries', 'format=duration', '-of', 'json', str(path)]
    return json.loads(subprocess.check_output(args, encoding='utf-8'))

def decode(path):
    proc = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path),
        '-map', '0:v:0', '-map', '0:a:0?', '-f', 'null', '-'], capture_output=True, text=True)
    return {'returncode': proc.returncode, 'errors': proc.stderr,
            'scope': '完整解码检查；不证明实时观看、听音或叙事效果。'}

result = {'audit_date': '2026-10-22', 'scope': '仅当前指定新版产物；不扫描旧工作包/旧版参考/渲染序列。',
          'blend_reopened_this_audit': False, 'human_realtime_audio_review_this_audit': False,
          'platform_generation_this_audit': False, 'files': {}, 'scenes': {}}
for scene, directory, blend, movie, prior_name in [
    ('3-1', SC1, '第03集_3-1_Seedance参考预演_重做_v05.blend', '重做v05_内部带声粗剪.mp4', '最终交付核验_v05.json'),
    ('3-3', SC3, '第03集_3-3_情感摄影重拍_v06.blend', '第03集_3-3_情感摄影重拍_带声粗剪_v06.mp4', '最终重开与交付核验.json')]:
    prior = read(directory / prior_name)
    blend_path = directory / blend
    actual_hash = digest(blend_path)
    rows = read(directory / ('镜头表.json' if scene == '3-3' else '新版镜头表.json'))
    gaps = [[a['end'], b['start']] for a, b in zip(rows, rows[1:]) if b['start'] != a['end'] + 1]
    lengths = [(r['end'] - r['start'] + 1) / 24 for r in rows]
    result['scenes'][scene] = {
        'blend': str(blend_path.relative_to(ROOT)), 'bytes': blend_path.stat().st_size,
        'sha256': actual_hash, 'prior_record_sha256': prior.get('sha256'),
        'hash_matches_prior': actual_hash == prior.get('sha256') if prior.get('sha256') else None,
        'prior_record': prior, 'movie': probe(directory / movie), 'full_decode': decode(directory / movie),
        'shot_table_count': len(rows), 'shot_frame_gaps_or_overlaps': gaps,
        'shot_duration_seconds': {'min': min(lengths), 'median': statistics.median(lengths),
                                  'mean': statistics.mean(lengths), 'max': max(lengths)},
        'note': '镜表统计不证明剪辑/情绪合格；blend内部属性沿用旧核验记录，非本次重开。'}

segments = read(PREP / '分段与本地对白.json')
result['segments'] = []
for seg in segments:
    path = PREP / '审核分段' / ('P%02d_带声审核.mp4' % seg['id'])
    result['segments'].append({'id': seg['id'], 'start': seg['start'], 'end': seg['end'],
                               'frames': seg['end'] - seg['start'] + 1,
                               'dialogue_ids': [d['id'] for d in seg['dialogue']], 'media': probe(path),
                               'full_decode': decode(path)})
ids = [d['id'] for seg in segments for d in seg['dialogue']]
result['segment_summary'] = {'count': len(segments), 'frames': sum(s['frames'] for s in result['segments']),
    'dialogue_entries': len(ids), 'unique_dialogue_ids': len(set(ids)),
    'continuous': all(b['start'] == a['end'] + 1 for a, b in zip(segments, segments[1:])),
    'planning_cap_seconds': read(PREP / '准备核验.json')['assumed_planning_cap_seconds']}
with (PREP / '素材绑定表.csv').open(encoding='utf-8-sig', newline='') as stream:
    assets = list(csv.DictReader(stream))
result['asset_mapping'] = [{'label': a['标签'], 'path': a['本地文件'],
    'exists': (ROOT / a['本地文件']).is_file(), 'platform_label': a['实际平台标签']} for a in assets]
result['scene_3_2_top_level_files'] = [p.name for p in (ROOT / '第03集/04_新版预演/3-2').iterdir() if p.is_file()]
boards = ['机位_13-18.jpg', '机位_55-60.jpg', '机位_67-72.jpg', '完整360环绕.jpg']
result['visual_review_scope'] = []
for name in boards:
    path = SC3 / '逐机位审核板_最终' / name
    with Image.open(path) as pic:
        result['visual_review_scope'].append({'path': str(path.relative_to(ROOT)), 'pixels': list(pic.size), 'sha256': digest(path)})
documents = [ROOT / '.agents/skills/blockout-previz/SKILL.md', ROOT / 'README.md',
    ROOT / '第03集/01_剧本/第三集_原始剧本.md',
    ROOT / '用户工作习惯与技能优化.md', ROOT / '第03集/00_项目交接/项目对接记录.md',
    ROOT / '第03集/00_项目交接/重新开始说明.md', ROOT / '第03集/04_新版预演/README.md',
    SC1 / '当前状态与审核说明.md', SC3 / '当前状态与审核说明.md', SC3 / '审核修正记录.md',
    SC3 / 'audit_retake.py', SC3 / 'verify_delivery.py', SC3 / '镜头表.json',
    PREP / 'README_本次准备.md', PREP / '准备核验.json', PREP / '素材绑定表.csv',
    PREP / '分段与本地对白.json', PREP / 'P05_提示词草稿.md']
for path in documents:
    result['files'][str(path.relative_to(ROOT))] = {'sha256': digest(path), 'bytes': path.stat().st_size}
(OUT / '本次文件与媒体核查.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'scenes': {k: {x:v[x] for x in ['sha256','hash_matches_prior','shot_table_count','shot_frame_gaps_or_overlaps','shot_duration_seconds','movie']} for k,v in result['scenes'].items()},
    'segments': result['segment_summary'], 'asset_rows': len(assets),
    'asset_missing': [x for x in result['asset_mapping'] if not x['exists']],
    '3_2_top_level_files': result['scene_3_2_top_level_files']}, ensure_ascii=False, indent=2))
