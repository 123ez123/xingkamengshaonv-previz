import json,subprocess,hashlib,re
from pathlib import Path
from PIL import Image
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REVIEW=EP/'06_输出/审核材料'
rows=json.loads((OUT/'镜头表.json').read_text(encoding='utf-8'));framesdir=REVIEW/'完整粗剪帧_v06';n=rows[-1]['end']
fast=[(r['start'],r['end']) for r in rows if r['id'] in [3,4,5,6,12,13,24,25,66,67,74,80,81]]
fast.append((rows[35]['start'],rows[35]['start']+round(rows[35]['frames']*.2)))
boundaries={f for r in rows for f in [r['start'],r['end']]}
expected={f for f in range(1,n+1) if f%2==1 or f in boundaries or any(a<=f<=b for a,b in fast)}
have={int(p.stem.split('_')[1]) for p in framesdir.glob('f_*.jpg')};missing=sorted(expected-have)
assert not missing,('MISSING_FRAMES',len(missing),missing[:8])
a=rows[40]['start']
post_already_applied=(REVIEW/'内部粗剪核验.json').exists()
backgrounds={}
for f in ([] if post_already_applied else range(a,a+12)):
    near=f if f in have else f-1
    with Image.open(framesdir/('f_%05d.jpg'%near)) as im:backgrounds[f]=im.copy()
for f in ([] if post_already_applied else range(a,a+12)):
    bg=backgrounds[f]
    with Image.open(REVIEW/'歌舞至幕墙叠化源'/('d_%05d.jpg'%f)) as im:fg=im.copy()
    Image.blend(fg,bg,(f-a+1)/12).save(framesdir/('f_%05d.jpg'%f),quality=88)
for f in range(rows[25]['start'],rows[25]['end']+1):Image.new('RGB',(384,216),'black').save(framesdir/('f_%05d.jpg'%f),quality=90)
have=sorted({int(p.stem.split('_')[1]) for p in framesdir.glob('f_*.jpg')})
manifest=REVIEW/'粗剪图片时间清单.txt';lines=[]
for idx,f in enumerate(have):
    path=framesdir/('f_%05d.jpg'%f);duration=((have[idx+1] if idx+1<len(have) else n+1)-f)/24
    lines+=['file \''+str(path.resolve()).replace('\\','/')+'\'','duration %.9f'%duration]
lines+=['file \''+str((framesdir/('f_%05d.jpg'%have[-1])).resolve()).replace('\\','/')+'\'']
manifest.write_text('\n'.join(lines)+'\n',encoding='utf-8')
movie=REVIEW/'第29集_内部带声粗剪_v07.mp4'
args=['ffmpeg','-y','-v','warning','-f','concat','-safe','0','-i',str(manifest),'-i',str(REVIEW/'全片临时混音.wav'),'-map','0:v:0','-map','1:a:0','-vf','fps=24','-frames:v',str(n),'-t',str(n/24),'-c:v','libx264','-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',str(movie)]
subprocess.run(args,check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate,sample_rate','-show_entries','format=duration','-of','json',str(movie)]))
video=next(x for x in probe['streams'] if x['codec_type']=='video');assert int(video['nb_frames'])==n;assert abs(float(probe['format']['duration'])-n/24)<.05
decode=subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],capture_output=True,text=True);assert decode.returncode==0 and not decode.stderr,decode.stderr
record=dict(source_blend='第29集_电影白模预演_v07.blend',source_blend_sha256=hashlib.sha256((OUT/'第29集_电影白模预演_v07.blend').read_bytes()).hexdigest(),
    provenance='v06全场底片；29/32/35/39镜按v07完整补渲受影响的采样帧；其他三维摄影/调度/对白与v06不变。',
    source_sampled_images=len(have),output_frames=n,seconds=n/24,media=probe,sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),
    whole_file_decode_ok=True,sampling='常规段每2帧采样（12fps源），全部切镜边界及指定攻击/接触/翻跟斗区间保留实际24fps帧点；按原时间输出24fps，不放慢动作。',
    post_transition='41镜开头12帧：同工程歌舞机位与幕墙画面的0.5秒叠化；三维相机切镜本身为硬切。',
    limitations='Workbench低清384x216，无真实Eevee景深/投光；仅临时对白与拍点，非正式歌曲、成片或最终Seedance参考。完整解码不等于人类整片实时观看听音验收。')
(REVIEW/'内部粗剪核验_v07.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print('REVIEW_MOVIE_READY',len(have),n,n/24,flush=True)
