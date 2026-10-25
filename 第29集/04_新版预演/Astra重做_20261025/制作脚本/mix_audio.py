from pathlib import Path
import sys,json,subprocess,wave,numpy as np
sys.path.insert(0,str(Path(__file__).parent));from plan import DIALOG,DURATION
ROOT=Path(__file__).resolve().parents[1];EP=ROOT.parents[1];A=EP/'02_资产/Astra重做_20261025/声音';O=ROOT/'审核';rate=24000
mix=np.zeros(DURATION*rate,dtype=np.float32);tasks=json.loads((A/'对白任务.json').read_text(encoding='utf8'));tasks={x['id']:x for x in tasks}
def read(f):
 r=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ar',str(rate),'-ac','1','pipe:1'],capture_output=True,check=True)
 return np.frombuffer(r.stdout,dtype='<f4').copy()
def add(a,t,gain=1):
 start=round(t*rate);n=min(len(a),len(mix)-start);mix[start:start+n]+=a[:n]*gain
log=[]
for t,i in DIALOG:
 a=read(A/tasks[i]['file']);add(a,t,.82);log.append({'id':i,'start':t,'duration':len(a)/rate,'speed':1,'text':tasks[i]['text']})
beat=read(A/'临时120BPM节拍_无歌词.wav');duration=(DURATION-90)*rate;beat=np.tile(beat,int(np.ceil(duration/len(beat))))[:duration]
beat[:rate]*=np.linspace(0,1,rate);beat[-rate*3:]*=np.linspace(1,0,rate*3);add(beat,90,.16)
with wave.open(str(A/'本轮节拍_218秒.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes((beat*32767).astype('<i2').tobytes())
impact=read(A/'临时冲击.wav')
for t in [5.6,28.9,82.5,249.6,270,273.2]:add(impact,t,.28)
add(read(A/'临时星光.wav'),297,.25)
peak=float(np.max(np.abs(mix)))
if peak>.96:mix*=.96/peak
with wave.open(str(O/'临时审核混音.wav'),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes((mix*32767).astype('<i2').tobytes())
(O/'音轨核验.json').write_text(json.dumps({'duration':DURATION,'sample_rate':rate,'dialogues':log,'source':'既有中文临时合成音；无正式歌曲；未加速','mix_peak_before_normalization':peak},ensure_ascii=False,indent=2),encoding='utf8')
print('Mixed',len(log),'dialogues',DURATION,'seconds')
