"""Deterministic review-only sound cues. Standard library; no third-party audio."""
from pathlib import Path
import array
import json
import math
import random
import shutil
import sys
import wave

OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent.parent / '临时对白_新版'
RATE = 22050
FPS = 24
TOTAL_FRAMES = 1344
RNG = random.Random(31020261015)


def write_wav(path, samples):
    data = array.array('h', [max(-32767, min(32767, round(x * 32767))) for x in samples])
    if sys.byteorder != 'little':
        data.byteswap()
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(data.tobytes())


def noise(n, smooth=.85):
    value = 0.0
    result = []
    for _ in range(n):
        value = smooth * value + (1-smooth) * RNG.uniform(-1, 1)
        result.append(value)
    return result


def cue(kind, seconds):
    n = round(RATE * seconds)
    nz = noise(n, .82 if kind == 'whoosh' else .91)
    samples = []
    for i, v in enumerate(nz):
        t = i / RATE
        if kind == 'whoosh':
            env = math.sin(math.pi * t / seconds) ** 2
            sample = env * (v * 1.6 + .045 * math.sin(2*math.pi*(210*t + 200*t*t)))
        elif kind == 'impact':
            env = math.exp(-t * 24) * min(1, t/.004)
            sample = env * (.26 * math.sin(2*math.pi*112*t) + .65*v)
        elif kind == 'footstep':
            env = math.exp(-t * 31) * min(1, t/.005)
            sample = env * (.20 * math.sin(2*math.pi*90*t) + .75*v)
        elif kind == 'door_tug':
            # Brief handle clink, then a muted stopped door/body pull.
            ring = math.exp(-t*30) * min(1, t/.003) * (
                .08*math.sin(2*math.pi*650*t) + .04*math.sin(2*math.pi*1020*t))
            u = t - .14
            stop = 0 if u < 0 else math.exp(-u*17)*min(1,u/.008) * (
                .26*math.sin(2*math.pi*79*u) + .7*v)
            sample = ring + stop
        else:
            raise ValueError(kind)
        samples.append(sample)
    # Effects are deliberately restrained before per-track gain.
    peak = max(map(abs, samples), default=1)
    gain = min(1, .36 / peak)
    return [x * gain for x in samples]


def read_wav(path):
    with wave.open(str(path), 'rb') as w:
        params = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        assert params == (1, 2, RATE), (path, params)
        samples = array.array('h', w.readframes(w.getnframes()))
    if sys.byteorder != 'little':
        samples.byteswap()
    return [x/32768 for x in samples]


tracks = []


def add(file_name, name, frame, volume, type_, dialogue=''):
    p = OUT/file_name
    samples = read_wav(p)
    tracks.append(dict(file=str(p).replace('\\','/'), file_name=file_name,
                       name=name, start_frame=frame,
                       duration_seconds=len(samples)/RATE, volume=volume,
                       type=type_, dialogue=dialogue,
                       end_frame_exclusive=frame+len(samples)/RATE*FPS))


dialogue = [
    ('01_桃子.wav','桃子_发动技能',469,.90,'水仙花精灵，发动技能……'),
    ('02_水仙花精灵.wav','水仙_拒绝报复',565,.90,'桃子，花语力量不能拿来报复。'),
    ('03_桃子.wav','桃子_强令',665,.90,'听我的命令！'),
    ('04_水仙花精灵.wav','水仙_服从',737,1.00,'……是。'),
    ('05_男生A.wav','男生A_惊问',913,.90,'你、你是什么东西？'),
    ('06_桃子.wav','桃子_回应',989,.90,'我不是东西！'),
    ('07_男生B.wav','男生B_嘀咕',1049,.90,'这是个狠人，连自己都骂。'),
    ('08_男生C.wav','男生C_逃跑',1153,.90,'快跑。'),
    ('09_粉桃_劝阻拟声.wav','粉桃_劝阻_人声拟声占位',145,.62,'嘤！嘤嘤！'),
]
for filename, name, frame, volume, text in dialogue:
    shutil.copy2(SOURCE/filename, OUT/filename)
    add(filename,name,frame,volume,'temporary_dialogue',text)

