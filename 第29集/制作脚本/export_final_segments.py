"""按最终镜表导出带声审核分段；不改工程，不重建摄影或素材。"""
import csv, hashlib, json, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
EP=Path(__file__).resolve().parents[1]
ROOT=EP/'06_输出/最终版_30秒内分段'; ROOT.mkdir(exist_ok=True)
REV=EP/'06_输出/审核材料'; OUT=EP/'04_新版预演'
movie=REV/'第29集_最终预演_带声.mp4'; audio=REV/'全片临时混音_v16.wav'
rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'))
audit=json.loads((OUT/'最终技术核验_v16.json').read_text(encoding='utf-8'))
evidence=json.loads((REV/'最终视频核验.json').read_text(encoding='utf-8'))
assert hashlib.sha256(movie.read_bytes()).hexdigest()==evidence['sha256']
ends=[12,18,25,36,41,47,51,56,65,75,86,92,97]
labels=['受击与识别能量循环','再次躲闪与净化任务','发现传播办法并达成共识','合击争取时差与歌舞开场','AI接令与直播准备','信号接令与伙伴配合','热搜接令与幕墙衔接','街头情绪松动与净化感知','路人恢复与直播执行','净化融入歌声并扩散全城','断供反扑与守护者阻挡','防线承压与粉桃想到办法','三宠相抵与星光升空']
FPS=24; previous=0; manifest=[]; cards=[]
def run(args):return subprocess.run(args,check=True,capture_output=True)
def tc(f):
    h=f//86400;m=f//1440%60;s=f//24%60;n=f%24
    return '%02d:%02d:%02d:%02d'%(h,m,s,n)
for idx,(last,label) in enumerate(zip(ends,labels),1):
    shots=rows[previous:last]; a=shots[0]['start']; b=shots[-1]['end']; n=b-a+1
    assert n<=720 and (a==1 if idx==1 else a==manifest[-1]['end_frame']+1)
    assert not any(x['name'].startswith('临时对白_') and x['start']<=b<x['end']-1 for x in audit['sounds'])
    name='第29集_最终版_分段%02d_%s.mp4'%(idx,label); dest=ROOT/name
    # Decoded-frame trim avoids keyframe-seek drift; audio from uncompressed approved mix.
    graph='[0:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS[v];[1:a]atrim=start=%.12f:end=%.12f,asetpts=PTS-STARTPTS[a]'%(a-1,b,(a-1)/24,b/24)
    run(['ffmpeg','-y','-v','error','-i',str(movie),'-i',str(audio),'-filter_complex',graph,'-map','[v]','-map','[a]','-frames:v',str(n),'-t',str(n/24),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-map_metadata','-1','-movflags','+faststart',str(dest)])
    probe=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames,duration:format=duration','-of','json',str(dest)]).stdout)
    v=next(x for x in probe['streams'] if x['codec_type']=='video'); sound=next(x for x in probe['streams'] if x['codec_type']=='audio')
    assert int(v['nb_frames'])==n and v['r_frame_rate']=='24/1'
    assert abs(float(v['duration'])-n/24)<.00001 and float(probe['format']['duration'])<=30.000001
    decoded=run(['ffmpeg','-v','error','-xerror','-i',str(dest),'-f','null','-']);assert not decoded.stderr
    # Compare the actual decoded first and last pictures to the corresponding source frames.
    edgechecks=[]
    for local,globalf in [(0,a),(n-1,b)]:
        png=ROOT/('.核查_%02d_%05d.png'%(idx,globalf))
        run(['ffmpeg','-y','-v','error','-i',str(dest),'-vf','select=eq(n\\,%d)'%local,'-frames:v','1',str(png)])
        im=Image.open(png).convert('RGB'); ref=Image.open(REV/'最终24fps帧'/('f_%05d.jpg'%globalf)).convert('RGB')
        import numpy as np
        mae=float(np.abs(np.asarray(im,dtype=float)-np.asarray(ref,dtype=float)).mean())
        assert mae<7,('edge frame mismatch',idx,globalf,mae)
        edgechecks.append({'local_frame_0based':local,'global_frame':globalf,'source_mean_absolute_error':round(mae,3)})
        cards.append((idx,globalf,im.copy()));png.unlink()
    item=dict(segment=idx,title=label,file=name,start_frame=a,end_frame=b,frames=n,seconds=n/24,
      shot_range=[shots[0]['id'],shots[-1]['id']],global_timecode_start=tc(a-1),global_timecode_end_exclusive=tc(b),
      local_timecode_start=tc(0),local_timecode_end_exclusive=tc(n),first_shot=shots[0]['title'],last_shot=shots[-1]['title'],
      sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),probe=probe,full_decode_ok=True,edge_checks=edgechecks)
    manifest.append(item);previous=last
    print('SEGMENT_READY',idx,'%.6fs'%(n/24),flush=True)
assert sum(x['frames'] for x in manifest)==7455
receipt=dict(source_movie=str(movie.relative_to(EP)),source_sha256=evidence['sha256'],fps=24,resolution=[480,270],
  scope='带声审核分段，沿用最终Workbench预览原生480×270；未放大或冒充720p Eevee参考。保留画内剧情AI声明，无新增文字/水印/UI。',
  audio='原最终版临时混音，逐段从未压缩WAV按全局时间截取；AAC编码。',
  no_overlap=True,no_gap=True,total_frames=7455,total_seconds=7455/24,segments=manifest)
(ROOT/'分段核验.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
with (ROOT/'分段清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['段号','文件','起帧','止帧','时长秒','镜头范围','全局入点','全局出点不含','内容'])
    for x in manifest:w.writerow([x['segment'],x['file'],x['start_frame'],x['end_frame'],round(x['seconds'],6),'%03d—%03d'%tuple(x['shot_range']),x['global_timecode_start'],x['global_timecode_end_exclusive'],x['title']])
md=['# 第29集最终版带声审核分段','','共13段，均不超过30秒；24fps、480×270，与最终带声预览相同画质。按完整对白、动作和情绪节点切分，无重叠、无缺帧；按编号拼接还原5分10.625秒。工程不改动。','','画内“AI生成”声明属于剧情屏幕；未新增字幕、镜号、水印或软件UI。声音为临时对白/节拍，未替换正式歌曲。此处沿用此前带声审核分段的用途，不作为Eevee正式生成参考。','','|段号|内容|镜头|时长|视频|','|---|---|---|---|---|']
for x in manifest:md.append('|%02d|%s|%03d—%03d|%.3f秒|[%s](%s)|'%(x['segment'],x['title'],*x['shot_range'],x['seconds'],'播放',x['file']))
md+=['','精确帧段、时间码与文件哈希见分段清单.csv及分段核验.json。每段已完整解码，并检查实际首尾帧与原全局帧的对应关系。']
(ROOT/'打开分段.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for page in range(2):
    subset=cards[page*14:(page+1)*14];sheet=Image.new('RGB',(960, len(subset)//2*160),(25,25,25));draw=ImageDraw.Draw(sheet)
    for k,(i,f,im) in enumerate(subset):
        x=(k%2)*480;y=(k//2)*160;im.thumbnail((480,135));sheet.paste(im,(x,y+25));draw.text((x+5,y+3),'分段%02d | %s | 全局F%d'%(i,'首帧' if k%2==0 else '尾帧',f),font=font,fill='white')
    sheet.save(ROOT/('首尾帧核查_%d.jpg'%(page+1)),quality=90)
print('ALL_SEGMENTS_VERIFIED',len(manifest),sum(x['frames'] for x in manifest),flush=True)
