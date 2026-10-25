import json,math,subprocess,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;dst=P/'重点连续帧检查';dst.mkdir(exist_ok=True);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',13)
for title,a,b,step in [('宣泄_每12帧',635,839,12),('拥抱360_每8帧',2735,2866,8),('手机威胁反应_每12帧',4194,4326,12)]:
 fs=list(range(a,b+1,step))
 if fs[-1]!=b:fs.append(b)
 im=Image.new('RGB',(1280,math.ceil(len(fs)/4)*203),(20,20,20));dr=ImageDraw.Draw(im)
 for k,f in enumerate(fs):
  x=k%4*320;y=k//4*203;pic=Image.open(P/'带声粗剪帧'/('f_%04d.jpg'%f));pic.thumbnail((320,180));im.paste(pic,(x,y+23));dr.text((x+3,y+3),'f%d  %.2fs'%(f,(f-1)/24),font=font,fill='white')
 im.save(dst/(title+'.jpg'),quality=92)
movie=P/'第03集_3-3_情感摄影重拍_带声粗剪_v06.mp4';result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate','-show_entries','format=duration','-of','json',str(movie)]))
assert float(result['format']['duration'])==180.25
assert any(q['codec_type']=='video' and q['nb_frames']=='4326' and q['r_frame_rate']=='24/1' for q in result['streams'])
assert any(q['codec_type']=='audio' for q in result['streams'])
result['sha256']=hashlib.sha256(movie.read_bytes()).hexdigest();result['source_frames']=len(list((P/'带声粗剪帧').glob('f_*.jpg')));result['screenshots']=len(list((P/'逐机位截图_最终').glob('*.jpg')))
assert result['source_frames']==4326 and result['screenshots']==284
(P/'视频交付核验.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print('MEDIA_QA_READY')