effects = [
    ('FX_弹丸掠过_审核占位.wav','whoosh',.28),
    ('FX_弹丸撞墙桌_审核占位.wav','impact',.28),
    ('FX_轻脚步_审核占位.wav','footstep',.18),
    ('FX_门把拉动受阻_审核占位.wav','door_tug',.64),
]
for filename, kind, seconds in effects:
    write_wav(OUT/filename,cue(kind,seconds))

for i,frame in enumerate(range(793,843,7),1):
    add(effects[0][0],f'弹丸掠过_{i:02}',frame,.32,'temporary_effect')
    add(effects[1][0],f'弹丸撞击_{i:02}',frame+7,.25 if i%2 else .30,'temporary_effect')
for i,frame in enumerate([800,811,824,838,850,864],1):
    add(effects[2][0],f'三人躲闪脚步_{i:02}',frame,.24,'temporary_effect')
for i,frame in enumerate([1183,1192,1201,1210,1219],1):
    add(effects[2][0],f'男生C跑向后门脚步_{i:02}',frame,.29,'temporary_effect')
for i,frame in enumerate([1227,1252],1):
    add(effects[3][0],f'后门第{i}次拉动受阻',frame,.38,'temporary_effect')

tracks.sort(key=lambda t:t['start_frame'])
(OUT/'音轨表.json').write_text(json.dumps(tracks,ensure_ascii=False,indent=2),encoding='utf-8')
mix = [0.0] * round(TOTAL_FRAMES/FPS*RATE)
cache = {}
for item in tracks:
    samples = cache.setdefault(item['file'], read_wav(Path(item['file'])))
    start = round((item['start_frame']-1)/FPS*RATE)
    for i,sample in enumerate(samples):
        if start+i < len(mix):
            mix[start+i] += sample*item['volume']
peak = max(map(abs,mix),default=0)
master_gain = min(1,.92/peak) if peak else 1
write_wav(OUT/'整场临时混音_56秒.wav',[s*master_gain for s in mix])
audit = dict(sample_rate=RATE,channels=1,sample_width_bytes=2,fps=FPS,
             timeline_frames=TOTAL_FRAMES,duration_seconds=TOTAL_FRAMES/FPS,
             track_count=len(tracks),dialogue_count=len(dialogue),effect_track_count=len(tracks)-len(dialogue),
             unscaled_mix_peak=peak,master_gain=master_gain,
             final_mix_peak=peak*master_gain,clipped_samples=0,
             note='临时审核占位声音；9条对白复用原WAV，粉桃为人声嘤拟声。效果由标准库自主合成，无音乐。最终配音、真实动物拟声与声音设计仍待正式制作。',
             files=[])
for p in sorted(OUT.glob('*.wav')):
    samples=read_wav(p)
    audit['files'].append(dict(file_name=p.name,duration_seconds=len(samples)/RATE,
                               peak=max(map(abs,samples),default=0),sample_count=len(samples)))
(OUT/'音频核验.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'说明.md').write_text('''# 3-1 新版临时声音\n\n所有声音用于预演节奏审核。9条对白原音保持不变，粉桃“嘤”是人声拟声占位，不是正式狐狸叫声。\n\n新增效果为自主合成的低音量占位：弹丸掠过、钝撞击、轻脚步、两次门把拉动受阻。没有新增台词，没有音乐。\n\n音轨表使用24fps、帧1对应0秒。file为绝对路径；导入Blender后应转项目相对路径并打包。volume已按对白优先压低效果。整场混音供56秒整体节奏试听，不应与独立音轨同时播放。\n''',encoding='utf-8')
print(json.dumps({k:v for k,v in audit.items() if k!='files'},ensure_ascii=False))
