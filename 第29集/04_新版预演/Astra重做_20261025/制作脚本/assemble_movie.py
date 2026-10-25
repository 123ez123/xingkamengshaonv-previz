from pathlib import Path
from PIL import Image
import time,json,shutil,subprocess,hashlib
R=Path(__file__).resolve().parents[1];E=R.parents[1];A=R/'审核';F=A/'final';O=E/'06_输出/Astra重做_20261025';O.mkdir(parents=True,exist_ok=True)
markers=[F/f'render_info_{a}_{b}.json' for a,b in [(1,2256),(2257,4008),(4009,5544),(5545,7392)]]
while not all(p.exists() for p in markers) or not (A/'v07_超市修正/004824.jpg').exists() or not (A/'v08_垃圾桶修正/004176.jpg').exists() or not (A/'v09_补位镜修正/006528.jpg').exists() or not (A/'v10_支撑镜修正/006600.jpg').exists():time.sleep(10)
time.sleep(2)
assert all((F/f'{f:06}.jpg').exists() for f in range(1,7393))
assert (A/'v11_反应镜修正/005976.jpg').exists()
saved_reaction=A/'v10_反应镜源';saved_reaction.mkdir(exist_ok=True)
for f in range(5929,5977):
 dst=F/f'{f:06}.jpg'
 if not (saved_reaction/dst.name).exists():shutil.copy2(dst,saved_reaction/dst.name)
 shutil.copy2(A/'v11_反应镜修正'/dst.name,dst)
original=A/'v06_超市源';original.mkdir(exist_ok=True)
for f in range(4705,4825):
 dst=F/f'{f:06}.jpg'
 if not (original/dst.name).exists():shutil.copy2(dst,original/dst.name)
 shutil.copy2(A/'v07_超市修正'/dst.name,dst)
original=A/'叠化幕墙源';original.mkdir(exist_ok=True)
saved_cover=A/'v06_补位镜源';saved_cover.mkdir(exist_ok=True)
saved_support=A/'v06_支撑镜源';saved_support.mkdir(exist_ok=True)
for f in range(6529,6601):
 dst=F/f'{f:06}.jpg'
 if not (saved_support/dst.name).exists():shutil.copy2(dst,saved_support/dst.name)
 shutil.copy2(A/'v10_支撑镜修正'/dst.name,dst)
for f in range(6457,6529):
 dst=F/f'{f:06}.jpg'
 if not (saved_cover/dst.name).exists():shutil.copy2(dst,saved_cover/dst.name)
 shutil.copy2(A/'v09_补位镜修正'/dst.name,dst)
saved_bin=A/'v06_垃圾桶源';saved_bin.mkdir(exist_ok=True)
for f in range(4129,4177):
 dst=F/f'{f:06}.jpg'
 if not (saved_bin/dst.name).exists():shutil.copy2(dst,saved_bin/dst.name)
 shutil.copy2(A/'v08_垃圾桶修正'/dst.name,dst)
for i,f in enumerate(range(3961,3973)):
 dst=F/f'{f:06}.jpg'
 if not (original/dst.name).exists():shutil.copy2(dst,original/dst.name)
 a=Image.open(A/'叠化舞台续拍_已核'/dst.name).convert('RGB');b=Image.open(original/dst.name).convert('RGB')
 Image.blend(a,b,(i+1)/12).save(dst,quality=95)
(A/'最终帧来源.json').write_text(json.dumps({'base':'第29集_Astra预演_v06.blend','all_frames':[1,7392],'patches':[{'frames':[4705,4824],'source':'第29集_Astra预演_v07.blend','reason':'超市举起商品实物'},{'frames':[4129,4176],'source':'第29集_Astra预演_v08.blend','reason':'垃圾桶受踢后倒地，保持地面接触'},{'frames':[3961,3972],'source':'v06舞台续拍 + v06幕墙源','reason':'0.5秒线性叠化；最终工程审核VSE含此效果，3D主场景保留源镜'}],'resolution':[1280,720],'fps':24},ensure_ascii=False,indent=2),encoding='utf8')
print('Frames complete, encoding',flush=True)
info=json.loads((A/'最终帧来源.json').read_text(encoding='utf8'));info['patches'].append({'frames':[6457,6528],'source':'第29集_Astra预演_v09.blend','reason':'放宽补位双人关系镜头'});(A/'最终帧来源.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
info['patches'].append({'frames':[6529,6600],'source':'第29集_Astra预演_v10.blend','reason':'炮仗花与君子兰支撑双人关系'});(A/'最终帧来源.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
info['patches'].append({'frames':[5929,5976],'source':'第29集_Astra预演_v11.blend','reason':'连续回放发现5950/5951整画面遮挡；调整068机位避开近处角色'});(A/'最终帧来源.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-start_number','1','-i',str(F/'%06d.jpg'),'-frames:v','7392','-c:v','libx264','-preset','fast','-threads','6','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(O/'完整预演_无声.mp4')],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',str(O/'完整预演_无声.mp4'),'-i',str(A/'临时审核混音.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-t','308','-movflags','+faststart',str(O/'完整审核_临时对白.mp4')],check=True)
shutil.copy2(O/'完整审核_临时对白.mp4',A/'完整审核_带声.mp4')
for name in ['完整预演_无声.mp4','完整审核_临时对白.mp4']:
 subprocess.run(['ffmpeg','-v','error','-i',str(O/name),'-f','null','-'],check=True)
 info=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate,nb_frames,duration','-of','json',str(O/name)],capture_output=True,text=True,check=True).stdout)
 (O/(name+'.核验.json')).write_text(json.dumps({'probe':info,'sha256':hashlib.sha256((O/name).read_bytes()).hexdigest(),'full_decode':'passed'},ensure_ascii=False,indent=2),encoding='utf8')
print('MOVIES_READY',flush=True)
