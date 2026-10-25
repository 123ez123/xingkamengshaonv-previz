import json,subprocess,hashlib,os,shutil,sys
from pathlib import Path
from PIL import Image
EP=Path(__file__).resolve().parents[1];OUT=EP/'04_新版预演';REV=EP/'06_输出/审核材料'
rows=json.loads((OUT/'镜头表_v16.json').read_text(encoding='utf-8'));N=rows[-1]['end'];post=REV/'最终后期帧';post.mkdir(exist_ok=True)
def raw(f):
    for name in ['v16_movie','v15_movie','v14_movie','v13_patch','v12_movie']:
        p=REV/name/('f_%05d.jpg'%f)
        if p.exists():return p
    raise FileNotFoundError(f)
missing=[f for f in range(1,N+1) if not (REV/'v12_movie'/('f_%05d.jpg'%f)).exists()]
assert not missing,('FULL_FRAME_RENDER_NOT_READY',len(missing),missing[:3])
for r in rows:
    if r['source_shot'] in [16,33,34,38,51,75] or r['id']==68:
        folder='v16_movie' if r['source_shot']==38 or r['id']==68 else ('v15_movie' if r['source_shot'] in [33,34] else ('v14_movie' if r['source_shot']==16 else 'v13_patch'))
        assert all((REV/folder/('f_%05d.jpg'%f)).exists() for f in range(r['start'],r['end']+1))
transition=next(r for r in rows if r['source_shot']==41);a=transition['start']
for f in range(a,a+24):
    source=REV/'v13_叠化舞台源'/('d_%05d.jpg'%f);assert source.exists()
    fg=Image.open(source).convert('RGB');bg=Image.open(raw(f)).convert('RGB')
    alpha=0 if f<a+12 else (f-a-11)/12
    Image.blend(fg,bg,alpha).save(post/('f_%05d.jpg'%f),quality=92)
black=next(r for r in rows if r['source_shot']==26)
for f in range(black['start'],black['end']+1):Image.new('RGB',(480,270),'black').save(post/('f_%05d.jpg'%f),quality=95)
manifest=REV/'最终图片时间清单.txt';lines=[];provenance={};ordered=REV/'最终24fps帧';ordered.mkdir(exist_ok=True)
for f in range(1,N+1):
    p=post/('f_%05d.jpg'%f)
    if not p.exists():p=raw(f)
    provenance[p.parent.name]=provenance.get(p.parent.name,0)+1
    dst=ordered/('f_%05d.jpg'%f)
    if dst.exists() and not os.path.samefile(dst,p):dst.unlink()
    if not dst.exists():
        try:os.link(p,dst)
        except OSError:shutil.copy2(p,dst)
    lines+=['file \''+str(p.resolve()).replace('\\','/')+'\'','duration %.12f'%(1/24)]
lines+=['file \''+str(raw(N).resolve()).replace('\\','/')+'\''];manifest.write_text('\n'.join(lines)+'\n',encoding='utf-8')
movie=REV/'第29集_最终预演_带声.mp4'
if '--verify-only' not in sys.argv:
    subprocess.run(['ffmpeg','-y','-v','warning','-framerate','24','-start_number','1','-i',str(ordered/'f_%05d.jpg'),'-i',str(REV/'全片临时混音_v16.wav'),'-map','0:v:0','-map','1:a:0','-frames:v',str(N),'-t',str(N/24),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(movie)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate,sample_rate,duration','-show_entries','format=duration,size','-of','json',str(movie)]))
v=next(x for x in probe['streams'] if x['codec_type']=='video');assert int(v['nb_frames'])==N;assert v['r_frame_rate']=='24/1';assert abs(float(probe['format']['duration'])-N/24)<.05
decoded=subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(movie),'-f','null','-'],capture_output=True,text=True);assert decoded.returncode==0 and not decoded.stderr,decoded.stderr
levels=subprocess.run(['ffmpeg','-hide_banner','-i',str(REV/'全片临时混音_v16.wav'),'-af','volumedetect','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace')
levels_text='\n'.join(x for x in levels.stderr.splitlines() if 'mean_volume' in x or 'max_volume' in x)
record=dict(movie=movie.name,sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),fps=24,source_rendered_frames=N,output_frames=N,seconds=N/24,resolution=[480,270],media=probe,full_decode_ok=True,frame_sources=provenance,render_sources=[dict(file='第29集_电影白模预演_'+ver+'.blend',sha256=hashlib.sha256((OUT/('第29集_电影白模预演_'+ver+'.blend')).read_bytes()).hexdigest()) for ver in ['v12','v13','v14','v15','v16']],patches='v12全片逐帧底片；v13补61/88镜；v14补20镜；v15补40/41镜；v16补47/68镜。其余角色、摄影、时序与最终工程相同。',transition=dict(start=a,stage_hold_frames=12,dissolve_frames=12,stage_camera=next(r['camera'] for r in rows if r['source_shot']==31),main_3d_note='三维主切镜为幕墙源；带声审核VSE与本片含舞台叠化，独立源可重新编辑。'),audio_levels=levels_text,limitations='Workbench审运动，未模拟EEVEE景深/实际灯光；正式歌曲、角色配音、外观成片和Seedance生成不在本预演完成范围。')
(REV/'最终视频核验.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print('FINAL_MOVIE_READY',N,N/24,levels_text,flush=True)
