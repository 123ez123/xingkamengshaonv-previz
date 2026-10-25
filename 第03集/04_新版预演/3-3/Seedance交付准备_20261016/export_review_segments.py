from pathlib import Path
import json,subprocess,concurrent.futures
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;SRC=P.parent/'情感摄影重拍_20261015';movie=SRC/'第03集_3-3_情感摄影重拍_带声粗剪_v06.mp4';rows=json.loads((P/'分段与本地对白.json').read_text(encoding='utf-8'));out=P/'审核分段';out.mkdir(exist_ok=True);proof=P/'分段首尾核对';proof.mkdir(exist_ok=True)
def export(r):
 f=out/('P%02d_带声审核.mp4'%r['id']);cmd=['ffmpeg','-y','-v','error','-ss','%.9f'%((r['start']-1)/24),'-i',str(movie),'-t','%.9f'%r['seconds'],'-frames:v',str(r['frames']),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-video_track_timescale','24000',str(f)];subprocess.run(cmd,check=True)
 q=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,nb_frames,r_frame_rate,width,height','-show_entries','format=duration','-of','json',str(f)]));v=next(x for x in q['streams'] if x['codec_type']=='video');assert int(v['nb_frames'])==r['frames'] and v['r_frame_rate']=='24/1';assert any(x['codec_type']=='audio' for x in q['streams']);assert abs(float(q['format']['duration'])-r['seconds'])<1/24
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(f),'-vf',"select=eq(n\\,0)+eq(n\\,%d)"%(r['frames']-1),'-fps_mode','vfr',str(proof/('P%02d_%%02d.jpg'%r['id']))],check=True)
 return dict(id=r['id'],file=str(f),frames=r['frames'],duration=float(q['format']['duration']),fps=24,first_global_frame=r['start'],last_global_frame=r['end'],audio=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(export,rows))
(P/'审核分段媒体核验.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
for j in range(0,len(rows),4):
 subset=rows[j:j+4];board=Image.new('RGB',(800,len(subset)*254),(25,25,25));dr=ImageDraw.Draw(board)
 for k,r in enumerate(subset):
  for col in [0,1]:
   pic=Image.open(proof/('P%02d_%02d.jpg'%(r['id'],col+1)));pic.thumbnail((400,225));board.paste(pic,(col*400,k*254+29));dr.text((col*400+3,k*254+5),'P%02d %s f%d'%(r['id'],'首帧' if col==0 else '尾帧',r['start'] if col==0 else r['end']),font=font,fill='white')
 board.save(proof/('首尾_%d.jpg'%(j//4+1)),quality=92)
print('REVIEW_SEGMENTS_READY',len(results),sum(r['frames'] for r in results))
